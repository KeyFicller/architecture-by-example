# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

从常见的工程难题出发，用交互图拆解软件架构。改变一个设计决策，观察它的影响，理解背后的取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 规则归属](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

规则已经共用，为什么新入口还能绕过它？

[![入口能绕过公共校验。收回直接写入权，规则才能覆盖所有路径。](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

各模块独立读取，怎么合成一次请求？

[![三次独立读取怎样合成一个请求？](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 乐观锁](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

计算很慢，必须一直锁住数据吗？

[![对比持锁等待和版本冲突后重算的代价。](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 分布式追踪](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

谁发起了那次慢调用？

[![记录到达顺序不同，按父调用标识还原出的调用树相同。](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · 事件循环与取消](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

一个任务等数据，为什么整条线程都停了？

[![同一条线程上，A 等待时，B 可以先执行。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
