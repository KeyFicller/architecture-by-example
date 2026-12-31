# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

剖析 Shopify、NGINX、vLLM 等主流软件的架构设计。每章从一个工程问题出发，用交互图展示关键机制，解释设计取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · Shopify · 模块化单体](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

换掉计税引擎，为什么不用改结账？

[![追踪结账、配送和税费组件之间的调用，更换计税引擎，再修复一处绕过公开接口的引用。](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 工作窃取](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=zh-CN#design)

有的线程闲着，别的队列里却有独立任务在等。

[![空闲线程从忙碌线程的队列中取走两个短任务。](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=zh-CN#design)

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
