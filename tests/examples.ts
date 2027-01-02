import { owner, handle, assemble } from "../patterns/rule_ownership/owner.ts";
import { Store, attempt } from "../patterns/optimistic_locking/versioned.ts";
import { observe, rebuild } from "../patterns/tracing/trace.ts";
import { Loader } from "../patterns/batch_loading/batch_loading.ts";
import { adapt, preview, run } from "../patterns/module_boundaries/module_boundaries.ts";
import { PagePool } from "../patterns/paged_allocation/page_pool.ts";
import { BoundedQueue } from "../patterns/bounded_queue/bounded_queue.ts";
import { Loop, cancelGroup } from "../patterns/event_loop/loop.ts";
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

Deno.test("the adapter preserves chunks even if the source reuses a buffer", () => {
  const read = adapt(function* (key) {
    const buffer = new Uint8Array(1);
    for (const c of key) {
      buffer[0] = Number(c);
      yield buffer;
    }
  });
  if (read("123").join() !== "1,2,3" || read("").length) throw Error("chunk order");
  if (run(() => [Uint8Array.of(1), Uint8Array.of(2, 3)], "key", 2).join() !== "1,2")
    throw Error("wiring");
  if (preview(read, "123", 2).join() !== "1,2") throw Error("prefix");
});

Deno.test("only reads registered before dispatch share the batch", async () => {
  const loader = new Loader<number, number>();
  const calls: number[][] = [];
  const fetch = async (keys: readonly number[]) => {
    calls.push([...keys]);
    return new Map([[1, calls.length * 10]]);
  };
  await loader.flush(fetch);
  const a = loader.read(1), b = loader.read(2), c = loader.read(1);
  if (calls.length) throw Error("early dispatch");
  const first = loader.flush(fetch);
  const late = loader.read(1);
  await first;
  await loader.flush(fetch);
  if (JSON.stringify(calls) !== "[[1,2],[1]]") throw Error("wrong batches");
  if (await a !== 10 || await b !== undefined || await c !== 10 || await late !== 20)
    throw Error("wrong delivery");
});

Deno.test("batch failure rejects all waiting callers", async () => {
  const loader = new Loader<number, number>();
  const tickets = [loader.read(1), loader.read(2), loader.read(1)];
  const offline = Error("offline");
  await loader.flush(() => Promise.reject(offline));
  for (const result of await Promise.allSettled(tickets))
    if (result.status !== "rejected" || result.reason !== offline) throw Error("failure lost");
});

Deno.test("entries share a guarded write", () => {
  const written: number[] = [];
  const valid = (n: number) => n <= 8;
  const submit = owner(valid, n => written.push(n));
  for (const entry of [submit, submit]) {
    if (handle(9, entry) || !handle(8, entry)) throw Error("policy");
  }
  const entry = assemble(valid, n => written.push(n));
  if (entry(9)) throw Error("bypassed owner");
  if (written.join() !== "8,8") throw Error("write");
});

Deno.test("a retry must read a fresh snapshot", async () => {
  const store = new Store(0);
  const add = async (value: number) => value + 1;
  const results = await Promise.all([attempt(store, add), attempt(store, add)]);
  if (results[0] === results[1]) throw Error("expected one conflict");
  if (!await attempt(store, add) || store.read().value !== 2) throw Error("retry");
});

Deno.test("overlapping traces keep separate parents and failures", async () => {
  const events: string[] = [];
  const emit = (s: {current: { trace: string }, parent: string, failed: boolean}) =>
    events.push([s.current.trace, s.parent, s.failed].join("/"));
  const failure = Error("B");
  const results = await Promise.allSettled(["X", "Y"].map(trace =>
    observe({ trace, id: "" }, "1", "A", emit, ctx =>
      observe(ctx, "2", "B", emit, async () => {
        if (trace === "X") throw failure;
      }))));
  if (results[0].status !== "rejected" || results[0].reason !== failure) throw Error("masked");
  if (events.sort().join() !== "X//true,X/1/true,Y//false,Y/1/false") throw Error(events.join());
});

Deno.test("cancellation suppresses both late notifications and queued callbacks", () => {
  const loop = new Loop();
  for (const queued of [false, true]) {
    let wake!: () => void;
    const cancel = loop.waitFor(notify => wake = notify, () => { throw Error("resumed"); });
    if (queued) wake();
    cancel();
    cancel();
    wake();
    if (loop.runOne() !== queued || loop.runOne()) throw Error("unexpected queue");
  }
});

Deno.test("collector links by trace and parent even if the parent arrives last", () => {
  const child = {current: {trace:"X", id:"2"}, parent:"1", name:"B", elapsedMs:2, failed:true};
  const root = {current: {trace:"X", id:"1"}, parent:"", name:"A", elapsedMs:4, failed:true};
  const other = {...child, current: {trace:"Y", id:"2"}};
  for (const spans of [[child, other, root], [root, child, other]]) {
    const index = rebuild(spans);
    if (index.get("X")?.get("1")?.[0] !== child ||
        index.get("Y")?.get("1")?.[0] !== other ||
        index.get("X")?.get("")?.[0] !== root) throw Error("broken parent link");
  }
});

Deno.test("cancel siblings together while independent work continues", () => {
  const loop = new Loop();
  let late!: () => void;
  const done: string[] = [];
  loop.post(() => done.push("B"));
  const first = loop.waitFor(wake => wake(), () => done.push("A1"));
  const second = loop.waitFor(wake => late = wake, () => done.push("A2"));
  cancelGroup([first, second]);
  late();
  while (loop.runOne()) { /* drain */ }
  if (done.join() !== "B") throw Error("incorrect group cancellation");
});
