<a name="english"></a>

# Architecture by Example

[中文](#zh-cn) / **EN**　 · 　**[Try it online →](https://keyficller.github.io/architecture-by-example/?lang=en)**

Step through a hand-drawn diagram. Select a highlighted line of pseudocode to see how it works in C++20, Python or TypeScript.

| Interactive chapter | Engineering question | Design decision |
| --- | --- | --- |
| [01 · Change pruning](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design) | When can recomputation stop? | Stop along a path when a node’s output stays the same. |
| [02 · Work stealing](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=en#design) | Why are workers idle while tasks wait? | Let idle workers take unclaimed tasks from busy peers. |

[![An unchanged merge result stops recomputation.](incremental/propagation.gif)](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=en#design)

**Offline** · Download the ZIP, extract it and open `index.html` in a browser.

[Build and test](CONTRIBUTING.md) · [MIT License](LICENSE) · [Font license](THIRD_PARTY_NOTICES.md)

---

<a name="zh-cn"></a>

## 架构设计实例

**中文** / [EN](#english)　 · 　**[在线体验 →](https://keyficller.github.io/architecture-by-example/?lang=zh-CN)**

逐步播放手绘架构图，点选伪代码中的高亮行，查看对应的 C++20、Python 或 TypeScript 实现。

| 交互章节 | 工程问题 | 设计思路 |
| --- | --- | --- |
| [01 · 变更剪枝](https://keyficller.github.io/architecture-by-example/chapter-01.html?lang=zh-CN#design) | 重算到哪里可以停？ | 节点输出不变，重算就在这条路径上停止。 |
| [02 · 工作窃取](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design) | 任务还在排队，为什么有线程闲着？ | 让空闲线程从忙碌线程的队列中取走待执行的任务。 |

[![空闲线程接手两个短任务，整批任务提前完成。](scheduling/work-stealing.gif)](https://keyficller.github.io/architecture-by-example/chapter-02.html?lang=zh-CN#design)

**离线阅读** · 下载并解压 ZIP，用浏览器打开 `index.html`。

[构建与测试](CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [字体许可](THIRD_PARTY_NOTICES.md)
