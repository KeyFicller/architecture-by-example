# Architecture by Example

**[Interactive guide →](https://keyficller.github.io/architecture-by-example/?lang=en)** · [简体中文](README.zh-CN.md) · [Offline ZIP](https://github.com/KeyFicller/architecture-by-example/archive/refs/heads/main.zip)

When can a system safely **skip, move, defer, or refuse work**? Explore one decision at a time.

## The cost of one dependency

An input changes, but the merge result stays the same. **Must the last node run again?**

[![Change pruning in a dependency graph. The last node reuses its result until a direct edge connects it to the changed input.](https://keyficller.github.io/architecture-by-example/incremental/propagation.gif)](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design)

If the last node reads only the merge result, it can reuse its cached value. Add a direct dependency on the original input and it must run again. **The same edit now has a second path.**

## Design decisions

| Pattern | What the experiment reveals |
| :--- | :--- |
| [01 · Change pruning](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design) | An unchanged output stops propagation only along paths through that node. |
| [02 · Work stealing](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=en#design) | Split a 5-tick task into 3 + 1 + 1. Two workers can finish in 3 ticks. |
| [03 · Event loop](https://keyficller.github.io/architecture-by-example/chapter-03.html?lang=en#design) | I/O finishes at tick 4. The request resumes at tick 5, when the thread is free. |
| [04 · Bounded queue](https://keyficller.github.io/architecture-by-example/chapter-04.html?lang=en#design) | Halving capacity cuts waiting time but reduces completions from 8 to 6 in four rounds. |

Select a highlighted line of pseudocode to compare **C++**, **Python** and **TypeScript** implementations.

---

To read offline, extract the ZIP and open `index.html` in a browser.

[Build and test](CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](THIRD_PARTY_NOTICES.md)
