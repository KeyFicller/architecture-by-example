# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md) · [下载离线版](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)

哪些计算可以省掉，哪些任务可以转交，哪些请求应该推迟或拒绝？每章只改一个条件，看结果如何变化。

## 多一条依赖，代价有多大？

输入变了，两个分支都重算了，汇合后的结果却和上次一样。**下游还要重算吗？**

[![变更剪枝演示。下游原本可以复用结果，增加一条直达原始输入的依赖后，下游需要重算。](https://keyficller.github.io/architecture-by-example/incremental/propagation.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=zh-CN#design)

**取决于下游读了什么。** 只读汇合结果，就能复用上次的计算。如果还直接读取原始输入，变化就会绕过汇合节点，下游仍得重算。

## 设计取舍

| 架构模式 | 改变一个条件之后 |
| :--- | :--- |
| [01 · 变更剪枝](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=zh-CN#design) | 一个节点的输出不变，就能截断经过它的变化。其他路径仍可能触发重算。 |
| [02 · 工作窃取](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design) | 把耗时 5 格的任务拆成 3、1、1 格的独立任务。两个线程只需 3 格就能完成。 |
| [03 · 事件循环](https://keyficller.github.io/architecture-by-example/chapter-03.html?lang=zh-CN#design) | I/O 在时刻 4 完成。另一个回调直到时刻 5 才让出线程，等待中的请求此时才能恢复。 |
| [04 · 有界队列](https://keyficller.github.io/architecture-by-example/chapter-04.html?lang=zh-CN#design) | 容量从 4 减到 2，接收的请求都能当轮完成，但四轮内完成的请求从 8 个降到了 6 个。 |

点击伪代码中的高亮行，即可对照 **C++**、**Python** 和 **TypeScript** 的实现。

---

离线阅读时，解压后用浏览器打开 `index.html` 即可。

[构建与测试](CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](THIRD_PARTY_NOTICES.md)
