# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

Explore recurring software design problems through interactive diagrams. Change one architectural decision, trace its effects, and see where the trade-offs appear.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Rule ownership](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

Both pass the tests. Are they equally safe?

[![Both designs reject 9 until a new entry skips the check.](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [02 · Batch loading](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

Can starting later finish sooner?

[![Waiting 3 ms finishes all reads sooner than sending immediately. Waiting 9 ms loses that advantage.](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · Optimistic locking](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

Does less waiting mean faster writes?

[![Changing B’s arrival reverses the cost of waiting versus retrying.](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [04 · Distributed tracing](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

Can the same logs describe two different call trees?

[![Two trees match the same durations. The parent ID rules one out.](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · Event loop and cancellation](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

Where does a task live while it waits?

[![Three independent tasks can wait on three stacks or keep their next steps as callbacks and share a thread.](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
