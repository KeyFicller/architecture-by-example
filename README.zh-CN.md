# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

从常见的工程难题出发，用交互图拆解软件架构。改变一个设计决策，观察它的影响，理解背后的取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 规则归属](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

改一条规则，为什么两个模块都得改？

[![两个入口各自校验时结果不一致，交给同一模块后结果一致。](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

三个模块各读一次，能只发一个请求吗？

[![三次独立读取怎样合成一个请求？](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 乐观锁](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

两次加一，为什么只加了一次？

[![核对版本，阻止基于旧值的写入覆盖第一次加一。](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 分布式追踪](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

请求 X 慢在哪一步？

[![通过父子调用关系找出请求 X 中耗时 80 毫秒的那一步。](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · 事件循环与取消](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

A 在等数据，为什么 B 也得等？

[![同一条线程上，A 等待时，B 可以先执行。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
