# Working on Architecture by Example

Each chapter starts with one engineering question. Show the decision in a diagram, express it in pseudocode and link the decisive lines to the three implementations. Keep the example independent of any specific application.

## Edit

| Change | Source |
| --- | --- |
| Directory and chapter content | `index.html`, `chapter-01.html`, `chapter-02.html` |
| Reference implementations | `incremental/evaluator.*`, `scheduling/work_stealing.*` |
| Language switching and Simplified Chinese | `book/locale.js`, `book/zh-CN.json` |
| Lab interface | `book/template.html` |
| Lab data | `01-render-graph/`, `02-mvcc/` |

The directory and chapters are editable HTML. The build refreshes the marked locale blocks and each chapter’s embedded file list. Edit the original source files for those sections. The build generates all of `labs.html`.

English text doubles as the translation key. Mark static text with `data-i18n` and wrap dynamic labels in `translate()`. Keep the matching keys and numbered placeholders in the Chinese catalog up to date. Only put trusted markup in the catalog.

## Build and test

Use Python 3.10+, a C++20 compiler and Deno 2 for TypeScript tests. Set `CXX` to choose the compiler. Run from the repository root.

```sh
python3 build.py
python3 tests/check.py
```

The build runs the render graph verifier and MVCC tests, then embeds the lab traces, translations and source files. The checks exercise both patterns in all three languages and verify local links and embedded code. No web server is required.

Open `index.html` on both a wide and a narrow screen. Switch reading languages during playback, step through the diagram and follow each highlighted line into the code. Check the copy and download actions. Include rebuilt pages with the changes that produced them.

For a portable snapshot of the committed files, run the following command.

```sh
git archive --format=zip --prefix=architecture-by-example/ -o ../architecture-by-example.zip HEAD
```
