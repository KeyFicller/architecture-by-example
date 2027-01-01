"""Embed translations and reference implementations in the offline guide."""
import json
import re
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
    "chapter-01": "patterns/rule_ownership/owner",
    "chapter-02": "patterns/batch_loading/batch_loading",
    "chapter-03": "patterns/optimistic_locking/versioned",
    "chapter-04": "patterns/tracing/trace",
    "chapter-05": "patterns/event_loop/loop",
}


# Keep standalone guides buildable when their chapter slot changes.
PAGES = {
    **CHAPTERS,
    "adapters": "patterns/module_boundaries/module_boundaries",
    "bounded-queue": "patterns/bounded_queue/bounded_queue",
    "paging": "patterns/paged_allocation/page_pool",
    "skyframe": "patterns/change_pruning/evaluator",
    "work-stealing": "patterns/work_stealing/work_stealing",
}


# One unique source fragment per pseudocode link, in C++, Python and TypeScript.
LINKS = {
    "chapter-01": {
        "bind": ("submit = owner(limit, write)",) * 3,
        "entry": ("return submit(amount)",) * 3,
        "guard": ("if (amount >", "if amount >", "if (amount >"),
        "write": ("write(amount)",) * 3,
    },
    "chapter-03": {
        "read": ("snap = store.read", "version = store.read", "snap = store.read"),
        "try": ("return store.commit",) * 3,
        "check": ("version != expected", "self._state[1] !=", "#version !=="),
        "publish": ("++version", "self._state = (new_value", "this.#version++"),
    },
    "chapter-04": {
        "group": ("].push_back(span)", "children.setdefault", "!.push(span)"),
        "context": ("current{caller.trace", "current = Context", "current = { trace"),
        "call": ("work(current)",) * 3,
        "emit": ("emit({current", "emit(Span", "emit({ current"),
    },
    "adapters": {
        "contract": ("using Read =", "Read = Callable", "type Read ="),
        "caller": ("return read(key)", "return read(key)", "return read(key)"),
        "wire": ("preview(adapt(fetch)", "preview(adapt(fetch)", "preview(adapt(fetch)"),
        "notify": ("value += chunk", 'b"".join(fetch(key))', "Uint8Array.from(bytes(key))"),
    },
    "skyframe": {
        "input": ("graph.at(dep).version !=", "if self.graph[dep].version !=", "!.version !== version"),
        "output": ("!added && !equal", "            elif not self.equal", "      } else if (!this.equal"),
    },
    "chapter-02": {
        "register": ("return pending[key].ticket", "return asyncio.shield", "return this.pending.get"),
        "detach": ("std::exchange(pending", "batch, self.pending", "const batch = this.pending"),
        "fetch": ("rows = fetch_many", "rows = await fetch_many", "rows = await fetchMany"),
        "resolve": ("slot.result.set_value", "ticket.set_result", "ticket.resolve"),
    },
    "work-stealing": {
        "local": ("claim(queues.at", "[worker].pop()", '.claim("back")'),
        "steal": ("claim(peer,", "[peer].popleft()", '.claim("front")'),
    },
    "chapter-05": {
        "group": ("cancel : children", "for cancel in children", "cancel of children"),
        "post": ("ready.push_back", "self._ready.append", "this.ready.push"),
        "start": ("start([this", "start(wake)", "start(() =>"),
        "wake": ("post([pending]", "self.post(run)", "this.post(() =>"),
        "cancel": ("return [pending]", "return cancel", "return () =>"),
        "run": ("    task();", "    task()", "    task();"),
    },
    "bounded-queue": {
        "limit": ("items.size() >=", "self._items.put_nowait(", "this.count >="),
        "take": ("items.front()", "self._items.get_nowait(", "const item = this.slots"),
    },
    "paging": {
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


def chapter_html(name):
    source = PAGES[name]
    page = chapter_path(name)
    html = localize(page.read_text(encoding="utf-8"), name)
    files = []
    for asset in ("reader.css", "comparison.css", "playback.js", "diagram.js", "source.js"):
        if asset in ("comparison.css", "playback.js", "diagram.js") and f"/* {asset} */" not in html:
            continue
        html = embed(html, asset, (ROOT / "book" / asset).read_text(encoding="utf-8"))
    if set(re.findall(r'<a [^>]*data-check="(.*?)"', html)) != LINKS[name].keys():
        raise ValueError(f"Check the pseudocode links in {name}")
    for i, extension in enumerate(("hpp", "py", "ts")):
        path = ROOT / f"{source}.{extension}"
        code = path.read_text(encoding="utf-8")
        lines = code.splitlines()
        checks = {}
        for label, markers in LINKS[name].items():
            rows = [n for n, line in enumerate(lines) if markers[i] in line]
            if len(rows) != 1 or rows[0] in checks:
                raise ValueError(f"{path} needs one unique match for {label}")
            checks[rows[0]] = label
        files.append({"name": path.name, "code": code, "checks": checks})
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
