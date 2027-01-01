"""Embed translations and reference implementations in the offline guide."""
import base64
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def localize(html, page):
    book = ROOT / "book"
    translations = {}
    for path in sorted(book.glob("*.json")):
        catalog = json.loads(path.read_text(encoding="utf-8"))
        translations[path.stem] = {**catalog["common"], **catalog[page]}
    data = json.dumps(translations, ensure_ascii=False, indent=2).replace("</", r"<\/")
    script = (book / "locale.js").read_text(encoding="utf-8").replace("/*TRANSLATIONS*/ {}", data)
    return embed(html, "LOCALE", script)


CHAPTERS = {
    "chapter-01": "patterns/module_boundaries/boundary",
    "chapter-02": "patterns/work_stealing/work_stealing",
    "chapter-03": "patterns/event_loop/loop",
    "chapter-04": "patterns/bounded_queue/bounded_queue",
    "chapter-05": "patterns/paged_allocation/page_pool",
}


# Keep standalone guides buildable when their chapter slot changes.
PAGES = {**CHAPTERS, "skyframe": "patterns/change_pruning/evaluator"}


# One unique source fragment per pseudocode link, in C++, Python and TypeScript.
LINKS = {
    "chapter-01": {
        "private": ("if (!ref.exported)", "if not ref.exported:", "if (!ref.exported)"),
        "wire": ("return adapter::adapt(fetch)", "return adapt(fetch)", "return adapt(fetch)"),
        "notify": ("value.append(chunk)", 'return b"".join(fetch(key))', "value.set(chunk, offset)"),
        "reverse": ("callers.at(target).insert", "callers[target].add", "users.add(caller)"),
        "visit": ("affected.insert(caller)", "affected.add(caller)", "affected.add(caller)"),
        "input": ("!deps.at(ref.source)", "ref.target not in deps", "!deps.get(ref.source)"),
        "output": ("return boot_and_test(", "if boot_and_test(", "return bootAndTest("),
    },
    "skyframe": {
        "input": ("graph.at(dep).version !=", "if self.graph[dep].version !=", "!.version !== version"),
        "output": ("!added && !equal", "            elif not self.equal", "      } else if (!this.equal"),
    },
    "chapter-02": {
        "local": ("claim(queues.at", "[worker].pop()", '.claim("back")'),
        "steal": ("claim(peer,", "[peer].popleft()", '.claim("front")'),
    },
    "chapter-03": {
        "wake": ("post(std::exchange", "self.post(task)", "this.post(task)"),
        "run": ("    task();", "    task()", "    task();"),
    },
    "chapter-04": {
        "limit": ("items.size() >=", "self._items.put_nowait(", "this.count >="),
        "take": ("items.front()", "self._items.get_nowait(", "const item = this.slots"),
    },
    "chapter-05": {
        "map": ("frame = free.back()", "table[page] = self._free.pop()", "table[page] = this.free.pop()"),
        "lookup": ("return tables.at(key)", "return self._tables[key][page]", "return table[page]"),
    },
}


def embed(html, marker, content):
    start, end = f"/* {marker} */", f"/* END {marker} */"
    before, rest = html.split(start)
    _, after = rest.split(end)
    return before + start + "\n" + content + end + after


def chapter_path(name):
    return (ROOT / PAGES[name]).with_name("index.html")


# Optional multi-file samples, in reading order. Paths are relative to the chapter.
SAMPLES = {
    "chapter-01": ["contract", "adapter", "source", "app", "preview", "validate", "write",
                   "packages.json", "impact", "boundary"]
}


def bundle(directory, parts):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        license_file = {"name": "LICENSE", "code": (ROOT / "LICENSE").read_text(encoding="utf-8")}
        for part in [*parts, license_file]:
            info = zipfile.ZipInfo(directory + "/" + part["name"])
            archive.writestr(info, part["code"].encode("utf-8"))
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def chapter_html(name):
    source = PAGES[name]
    page = chapter_path(name)
    html = localize(page.read_text(encoding="utf-8"), name)
    files = []
    for asset in ("reader.css", "playback.js", "source.js"):
        if asset == "playback.js" and "/* playback.js */" not in html:
            continue
        html = embed(html, asset, (ROOT / "book" / asset).read_text(encoding="utf-8"))
    if set(re.findall(r'<a [^>]*data-check="(.*?)"', html)) != LINKS[name].keys():
        raise ValueError(f"Check the pseudocode links in {name}")
    for i, extension in enumerate(("hpp", "py", "ts")):
        parts = []
        for stem in SAMPLES.get(name, [Path(source).name]):
            filename = stem if Path(stem).suffix else f"{stem}.{extension}"
            code = (page.parent / filename).read_text(encoding="utf-8")
            parts.append({"name": filename, "code": code, "checks": {}})
        for label, markers in LINKS[name].items():
            rows = [(part, n) for part in parts for n, line in enumerate(part["code"].splitlines())
                    if markers[i] in line]
            if len(rows) != 1 or rows[0][1] in rows[0][0]["checks"]:
                raise ValueError(f"{source}.{extension} needs one unique match for {label}")
            part, line = rows[0]
            part["checks"][line] = label
        if len(parts) == 1:
            files.append(parts[0])
        else:
            directory = page.parent.name
            files.append({"name": directory, "parts": parts, "zip": bundle(directory, parts)})
    start, rest = html.split(" const files=")
    _, end = rest.split("\n", 1)
    code = json.dumps(files).replace("</", r"<\/")
    return start + " const files=" + code + ";\n" + end


def build():
    home = ROOT / "index.html"
    home.write_text(localize(home.read_text(encoding="utf-8"), "index"), encoding="utf-8")
    for name in PAGES:
        chapter_path(name).write_text(chapter_html(name), encoding="utf-8")
    print("Built the offline guide. Open index.html")


if __name__ == "__main__":
    build()
