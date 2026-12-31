import { Loop } from "../event_loop/loop.ts";
import { Derived, Input } from "../incremental/evaluator.ts";
import { ReadyQueues } from "../scheduling/work_stealing.ts";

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
