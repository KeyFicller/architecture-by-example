# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

Explore recurring software design problems through interactive diagrams. Change one architectural decision, trace its effects, and see where the trade-offs appear.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Rule ownership](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

Why can a new entry point bypass a shared rule?

[![A direct write can bypass a shared check. Only the owner gets write access.](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [02 · Batch loading](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

How can independent readers send one request?

[![Three reads share one batch request.](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · Optimistic locking](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

Can you compute without holding the write lock?

[![Compare time spent waiting for a lock with time spent redoing stale work.](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [04 · Distributed tracing](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

The same module ran twice. Which call was slow?

[![Out-of-order records produce the same call tree when each carries its parent ID.](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · Event loop and cancellation](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

Why does one waiting task block the whole thread?

[![B runs while A waits for I/O on one thread.](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
