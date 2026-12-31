# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

Select a pattern to step through its diagram, pseudocode and **C++**, **Python** or **TypeScript** implementation.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Change Pruning](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/index.html?lang=en#design)

Inputs change often, yet downstream tasks keep recomputing the same results.

[![An unchanged merge result stops recomputation until a direct dependency bypasses it.](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/change_pruning/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [02 · Work Stealing](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=en#design)

One worker is idle while independent tasks wait in another worker’s queue.

[![An idle worker takes two ready tasks from a busy worker.](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/work_stealing/index.html?lang=en#design)

</td>
</tr>
<tr>
<td width="50%" valign="top">

### [03 · Event Loop](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

One request waiting for I/O stalls other requests on the same thread.

[![Request B runs while A waits for I/O on a single thread.](https://keyficller.github.io/architecture-by-example/patterns/event_loop/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/event_loop/index.html?lang=en#design)

</td>
<td width="50%" valign="top">

### [04 · Bounded Queue](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=en#design)

Requests outpace workers, and rejecting excess work is acceptable.

[![Two queues face the same burst. One limits the backlog by refusing excess requests.](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/bounded_queue/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
