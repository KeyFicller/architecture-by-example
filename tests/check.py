"""Verify the published pages and exercise both examples in three languages."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
import os
from pathlib import Path
from queue import Empty
import re
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import Mock
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from build import CHAPTERS, chapter_html, localize
from incremental.evaluator import Input, Derived
from scheduling.work_stealing import ReadyQueues


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag in ("a", "img", "script", "link"):
            self.targets.extend(v for k, v in attrs if k in ("href", "src"))


class Guide(unittest.TestCase):
    def test_pages(self):
        for name in ("index", "labs", *CHAPTERS):
            with self.subTest(page=name):
                html = (ROOT / (name + ".html")).read_text(encoding="utf-8")
                if name in CHAPTERS:
                    expected = chapter_html(name, CHAPTERS[name])
                else:
                    expected = localize(html, name)
                if expected != html:
                    self.fail(f"Stale {name}.html. Run python3 build.py")
                links = Links()
                links.feed(html)
                for url in links.targets:
                    path = urlsplit(url)
                    if path.path and not path.scheme:
                        self.assertTrue((ROOT / path.path).is_file(), url)

    def test_lab_sources(self):
        html = (ROOT / "labs.html").read_text(encoding="utf-8")
        data = html.split("const {graph:g,logs,code}=", 1)[1]
        trace, _ = json.JSONDecoder().raw_decode(data)
        for filename, source in trace["code"].items():
            folder = "02-mvcc" if filename.endswith(".py") else "01-render-graph"
            self.assertEqual(source, (ROOT / folder / filename).read_text(encoding="utf-8"))

    def test_readme_links(self):
        for doc in ROOT.rglob("README*.md"):
            if "research" in doc.parts:
                continue
            for url in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding="utf-8")):
                path = urlsplit(url)
                if path.path and not path.scheme:
                    self.assertTrue((doc.parent / path.path).is_file(), f"{doc.name}: {url}")

    def test_change_pruning(self):
        source = Input((3, 1))
        left = Derived(lambda pair: pair[0], source)
        right = Derived(lambda pair: pair[1], source)
        merge = Mock(side_effect=max)
        finish = Mock(side_effect=lambda x: 2 * x)
        output = Derived(finish, Derived(merge, left, right))
        self.assertEqual(output.read(), 6)
        source.set((3, 2))
        self.assertEqual(output.read(), 6)
        self.assertEqual((merge.call_count, finish.call_count), (2, 1))
        source.set((3, 4))
        self.assertEqual(output.read(), 8)
        self.assertEqual(output.read(), 8)
        self.assertEqual((merge.call_count, finish.call_count), (3, 2))

    def test_claim_order(self):
        queues = ReadyQueues(2)
        for task in (1, None, 3):
            queues.push(0, task)
        self.assertEqual([queues.take(w) for w in (0, 1, 1)], [3, 1, None])
        with self.assertRaises(Empty):
            queues.take(0)

    def test_last_task(self):
        queues = ReadyQueues(2)
        start = Barrier(2, timeout=5)

        def claim(worker):
            start.wait()
            try:
                return [queues.take(worker)]
            except Empty:
                return []

        with ThreadPoolExecutor(2) as workers:
            for task in range(100):
                queues.push(0, task)
                owner, peer = workers.map(claim, (0, 1))
                self.assertEqual(owner + peer, [task])

    def test_cpp(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "examples"
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++20", "-pthread",
                            "-Wall", "-Wextra", "-pedantic", "-I.", "tests/examples.cpp",
                            "-o", str(exe)], cwd=ROOT, check=True)
            subprocess.run([str(exe)], timeout=30, check=True)

    def test_typescript(self):
        subprocess.run(["deno", "test", "--no-config", "tests/examples.ts"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
