# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

从常见的工程难题出发，用交互图拆解软件架构。改变一个设计决策，观察它的影响，理解背后的取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 控制变更传播](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

一处格式变化，为什么三个模块都得改？

[![三个模块分别拼接，还是让适配器统一拼接？](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

三个模块各读一次，能只发一个请求吗？

[![三次独立读取怎样合成一个请求？](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 事件循环](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

A 在等数据，为什么 B 也得等？

[![同一条线程上，对比阻塞调用和事件循环中 B 的完成时间。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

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
