"""Embed translations and reference implementations in the offline guide."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def localize(html, page):
    book = ROOT / "book"
    translations = {}
    for path in sorted(book.glob("*.json")):
        catalog = json.loads(path.read_text(encoding="utf-8"))
        translations[path.stem] = {**catalog["common"], **catalog[page]}
    data = json.dumps(translations, ensure_ascii=False, indent=2).replace("</", r"<\/")
    script = (book / "locale.js").read_text(encoding="utf-8").replace("/*TRANSLATIONS*/ {}", data)
    start, end = "/* LOCALE */", "/* END LOCALE */"
    before, rest = html.split(start)
    _, after = rest.split(end)
    return before + start + "\n" + script + end + after


CHAPTERS = {
    "chapter-01": "incremental/evaluator",
    "chapter-02": "scheduling/work_stealing",
    "chapter-03": "event_loop/loop",
    "chapter-04": "admission/bounded_queue",
}


def chapter_html(name, source):
    page = ROOT / (name + ".html")
    html = localize(page.read_text(encoding="utf-8"), name)
    files = []
    for extension in ("hpp", "py", "ts"):
        path = ROOT / (source + "." + extension)
        files.append({"name": path.name, "code": path.read_text(encoding="utf-8")})
    start, rest = html.split(" const files=")
    _, end = rest.split("\n", 1)
    code = json.dumps(files).replace("</", r"<\/")
    return start + " const files=" + code + ";\n" + end


def build():
    home = ROOT / "index.html"
    home.write_text(localize(home.read_text(encoding="utf-8"), "index"), encoding="utf-8")
    for name, source in CHAPTERS.items():
        (ROOT / (name + ".html")).write_text(chapter_html(name, source), encoding="utf-8")
    print("Built the offline guide. Open index.html")


if __name__ == "__main__":
    build()
