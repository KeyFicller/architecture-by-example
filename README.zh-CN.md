# Architecture by Example

**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)** · [English](README.md)

一个工程问题，两种架构设计。改变一个条件，看结果有何不同。

<table>
<tr>
<td width="50%" valign="top">

### [01 · 规则归属](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

怎样让写入绕不过校验？

[![新入口漏了校验。能直连数据库时，无效数据就写进去了。](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [02 · 批量读取](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

三次读取能只发一次请求吗？

[![发出前的读取合成一次请求，后来者归入下一批。](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · 乐观锁](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

怎样避免覆盖别人的修改？

[![提交时检查版本，避免覆盖别人的修改。](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=zh-CN#design)

</td>
<td width="50%" valign="top">

### [04 · 分布式追踪](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

谁发起了这次慢调用？

[![父调用编号揭示了慢调用来自入口还是中间层。](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=zh-CN#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · 事件循环](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

等数据时，线程也得等吗？

[![等待数据时，线程可以执行其他任务。](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.zh-CN.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=zh-CN#design)

</td>
</tr>
</table>

**离线阅读** · [下载 ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)，解压后打开 `index.html`。

[构建与测试](.github/CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](book/THIRD_PARTY_NOTICES.md)
