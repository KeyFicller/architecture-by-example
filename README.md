# Architecture by Example

[简体中文](README.zh-CN.md) · [Chapters](#chapters) · [Labs](#labs) · [Build and test](CONTRIBUTING.md)

**What can stop a change from propagating? What can an idle worker do about a full queue?** Step through each decision in a hand-drawn diagram, then follow the highlighted pseudocode into C++20, Python or TypeScript.

![A change branches in two. Only one branch changes its output. The merge absorbs that change and the final node reuses its result.](incremental/propagation.gif)

## Start reading

Download the repository with **Code → Download ZIP**, extract it and open `index.html` in a browser. The chapters run offline. No install, build or server is required.

Choose **中文** or **EN** in the header. Pause the animation, use the arrows to step through it and select a highlighted algorithm line to see the corresponding implementation. Switching languages keeps your place.

## Chapters

### 01 · Change pruning

**When can recomputation stop?** A node has to run again when one of its inputs changes. If the result stays the same, nodes that depend only on that result can reuse their cached values.

The evaluator assumes pure functions, immutable values and a fixed, acyclic graph. Each read visits the requested dependencies. An unchanged output saves downstream computation, though the traversal still has a cost.

[Chapter file](chapter-01.html) · [C++20](incremental/evaluator.hpp) · [Python](incremental/evaluator.py) · [TypeScript](incremental/evaluator.ts)

### 02 · Work stealing

**Why are workers idle while tasks wait?** Each worker takes its newest local task first. An idle worker can claim the oldest ready task in a peer’s queue. The running task stays put.

![An idle worker takes two waiting tasks. The batch finishes at tick three instead of tick five.](scheduling/work-stealing.gif)

This example assumes independent tasks and zero transfer cost. C++ and Python use a lock per queue. TypeScript uses a single coordinator. The caller supplies task execution, wakeups and shutdown.

[Chapter file](chapter-02.html) · [C++20](scheduling/work_stealing.hpp) · [Python](scheduling/work_stealing.py) · [TypeScript](scheduling/work_stealing.ts)

## Labs

Open `labs.html` to compare recorded executions. Each lab includes its source and a reproducible check.

| Lab | Question | What to compare |
| --- | --- | --- |
| [Render graph](01-render-graph/README.md) · C++20 | How many buffers does a frame need? | Inspect buffer lifetimes and compare every output pixel with eager evaluation. |
| [MVCC](02-mvcc/README.md) · Python | When can two valid writes break a constraint? | Compare the snapshots and commits in three transaction schedules. |

## License

The code, diagrams and tutorials are available under the [MIT License](LICENSE). The embedded Comic Neue fonts retain the [SIL Open Font License 1.1](THIRD_PARTY_NOTICES.md).
