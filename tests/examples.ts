import { PagePool } from "../patterns/paged_allocation/page_pool.ts";
import { BoundedQueue } from "../patterns/bounded_queue/bounded_queue.ts";
import { Loop } from "../patterns/event_loop/loop.ts";
import { Derived, Input } from "../patterns/change_pruning/evaluator.ts";
import { ReadyQueues } from "../patterns/work_stealing/work_stealing.ts";

Deno.test("an unchanged merge result stops recomputation", () => {
  type Pair = readonly [number, number];
  const source = new Input<Pair>([3, 1]);
  const left = new Derived((p: Pair) => p[0], [source]);
  const right = new Derived((p: Pair) => p[1], [source]);
  let merges = 0, finishes = 0;
  const merged = new Derived((a: number, b: number) => {
    merges++;
    return Math.max(a, b);
  }, [left, right]);
  const output = new Derived((value: number) => {
    finishes++;
    return value * 2;
  }, [merged]);

  function check(
    value: number,
    expectedMerges: number,
    expectedFinishes: number,
  ) {
    if (
      output.read() !== value || merges !== expectedMerges ||
      finishes !== expectedFinishes
    ) {
      throw new Error("Unexpected result or recomputation count");
    }
  }
  check(6, 1, 1);
  source.set([3, 2]);
  check(6, 2, 1);
  source.set([3, 4]);
  check(8, 3, 2);
  check(8, 3, 2);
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
