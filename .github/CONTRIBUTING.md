# Working on Architecture by Example

Each pattern starts with an engineering problem. Change one condition in the diagram, show its effect, then connect the decisive lines of pseudocode to the implementations.

## Project layout

| Path | Contents |
| --- | --- |
| [patterns/](../patterns/) | One directory per pattern. Each contains `index.html`, two localized GIF previews and the C++, Python and TypeScript implementations. |
| [book/](../book/) | Shared reader controls, styles, translations, font license and build script. |
| [tests/](../tests/) | Executable examples, page checks and gallery checks. |
| [index.html](../index.html) | Online and offline entry point. |

## Edit a pattern

Edit the chapter HTML and the three source files in the pattern directory. The build refreshes the marked blocks and embedded code in place. Keep the original source files authoritative.

- Register each chapter and its source path in `CHAPTERS` in [book/build.py](../book/build.py). For each highlighted operation, give `LINKS` a unique source fragment in each language.
- Mark static text with `data-i18n` and wrap dynamic labels in `translate()`. English text doubles as the key in [book/zh-CN.json](../book/zh-CN.json). Preserve numbered placeholders and use only trusted markup.
- Keep the [English](../README.md) and [Chinese](../README.zh-CN.md) galleries in sync. Each card gives the pattern name, a situation where it applies and a linked `preview.en.gif` or `preview.zh-CN.gif`.
- Use explicit relative paths ending in `index.html` inside the guide so chapter navigation also works offline. [404.html](../404.html) forwards legacy chapter bookmarks on GitHub Pages.

## Build and test

Run from the repository root with Python 3.10 or newer. The build uses only the standard library. Tests also require a C++ compiler and Deno 2. Set `CXX` to choose the compiler and `CXXFLAGS` to override the language mode or add flags.

```sh
python3 book/build.py
python3 tests/check.py
```

Open `index.html` on a wide screen and a narrow one. Compare both scenarios, switch reading languages during playback and follow each highlighted operation into the code. Check copy and download. Include rebuilt pages in the same commit.

To package the committed guide for offline use, run the following command.

```sh
git archive --format=zip --prefix=architecture-by-example/ -o ../architecture-by-example.zip HEAD
```
