# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md)

Explore the architecture of Shopify, NGINX, vLLM and other widely used systems. Each chapter uses an interactive diagram to show how a design solves an engineering problem and what it costs.

<table>
<tr>
<td width="50%" valign="top">

### [01 · Shopify · Modular Monolith](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=en#design)

How can a team replace its tax engine without rewriting checkout?

[![Follow five stages from MVC folders to isolated packages. The dependency cycle survives a directory change and an API.](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/module_boundaries/index.html?lang=en#design)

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
<tr>
<td colspan="2" valign="top">

### [05 · Paged Allocation](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/index.html?lang=en#design)

There is enough free memory in total, but no single gap is large enough for the allocation.

[![Three logical pages map to free frames 1, 3 and 5.](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/preview.en.gif)](https://keyficller.github.io/architecture-by-example/patterns/paged_allocation/index.html?lang=en#design)

</td>
</tr>
</table>

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html`.

[Build and test](.github/CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](book/THIRD_PARTY_NOTICES.md)
