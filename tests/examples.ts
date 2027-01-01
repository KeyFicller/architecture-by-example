import { load } from "../patterns/batch_loading/batch_loading.ts";
import {
  assemble, impact, packages, preview, validate, verify, write,
} from "../patterns/module_boundaries/module_boundaries.ts";
import { PagePool } from "../patterns/paged_allocation/page_pool.ts";
import { BoundedQueue } from "../patterns/bounded_queue/bounded_queue.ts";
import { Loop } from "../patterns/event_loop/loop.ts";
import { Evaluator } from "../patterns/change_pruning/evaluator.ts";
import { ReadyQueues } from "../patterns/work_stealing/work_stealing.ts";

Deno.test("a shared input invalidates two rules, only changed values reach link", () => {
  const calls: string[] = [];
  const graph = new Evaluator<number>((key, get) => {
    const value = key === "link" ? get("A") + get("B") + get("C")
      : key === "C" ? get("private")
      : Math.floor(get("shared") / (key === "A" ? 10 : 100));
    calls.push(key);
    return value;
  });
  graph.set("private", 1);
  for (const [input, result, trace] of [[10, 2, "ABClink"], [11, 2, "AB"], [20, 3, "ABlink"]] as const) {
    calls.length = 0;
    graph.set("shared", input);
    if (graph.read("link") !== result || calls.join("") !== trace) throw Error("wrong trace");
  }
});

Deno.test("equal output still replaces the recorded dependencies", () => {
  const graph = new Evaluator<number>((_, get) => get(get("switch") ? "new" : "old"));
  graph.set("switch", 0);
  graph.set("old", 1);
  graph.set("new", 1);
  if (graph.read("choice") !== 1) throw Error();
  graph.set("switch", 1);
  if (graph.read("choice") !== 1) throw Error();
  graph.set("new", 2);
  if (graph.read("choice") !== 2) throw Error();
});

Deno.test("owners and peers take opposite ends, including undefined tasks", () => {
  const queues = new ReadyQueues<number | undefined>(2);
  for (const value of [1, undefined, 3]) queues.push(0, value);
  function expect(worker: number, value: number | undefined) {
    const result = queues.take(worker);
    if (!result.found || result.task !== value) throw new Error("Wrong task");
  }
  expect(0, 3);
  expect(1, 1);
  expect(1, undefined);
  if (queues.take(0).found) throw new Error("Duplicate claim");
});

Deno.test("wakeup queues a continuation exactly once", () => {
  const loop = new Loop();
  const trace: string[] = [];
  const events: (() => void)[] = [];
  loop.post(() =>
    loop.waitFor((notify) => events.push(notify), () => trace.push("A"))
  );
  loop.post(() => trace.push("B"));
  loop.runOne();
  loop.runOne();
  if (loop.runOne() || trace.join("") !== "B") throw new Error("Expected idle");
  const wake = events[0];
  wake();
  wake();
  if (trace.join("") !== "B") throw new Error("Inline execution");
  if (!loop.runOne() || trace.join("") !== "BA" || loop.runOne()) {
    throw new Error("Expected one resumption");
  }
  loop.waitFor((notify) => notify(), () => trace.push("C"));
  if (trace.join("") !== "BA" || !loop.runOne() || trace.join("") !== "BAC") {
    throw new Error("Immediate event must still queue its callback");
  }
});

Deno.test("admission preserves FIFO order across bursts and wraparound", () => {
  const queue = new BoundedQueue<number>(4);
  const completed: number[] = [];
  const refused: number[] = [];
  let next = 0;
  for (const count of [4, 4, 4, 0]) {
    for (let i = 0; i < count; i++) {
      if (!queue.offer(next)) refused.push(next);
      next++;
    }
    for (let i = 0; i < 2; i++) {
      const request = queue.take();
      if (!request.found) throw new Error("Unexpected empty queue");
      completed.push(request.item);
    }
  }
  if (
    completed.join() !== "0,1,2,3,4,5,8,9" || refused.join() !== "6,7,10,11"
  ) {
    throw new Error("Wrong admission or service order");
  }
  if (queue.take().found) throw new Error("Backlog should be empty");
  const single = new BoundedQueue<undefined>(1);
  if (
    !single.offer(undefined) || single.offer(undefined) || !single.take().found
  ) {
    throw new Error("An undefined item must still occupy a slot");
  }
});

Deno.test("a page table preserves order across scattered and contiguous frames", () => {
  for (const layout of [[1, 3, 5, 7], [1, 2, 3, 4]]) {
    const pool = new PagePool<number>(8);
    for (let i = 0; i < 8; i++) {
      if (!pool.allocate(i, 1) || pool.frame(i, 0) !== i) throw new Error("Setup");
    }
    for (const key of [...layout].reverse()) pool.release(key);
    if (pool.allocate(8, 5) || !pool.allocate(8, 3) || pool.allocate(8, 1)) {
      throw new Error("Failed allocation changed the pool");
    }
    if (layout.slice(0, 3).some((frame, page) => pool.frame(8, page) !== frame)) {
      throw new Error("Wrong mapping");
    }
    for (const page of [-1, 0.5, 3]) {
      try {
        pool.frame(8, page);
        throw new Error("Invalid page accepted");
      } catch (error) {
        if (!(error instanceof RangeError)) throw error;
      }
    }
    if (!pool.allocate(9, 1) || pool.frame(9, 0) !== layout[3] || pool.allocate(10, 1)) {
      throw new Error("Wrong remaining capacity");
    }
    if (!pool.release(8) || pool.release(8) || !pool.allocate(10, 3) || pool.allocate(11, 1)) {
      throw new Error("Incorrect reclamation");
    }
  }
});

Deno.test("direct dependencies, private symbols and isolated boot", () => {
  const deps = new Map([
    ["app", new Set(["api"])], ["api", new Set(["base"])],
    ["base", new Set<string>()], ["unused", new Set<string>()],
  ]);
  const run = (root: string, loaded: ReadonlySet<string>) =>
    root === "app" && loaded.size === 3 && loaded.has("base") && !loaded.has("unused");
  const ref = {source: "app", target: "api", exported: true};
  if (verify("app", deps, [ref], run) !== "pass") throw Error("closure");
  if (verify("app", deps, [{...ref, target: "base"}], run) !== "undeclared") throw Error("transitive");
  if (verify("app", deps, [{...ref, exported: false}], run) !== "private") throw Error("private");
  if (verify("app", deps, [ref], () => false) !== "isolation") throw Error("startup");
});

Deno.test("the adapter preserves the contract, even across chunk boundaries", () => {
  const read = assemble(() => [new Uint8Array([1]), new Uint8Array([2, 3])]);
  if (preview(read, "k", 2).join() !== "1,2") throw Error("preview");
  if (!validate(read, "k", bytes => bytes.length === 3)) throw Error("validate");
  const out: number[] = [];
  write(read, "k", bytes => out.push(...bytes));
  if (out.join() !== "1,2,3") throw Error("write");
});

Deno.test("a back edge expands the impact of a change", () => {
  const deps = packages();
  const affected = impact(deps, "source");
  if (affected.size !== 2 || !affected.has("adapter")) throw Error("isolated");
  deps.get("contract")!.add("adapter");
  if (impact(deps, "source").size !== 6) throw Error("cycle");
});

Deno.test("deduplicate before splitting and restore the original slots", async () => {
  const calls: number[][] = [];
  const fetch = async (keys: readonly number[]) => {
    calls.push([...keys]);
    return new Map([...keys].reverse().filter(k => k !== 9).map(k => [k, k * 10]));
  };
  await load([], 2, fetch);
  const values = await load([7, 2, 7, 9, 2, 5], 2, fetch);
  if (JSON.stringify(calls) !== "[[7,2],[9,5]]") throw Error("batch plan");
  if (values.join() !== "70,20,70,,20,50" || values[3] !== undefined) throw Error("slots");
  try {
    await load([1], 0, fetch);
    throw Error("accepted zero batch size");
  } catch (err) {
    if (!(err instanceof RangeError)) throw err;
  }
});
