# Working on Architecture by Example

Each chapter starts with one engineering question. Show the decision in a diagram, express it in pseudocode and link the decisive lines to the three implementations. Keep the example independent of any specific application.

## Edit

| Change | Source |
| --- | --- |
| Directory and chapter content | `index.html`, `chapter-*.html` |
| Reference implementations | `incremental/evaluator.*`, `scheduling/work_stealing.*`, `event_loop/loop.*`, `admission/bounded_queue.*` |
| Shared controls, source viewer and comparison styles | `book/playback.js`, `book/source.js`, `book/reader.css` |
| Language switching and Simplified Chinese | `book/locale.js`, `book/zh-CN.json` |

The directory and chapters are editable HTML. Keep [English](README.md) and [Simplified Chinese](README.zh-CN.md) chapter links in sync. The build refreshes the marked blocks and embedded source files. Edit the original source files for those sections.

For each highlighted operation, give `LINKS` in `build.py` a unique source fragment in each language. The build checks the match and embeds its line number.

English text doubles as the translation key. Mark static text with `data-i18n` and wrap dynamic labels in `translate()`. Keep the matching keys and numbered placeholders in the Chinese catalog up to date. Only put trusted markup in the catalog.

## Build and test

The build uses only Python 3.10+ and its standard library. The tests also require a C++ compiler and Deno 2. C++ examples compile independently. Set `CXX` to choose the compiler and `CXXFLAGS` to override the language mode or add other flags. Run from the repository root.

```sh
python3 build.py
python3 tests/check.py
```

The checks exercise all patterns in all three languages and verify local links and embedded code. No web server is required.

Open `index.html` on both a wide and a narrow screen. Switch reading languages during playback, compare both scenarios, step through the diagram and follow each highlighted line into the code. Check the copy and download actions. Include rebuilt pages with the changes that produced them.

For a portable snapshot of the committed files, run the following command.

```sh
git archive --format=zip --prefix=architecture-by-example/ -o ../architecture-by-example.zip HEAD
```
