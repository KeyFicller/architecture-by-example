"""Verify the published pages and exercise the examples in three languages."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
import os
from pathlib import Path
from queue import Empty
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import Mock
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from book.build import CHAPTERS, PAGES, chapter_html, chapter_path, localize
from patterns.batch_loading.batch_loading import load
from patterns.bounded_queue.bounded_queue import BoundedQueue
from patterns.event_loop.loop import Loop
from patterns.change_pruning.evaluator import Evaluator
from patterns.module_boundaries.module_boundaries import (
    Reference, assemble, impact, packages, preview, validate, verify, write,
)
from patterns.paged_allocation.page_pool import PagePool
from patterns.work_stealing.work_stealing import ReadyQueues


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag in ("a", "img", "script", "link"):
            self.targets.extend(v for k, v in attrs if k in ("href", "src"))


class Guide(unittest.TestCase):
    def test_pages(self):
        for name in ("index", *PAGES):
            with self.subTest(page=name):
                page = ROOT / "index.html" if name == "index" else chapter_path(name)
                html = page.read_text(encoding="utf-8")
                if name in PAGES:
                    expected = chapter_html(name)
                else:
                    expected = localize(html, name)
                if expected != html:
                    self.fail(f"Stale {page}. Run python3 book/build.py")
                links = Links()
                links.feed(html)
                for url in links.targets:
                    path = urlsplit(url)
                    if path.path and not path.scheme:
                        self.assertTrue((page.parent / path.path).is_file(), url)

    def test_legacy_bookmarks(self):
        redirects = (ROOT / "404.html").read_text(encoding="utf-8")
        for name in CHAPTERS:
            slug = chapter_path(name).parent.name
            self.assertIn(f"'{name}.html': '{slug}'", redirects)

    def test_readme_links(self):
        site = "https://keyficller.github.io/architecture-by-example/"
        for doc, other, lang in (("README.md", "README.zh-CN.md", "en"),
                                 ("README.zh-CN.md", "README.md", "zh-CN")):
            text = (ROOT / doc).read_text(encoding="utf-8")
            self.assertIn(f"]({other})", text)
            self.assertIn(f"({site}?lang={lang})", text)
            for name in CHAPTERS:
                page = chapter_path(name).relative_to(ROOT)
                target = f"({site}{page}?lang={lang}#design)"
                preview = page.with_name(f"preview.{lang}.gif")
                self.assertEqual(text.count(target), 2, name)
                self.assertIn(f"({site}{preview})]{target}", text)
                self.assertTrue((ROOT / preview).is_file())
            for url in re.findall(r'\]\(([^)]+)\)', text):
                path = urlsplit(url)
                if path.path and not path.scheme:
                    self.assertTrue((ROOT / path.path).is_file(), url)

    def test_batch_loading(self):
        keys = [7, 2, 7, 9, 2, 5]
        for limit, batches in [(2, [[7, 2], [9, 5]]), (3, [[7, 2, 9], [5]]), (10, [[7, 2, 9, 5]])]:
            calls = []

            def fetch(ids):
                calls.append(ids)
                return {k: k * 10 for k in reversed(ids) if k != 9}

            self.assertEqual(load(keys, limit, fetch), [70, 20, 70, None, 20, 50])
            self.assertEqual(calls, batches)

    def test_batch_edges(self):
        fetch = Mock(side_effect=RuntimeError("source failed"))
        self.assertEqual(load([], 1, fetch), [])
        for invalid in (0, -1):
            with self.assertRaises(ValueError):
                load([1], invalid, fetch)
        fetch.assert_not_called()
        with self.assertRaisesRegex(RuntimeError, "source failed"):
            load([0, 1], 1, fetch)
        fetch.assert_called_once_with([0])
        self.assertEqual(load([0, 2, 2], 1, lambda ids: {0: 0} if 0 in ids else {}), [0, None, None])

    def test_page_table(self):
        for layout in ([1, 3, 5, 7], [1, 2, 3, 4]):
            with self.subTest(layout=layout):
                pool = PagePool(8)
                for i in range(8):
                    self.assertTrue(pool.allocate(i, 1))
                    self.assertEqual(pool.frame(i, 0), i)
                for i in reversed(layout):
                    self.assertTrue(pool.release(i))

                self.assertFalse(pool.allocate("data", 5))
                self.assertTrue(pool.allocate("data", 3))
                self.assertFalse(pool.allocate("data", 1))
                self.assertEqual([pool.frame("data", i) for i in range(3)], layout[:3])
                for bad_page in (-1, 3):
                    with self.assertRaises(IndexError):
                        pool.frame("data", bad_page)
                self.assertTrue(pool.allocate("last", 1))
                self.assertEqual(pool.frame("last", 0), layout[-1])
                self.assertFalse(pool.allocate("more", 1))
                self.assertTrue(pool.release("data"))
                self.assertFalse(pool.release("data"))
                with self.assertRaises(KeyError):
                    pool.frame("data", 0)
                self.assertTrue(pool.allocate("more", 3))
                self.assertFalse(pool.allocate("extra", 1))

    def test_bounded_queue(self):
        queue = BoundedQueue[int](4)
        ids = iter(range(12))
        completed, refused = [], []
        for count in (4, 4, 4, 0):
            for _ in range(count):
                request = next(ids)
                if not queue.offer(request):
                    refused.append(request)
            completed.extend((queue.take(), queue.take()))
        self.assertEqual(completed, [0, 1, 2, 3, 4, 5, 8, 9])
        self.assertEqual(refused, [6, 7, 10, 11])
        with self.assertRaises(Empty):
            queue.take()
        with self.assertRaises(ValueError):
            BoundedQueue(0)

    def test_two_slots_leave_the_quiet_round_idle(self):
        queue = BoundedQueue[int](2)
        counts = []
        for arrivals in (4, 4, 4, 0):
            rejected = sum(not queue.offer(item) for item in range(arrivals))
            completed = 0
            for _ in range(2):
                try:
                    queue.take()
                except Empty:
                    break
                completed += 1
            counts.append((completed, rejected))
        self.assertEqual(counts, [(2, 2), (2, 2), (2, 2), (0, 0)])

    def test_last_queue_slot(self):
        queue = BoundedQueue[int](1)
        start = Barrier(2, timeout=5)

        def offer(item):
            start.wait()
            return queue.offer(item)

        with ThreadPoolExecutor(2) as workers:
            results = list(workers.map(offer, (0, 1)))
        self.assertEqual(sum(results), 1)
        self.assertEqual(queue.take(), results.index(True))

    def test_wait_and_resume(self):
        loop = Loop()
        events, trace = [], []
        loop.post(lambda: loop.wait_for(events.append, lambda: trace.append("A")))
        loop.post(lambda: trace.append("B"))
        self.assertTrue(loop.run_one())
        self.assertTrue(loop.run_one())
        self.assertFalse(loop.run_one())
        self.assertEqual(trace, ["B"])
        wake = events.pop()
        wake()
        wake()
        self.assertEqual(trace, ["B"])
        self.assertTrue(loop.run_one())
        self.assertEqual(trace, ["B", "A"])
        self.assertFalse(loop.run_one())

    def test_immediate_event_respects_ready_order(self):
        loop = Loop()
        trace = []
        loop.post(lambda: loop.wait_for(lambda wake: wake(), lambda: trace.append("A")))
        loop.post(lambda: trace.append("B"))
        loop.run_one()
        self.assertFalse(trace)
        loop.run_one()
        loop.run_one()
        self.assertEqual(trace, ["B", "A"])

    def test_app_isolates_the_native_result(self):
        read = assemble(lambda key: [b"a", b"", key.encode()])
        self.assertEqual(preview(read, "bc", 2), b"ab")
        self.assertTrue(validate(read, "bc", lambda data: data == b"abc"))
        results = []
        write(read, "bc", results.append)
        self.assertEqual(results, [b"abc"])
        self.assertEqual(assemble(lambda _: [])("key"), b"")

    def test_diagram_matches_sample(self):
        html = chapter_path("chapter-01").read_text(encoding="utf-8")
        graph, _ = json.JSONDecoder().raw_decode(html.split("const stable=", 1)[1])
        self.assertEqual({k: set(v) for k, v in graph.items()}, packages())

    def test_change_scope_and_cycle(self):
        graph = packages()
        self.assertEqual(impact(graph, "source"), {"source", "adapter"})
        self.assertEqual(impact(graph, "contract"), set(graph) - {"source"})
        for leak in ("source", "adapter"):
            graph["contract"] = {leak}
            self.assertEqual(impact(graph, "source"), set(graph))

    def test_core_without_adapter_in_all_languages(self):
        sample = ROOT / "patterns/module_boundaries"
        graph = packages()

        def run(root, loaded):
            self.assertEqual(loaded, {"preview", "contract"})
            with tempfile.TemporaryDirectory() as sandbox:
                dest = Path(sandbox) / "module_boundaries"
                dest.mkdir()
                # Keep the shared imports and only the sections in the declared closure.
                for ext in ("py", "ts", "hpp"):
                    filename = "module_boundaries." + ext
                    code = (sample / filename).read_text()
                    header, *sections = re.split(r"^(?:// )?#{12} (\w+)\.\w+\n", code, flags=re.M)
                    parts = dict(zip(sections[::2], sections[1::2]))
                    self.assertEqual(set(parts), set(graph) | {"app", "packages", "impact", "boundary"})
                    isolated = header + "".join(body for name, body in parts.items() if name in loaded)
                    (dest / filename).write_text(isolated)
                command = ("from module_boundaries import preview; "
                           "assert preview(lambda key: b'abc', 'k', 2) == b'ab'")
                subprocess.run([sys.executable, "-E", "-S", "-c", command],
                               cwd=dest, check=True)
                (dest / "check.ts").write_text(
                    'import {preview} from "./module_boundaries.ts";\n'
                    'if (preview(() => new Uint8Array([1,2]), "k", 1).length !== 1) throw Error();')
                subprocess.run(["deno", "run", "--no-config", "--check", "check.ts"],
                               cwd=dest, check=True)
                (dest / "check.cpp").write_text(
                    '#include "module_boundaries.hpp"\n'
                    'int main() { return core::preview([](const std::string&) { '
                    'return "abc"; }, "k", 2) != "ab"; }')
                compiler = os.environ.get("CXX", "c++")
                flags = shlex.split(os.environ.get("CXXFLAGS", ""))
                if not any(f.startswith("-std=") for f in flags):
                    flags.append("-std=c++14")
                subprocess.run([compiler, *flags, "check.cpp", "-o", "check"], cwd=dest, check=True)
                subprocess.run([str(dest / "check")], cwd=dest, check=True)
            return True

        refs = [Reference("preview", "contract", True)]
        self.assertEqual(verify("preview", graph, refs, run), "pass")

    def test_contract_does_not_construct_the_adapter(self):
        graph = packages()
        for consumer in ("preview", "validate", "write"):
            self.assertEqual(verify(consumer, graph, [], lambda _, loaded:
                                    loaded == {consumer, "contract"}), "pass")
        for target in ("adapter", "source"):
            self.assertEqual(verify("preview", graph, [Reference("contract", target, True)],
                                    lambda *_: True), "undeclared")

    def test_boundary_direct_dependency(self):
        graph = {"app": {"api"}, "api": {"base"}, "base": set()}
        run = Mock()
        self.assertEqual(verify("app", graph, [Reference("app", "base", True)], run),
                         "undeclared")
        self.assertEqual(verify("app", graph, [Reference("base", "app", True)], run),
                         "undeclared")
        self.assertEqual(verify("app", graph, [Reference("api", "base", False)], run),
                         "private")
        run.assert_not_called()

    def test_boundary_isolation(self):
        graph = {"app": {"api", "ui"}, "api": {"base"}, "ui": {"base"},
                 "base": set(), "unused": set()}
        refs = [Reference("base", "base", False), Reference("app", "api", True),
                Reference("unused", "api", False)]
        run = Mock(return_value=True)
        self.assertEqual(verify("app", graph, refs, run), "pass")
        run.assert_called_once_with("app", {"app", "api", "ui", "base"})
        self.assertEqual(verify("base", graph, refs, lambda _, loaded: "ui" in loaded),
                         "isolation")

    def test_boundary_boot_in_fresh_process(self):
        # A dynamic import in startup code bypasses the reference list.
        with tempfile.TemporaryDirectory() as directory:
            packages = Path(directory)
            (packages / "base.py").write_text("import importlib; importlib.import_module('feature')")
            (packages / "feature.py").write_text("ready = True")
            def run(root, loaded):
                with tempfile.TemporaryDirectory() as sandbox:
                    for pkg in loaded:
                        shutil.copy(packages / (pkg + ".py"), sandbox)
                    return subprocess.run([sys.executable, "-E", "-S", "-c", "import " + root],
                                          cwd=sandbox, capture_output=True).returncode == 0
            self.assertTrue(run("base", {"base", "feature"}))
            graph = {"base": set(), "feature": {"base"}}
            self.assertEqual(verify("base", graph, [], run), "isolation")
            (packages / "base.py").write_text("ready = True")
            self.assertEqual(verify("base", graph, [], run), "pass")

    def test_change_pruning(self):
        merge = Mock(side_effect=max)
        finish = Mock(side_effect=lambda x: x * 2)
        rules = {
            "left": lambda get: get("pair")[0],
            "right": lambda get: get("pair")[1],
            "merge": lambda get: merge(get("left"), get("right")),
            "output": lambda get: finish(get("merge")),
            "bypass": lambda get: get("merge") + get("pair")[1],
        }
        graph = Evaluator(lambda key, get: rules[key](get))
        graph.set("pair", (3, 1))
        self.assertEqual(graph.read("output"), 6)
        self.assertEqual(graph.read("bypass"), 4)
        graph.set("pair", (3, 2))
        self.assertEqual(graph.read("output"), 6)
        self.assertEqual(graph.read("bypass"), 5)
        self.assertEqual((merge.call_count, finish.call_count), (2, 1))
        graph.set("pair", (3, 4))
        self.assertEqual(graph.read("output"), 8)
        self.assertEqual(graph.read("output"), 8)
        self.assertEqual((merge.call_count, finish.call_count), (3, 2))

    def test_dynamic_reads_and_failure(self):
        choose = Mock(side_effect=lambda get: get(get("selector")))
        graph = Evaluator(lambda key, get: choose(get) if key == "choice" else get(key))
        graph.set("selector", "left")
        graph.set("left", 1)
        graph.set("right", 1)
        self.assertEqual(graph.read("choice"), 1)
        graph.set("selector", "right")
        self.assertEqual(graph.read("choice"), 1)
        graph.set("left", 2)
        self.assertFalse(graph.graph["choice"].dirty)
        graph.set("right", 2)
        self.assertEqual(graph.read("choice"), 2)
        self.assertEqual(choose.call_count, 3)
        graph.set("selector", "choice")
        with self.assertRaisesRegex(ValueError, "cycle"):
            graph.read("choice")
        graph.set("selector", "left")
        self.assertEqual(graph.read("choice"), 2)

    def test_skyframe_trace(self):
        trace = []
        def run(key, get):
            if key == "link":
                value = tuple(map(get, "ABC"))
            elif key == "C":
                value = get("private")
            else:
                value = get("shared")[int(key == "B")]
            trace.append(key)
            return value
        graph = Evaluator(run)
        graph.set("private", 0)
        for value, target, calls in [
            ((1, 1, "a"), (1, 1, 0), "ABClink"),
            ((1, 1, "b"), (1, 1, 0), "AB"),
            ((2, 1, "a"), (2, 1, 0), "ABlink"),
        ]:
            trace.clear()
            graph.set("shared", value)
            self.assertEqual(graph.read("link"), target)
            self.assertEqual("".join(trace), calls)

    def test_running_task_cannot_be_stolen(self):
        queues = ReadyQueues[int](2)
        queues.push(0, 5)
        self.assertEqual(queues.take(0), 5)
        with self.assertRaises(Empty):
            queues.take(1)

    def test_wake_does_not_interrupt_a_callback(self):
        loop = Loop()
        trace = []
        events = []
        loop.wait_for(events.append, lambda: trace.append("resume A"))

        def run_b():
            trace.append("start B")
            events.pop()()
            trace.append("finish B")

        loop.post(run_b)
        loop.run_one()
        self.assertEqual(trace, ["start B", "finish B"])
        loop.run_one()
        self.assertEqual(trace[-1], "resume A")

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
        compiler = os.environ.get("CXX", "c++")
        flags = shlex.split(os.environ.get("CXXFLAGS", ""))
        with tempfile.TemporaryDirectory() as tmp:
            for source in PAGES.values():
                name = Path(source).name
                with self.subTest(example=name):
                    exe = Path(tmp) / name
                    standard = [] if any(f.startswith("-std=") for f in flags) else [
                        "-std=c++14" if name == "loop" else "-std=c++17"
                    ]
                    subprocess.run([compiler, *standard, *flags, "-pthread", "-Wall",
                                    "-Wextra", "-pedantic", "-I.", f"tests/{name}.cpp",
                                    "-o", str(exe)], cwd=ROOT, check=True)
                    subprocess.run([str(exe)], timeout=30, check=True)

    def test_typescript(self):
        subprocess.run(["deno", "test", "--no-config", "tests/examples.ts"],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
