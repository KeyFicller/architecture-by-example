# Architecture by Example

[English](README.md) · **[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)**

在手绘图下切换一个条件，看结果如何改变。点击伪代码中的高亮行，查看对应的 C++、Python 或 TypeScript 实现。

| 交互章节 | 工程问题 | 设计思路 |
| --- | --- | --- |
| [01 · 变更剪枝](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=zh-CN#design) | 重算到哪里可以停？ | 节点输出不变，重算就在这条路径上停止。 |
| [02 · 工作窃取](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design) | 任务还在排队，为什么有线程闲着？ | 让空闲线程从忙碌线程的队列中取走待执行的任务。 |
| [03 · 事件循环](https://keyficller.github.io/architecture-by-example/chapter-03.html?lang=zh-CN#design) | 一个请求在等待，为什么整个程序都停了？ | 挂起等待中的请求，等 I/O 完成后再把后续步骤放回队列。 |
| [04 · 有界队列](https://keyficller.github.io/architecture-by-example/chapter-04.html?lang=zh-CN#design) | 流量突然翻倍，怎样避免越忙越慢？ | 给队列设上限，满了就立即拒绝新请求。 |

[![空闲线程接手两个短任务，整批任务提前完成。](https://keyficller.github.io/architecture-by-example/scheduling/work-stealing.gif)](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design)

**离线阅读** · [下载](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)并解压 ZIP，用浏览器打开 `index.html`。

[构建与测试](CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](THIRD_PARTY_NOTICES.md)
