# Architecture by Example

[简体中文](README.zh-CN.md) · **[Try it online →](https://keyficller.github.io/architecture-by-example/?lang=en)**

Change one condition in the diagram and compare the outcomes. Follow a highlighted line of pseudocode into C++, Python or TypeScript.

| Interactive chapter | Engineering question | Design decision |
| --- | --- | --- |
| [01 · Change pruning](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design) | When can recomputation stop? | Stop along a path when a node’s output stays the same. |
| [02 · Work stealing](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=en#design) | Why are workers idle while tasks wait? | Let idle workers take unclaimed tasks from busy peers. |
| [03 · Event loop](https://keyficller.github.io/architecture-by-example/chapter-03.html?lang=en#design) | Why does one slow request stall the rest? | Suspend the request and queue its next step when I/O completes. |
| [04 · Bounded queue](https://keyficller.github.io/architecture-by-example/chapter-04.html?lang=en#design) | How do you keep waits short when traffic doubles? | Limit the backlog and refuse new requests when the queue is full. |

[![An unchanged merge result stops recomputation.](https://keyficller.github.io/architecture-by-example/incremental/propagation.gif)](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design)

**Offline** · [Download the ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip), extract it and open `index.html` in a browser.

[Build and test](CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](THIRD_PARTY_NOTICES.md)
