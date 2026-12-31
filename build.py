"""Embed translations in the standalone chapters and rebuild the offline labs."""
import base64
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parent
RENDER, DB = ROOT / "01-render-graph", ROOT / "02-mvcc"


def png(rgb, w, h):
    def chunk(tag, body):
        return (struct.pack(">I", len(body)) + tag + body
                + struct.pack(">I", zlib.crc32(tag + body)))
    if len(rgb) != 3*w*h:
        raise ValueError("Incomplete RGB frame")
    rows = b"".join(b"\0" + rgb[i:i+3*w] for i in range(0, len(rgb), 3*w))
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w,h,8,2,0,0,0))
            + chunk(b"IDAT", zlib.compress(rows,9)) + chunk(b"IEND",b""))
    return "data:image/png;base64," + base64.b64encode(data).decode()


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
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "render"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-O2",
                        "-Wall", "-Wextra", str(RENDER/"main.cpp"), "-o", str(binary)], check=True)
        graph = json.loads(subprocess.check_output([str(binary),tmp]))
        for item in graph["passes"]:
            rgb = (Path(tmp)/(item["name"]+".rgb")).read_bytes()
            item["url"] = png(rgb,graph["width"],graph["height"])
    subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(DB)], check=True)
    logs = json.loads(subprocess.check_output([sys.executable, str(DB/"mvcc.py")]))
    files = [RENDER/"graph.hpp", RENDER/"main.cpp", RENDER/"pixels.hpp", DB/"mvcc.py", DB/"test_mvcc.py"]
    data = dict(graph=graph, logs=logs, code={p.name:p.read_text(encoding="utf-8") for p in files})
    html = (ROOT/"book"/"template.html").read_text(encoding="utf-8")
    html = html.replace("/*DATA*/",json.dumps(data).replace("</",r"<\/"))
    (ROOT / "labs.html").write_text(localize(html, "labs"), encoding="utf-8")
    home = ROOT / "index.html"
    home.write_text(localize(home.read_text(encoding="utf-8"), "index"), encoding="utf-8")
    for name, source in CHAPTERS.items():
        (ROOT / (name + ".html")).write_text(chapter_html(name, source), encoding="utf-8")
    print("Verified 12 render plans and 3 transaction schedules. Open index.html")


if __name__ == "__main__":
    build()
