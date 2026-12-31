# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

点击任一模式，逐步查看架构图、伪代码和 **C++**、**Python**、**TypeScript** 参考实现。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 变更剪枝](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/index.html?lang=zh-CN#design)

输入频繁变化。即使中间结果没变，下游仍在重复计算。

[![汇合结果不变时下游复用缓存，增加一条直接依赖后下游重算。](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 工作窃取](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=zh-CN#design)

有的线程已经空闲，其他线程的队列里还有能独立执行的任务。

[![空闲线程从忙碌线程的队列中取走两个短任务。](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 事件循环](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

一个请求在等 I/O，同一线程上已经就绪的请求也被迫等待。

[![A 等待 I/O 时，线程先执行 B。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 有界队列](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=zh-CN#design)

请求到达得比处理得快。系统需要限制积压，允许拒绝新请求。

[![同一波请求下，有界队列拒绝超出容量的新请求。](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
