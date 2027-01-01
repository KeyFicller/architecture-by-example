# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

从常见的工程难题出发，用交互图拆解软件架构。改变一个设计决策，观察它的影响，理解背后的取舍。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 规则归属](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

测试都通过了，规则就可靠吗？

[![新增入口漏掉校验后，两种设计的结果出现分歧。](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

晚一点发请求，反而更快？

[![先等 3 ms，三次读取反而更早完成。等 9 ms 则得不偿失。](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 乐观锁](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

少等锁，写入就一定更快吗？

[![只改变 B 的到达时间，等待与重算的优劣就会反转。](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 分布式追踪](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

同一份日志，两棵调用树？

[![两棵树都符合这组耗时。父编号能排除其中一棵。](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · 事件循环与取消](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

线程让出去了，任务还在吗？

[![三个任务分别占住线程等待，或各自保存下一步，共用一条线程。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
