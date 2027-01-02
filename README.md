# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

One engineering problem, two designs. Change one condition and compare the results.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Rule ownership](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

How can every write be checked?

[![A new entry skips validation. Only direct database access lets it save invalid data.](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/rule_ownership/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [02 · Batch loading](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

Can three reads share one request?

[![A read that arrives after dispatch goes into the next batch.](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/batch_loading/index.html?lang=en#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · Optimistic locking](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

How can we avoid overwriting someone else’s changes?

[![A version check prevents a stale write from overwriting a newer change.](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/optimistic_locking/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [04 · Distributed tracing](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

Who made the slow call?

[![Parent IDs show whether the slow call came from the entry or the middle layer.](https://keyficller.github.io/architecture-by-example/patterns/tracing/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/tracing/index.html?lang=en#design)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

### [05 · Event loop](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

Must a thread wait for data?

[![The thread can run other work while it waits for data.](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
