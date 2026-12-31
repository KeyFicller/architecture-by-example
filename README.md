# Architecture by Example

<a name="english"></a>[简体中文](#zh-cn) / **EN**　 · 　**[Try it online](https://keyficller.github.io/architecture-by-example/?lang=en)** · [Chapters](#chapters) · [Labs](#labs) · [Build and test](CONTRIBUTING.md)

**What can stop a change from propagating? What can an idle worker do about a full queue?** Step through each decision in a hand-drawn diagram, then follow the highlighted pseudocode into C++20, Python or TypeScript.

![A change branches in two. Only one branch changes its output. The merge absorbs that change and the final node reuses its result.](incremental/propagation.gif)

## Read offline

Download the repository with **Code → Download ZIP**, extract it and open `index.html` in a browser. The chapters run offline. No install, build or server is required.

Choose **中文** or **EN** in the header. Pause the animation, use the arrows to step through it and select a highlighted algorithm line to see the corresponding implementation. Switching languages keeps your place.

## Chapters

### 01 · Change pruning

**When can recomputation stop?** A node has to run again when one of its inputs changes. If the result stays the same, nodes that depend only on that result can reuse their cached values.

The evaluator assumes pure functions, immutable values and a fixed, acyclic graph. Each read visits the requested dependencies. An unchanged output saves downstream computation, though the traversal still has a cost.

**[Open interactive chapter](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design)** · [C++20](incremental/evaluator.hpp) · [Python](incremental/evaluator.py) · [TypeScript](incremental/evaluator.ts)

### 02 · Work stealing

**Why are workers idle while tasks wait?** Each worker takes its newest local task first. An idle worker can claim the oldest ready task in a peer’s queue. The running task stays put.

![An idle worker takes two waiting tasks. The batch finishes at tick three instead of tick five.](scheduling/work-stealing.gif)

This example assumes independent tasks and zero transfer cost. C++ and Python use a lock per queue. TypeScript uses a single coordinator. The caller supplies task execution, wakeups and shutdown.

**[Open interactive chapter](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=en#design)** · [C++20](scheduling/work_stealing.hpp) · [Python](scheduling/work_stealing.py) · [TypeScript](scheduling/work_stealing.ts)

## Labs

Select a lab to compare recorded executions online, or open `labs.html` offline.

| Lab | Question | What to compare |
| --- | --- | --- |
| [Render graph](https://keyficller.github.io/architecture-by-example/labs.html?lang=en#render-graph) · [Notes](01-render-graph/README.md) · C++20 | How many buffers does a frame need? | Inspect buffer lifetimes and compare every output pixel with eager evaluation. |
| [MVCC](https://keyficller.github.io/architecture-by-example/labs.html?lang=en#mvcc) · [Notes](02-mvcc/README.md) · Python | When can two valid writes break a constraint? | Compare the snapshots and commits in three transaction schedules. |

## License

The code, diagrams and tutorials are available under the [MIT License](LICENSE). The embedded Comic Neue fonts retain the [SIL Open Font License 1.1](THIRD_PARTY_NOTICES.md).

---

<a name="zh-cn"></a>**简体中文** / [EN](#english)　 · 　**[在线体验](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [章节](#章节) · [实验](#实验) · [构建与测试](CONTRIBUTING.md)

**改了一个输入，重算到哪里可以停？任务还在排队，为什么有线程闲着？** 每章用一张手绘动态图呈现架构决策。点选伪代码中高亮的那一行，就能看到它在 C++20、Python 和 TypeScript 中的写法。

![输入变化沿两条分支传播，只有一个分支的输出发生变化。汇合节点重算后输出不变，下游复用上次的结果。](incremental/propagation.gif)

## 离线阅读

在 GitHub 选择 **Code → Download ZIP**，解压后用浏览器打开 `index.html`。页面可以离线运行，无需安装依赖、编译或启动服务。

右上角可切换 **中文 / EN**。暂停动画后，用左右箭头逐步查看。切换阅读语言时，动画进度和当前代码位置会保留。

## 章节

### 01 · 变更剪枝

**重算到哪里可以停？** 输入变了，节点就需要重算。如果输出没变，只依赖这个输出的下游节点就可以复用缓存。

样板代码假设依赖图固定且无环，输入值不可变，计算使用纯函数。每次读取仍会遍历所需的依赖，剪枝省去的是下游重复计算的开销。

**[打开交互章节](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=zh-CN#design)** · [C++20](incremental/evaluator.hpp) · [Python](incremental/evaluator.py) · [TypeScript](incremental/evaluator.ts)

### 02 · 工作窃取

**任务还在排队，为什么有线程闲着？** 线程优先执行自己队列里最新的任务。空闲时，它可以从其他线程的队列中取走等待最久的任务。已经开始的任务留在原线程上。

![空闲线程接手两个短任务，整批任务的完成时刻从 5 提前到 3。](scheduling/work-stealing.gif)

图中假设任务彼此独立，忽略转移开销。C++ 和 Python 为每个队列单独加锁，TypeScript 由单个调度端管理队列。任务执行、唤醒与退出由调用方决定。

**[打开交互章节](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design)** · [C++20](scheduling/work_stealing.hpp) · [Python](scheduling/work_stealing.py) · [TypeScript](scheduling/work_stealing.ts)

## 实验

点击实验名称，在线对照不同方案的执行记录。离线时可打开 `labs.html`。

| 实验 | 工程问题 | 观察重点 |
| --- | --- | --- |
| [渲染图](https://keyficller.github.io/architecture-by-example/labs.html?lang=zh-CN#render-graph) · [说明](01-render-graph/README.md) · C++20 | 渲染一帧需要多少个缓冲区？ | 追踪缓冲区的生命周期，逐像素对照全量执行结果。 |
| [MVCC](https://keyficller.github.io/architecture-by-example/labs.html?lang=zh-CN#mvcc) · [说明](02-mvcc/README.md) · Python | 两次写入各自都合法，为什么合在一起就违反了约束？ | 对比三种调度下事务读取的快照和最终提交的结果。 |

## 许可

代码、图示和教程采用 [MIT 许可证](LICENSE)。内嵌的 Comic Neue 字体保留 [SIL Open Font License 1.1](THIRD_PARTY_NOTICES.md)。
