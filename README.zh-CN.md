# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

从常见的工程难题出发，用交互图拆解软件架构。改变一个设计决策，观察它的影响，理解背后的取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 控制变更传播](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

为什么换个底层实现，上层也要跟着改？

[![数据源改变返回格式，观察依赖倒置如何缩小影响范围。](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

读一份 6 行的列表，为什么要查 7 次？

[![比较同一份列表逐行、并发和批量读取的查询次数。](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 事件循环](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

一个请求等 I/O，整个线程都被占住。

[![A 等待 I/O 时，线程先执行 B。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 有界队列](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=zh-CN#design)

请求积压过多，需要在队满时拒绝新请求。

[![同一波请求下，有界队列拒绝超出容量的新请求。](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · 分页分配](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/index.html?lang=zh-CN#design)

空闲内存总量足够，却找不到一块足够大的连续空间。

[![三个逻辑页分别映射到空闲的 1、3、5 号页框。](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
