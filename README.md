# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

Explore recurring software design problems through interactive diagrams. Change one architectural decision, trace its effects, and see where the trade-offs appear.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Rule ownership](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

Why does one rule change require edits in two modules?

[![Two entrances enforce different limits until one owner controls both writes.](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [02 · Batch loading](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

Can three independent reads share one request?

[![Three reads share one batch request.](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · Optimistic locking](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

Why do two increments sometimes add up to one?

[![A stale update overwrites an increment unless the store checks the version.](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [04 · Distributed tracing](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

Which call slowed down request X?

[![Parent links identify the slow call in request X.](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · Event loop and cancellation](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

If only A needs data, why does B have to wait?

[![B runs while A waits for I/O on one thread.](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
