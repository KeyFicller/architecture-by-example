"""Verify the published pages and exercise the examples in three languages."""
import asyncio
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
from patterns.optimistic_locking.versioned import Store, attempt
from patterns.rule_ownership.owner import assemble, owner, handle
from patterns.tracing.trace import Context, Span, observe, rebuild
from patterns.batch_loading.batch_loading import Loader
from patterns.bounded_queue.bounded_queue import BoundedQueue
from patterns.event_loop.loop import Loop, cancel_group
from patterns.change_pruning.evaluator import Evaluator
from patterns.module_boundaries.module_boundaries import adapt, preview, run
from patterns.paged_allocation.page_pool import PagePool
from patterns.work_stealing.work_stealing import ReadyQueues


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        if tag in ("a", "img", "script", "link"):
            self.targets.extend(v for k, v in attrs if k in ("href", "src"))


class BatchLoading(unittest.IsolatedAsyncioTestCase):
    async def test_dispatch_boundary(self):
        loader = Loader()
        calls = []

        async def fetch(keys):
            calls.append(keys)
            return {1: len(calls) * 10}

        await loader.flush(fetch)
        a, b, c = loader.read(1), loader.read(2), loader.read(1)
        self.assertFalse(calls or a.done())
        await loader.flush(fetch)
        self.assertEqual(await asyncio.gather(a, b, c), [10, None, 10])
        late = loader.read(1)
        await loader.flush(fetch)
        self.assertEqual(await late, 20)
        self.assertEqual(calls, [[1, 2], [1]])

    async def test_new_read_during_flush(self):
        loader = Loader()
        first = loader.read(1)

        async def fetch(keys):
            nonlocal late
            late = loader.read(1)
            return {1: 0}

        late = None
        await loader.flush(fetch)
        self.assertEqual(await first, 0)
        self.assertFalse(late.done())
        await loader.flush(lambda keys: asyncio.sleep(0, result={1: 20}))
        self.assertEqual(await late, 20)

    async def test_failure_and_cancellation(self):
        loader = Loader()
        a, b, c = loader.read(1), loader.read(2), loader.read(1)
        a.cancel()

        async def fail(keys):
            raise RuntimeError("offline")

        await loader.flush(fail)
        for ticket in (b, c):
            with self.assertRaisesRegex(RuntimeError, "offline"):
                await ticket
        self.assertTrue(a.cancelled())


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

    def test_chapter_order_and_navigation(self):
        paths = [chapter_path(key) for key in CHAPTERS]
        home = (ROOT / "index.html").read_text()
        self.assertEqual(re.findall(r'<a class="chapter" href="(.*?)#design"', home),
                         [str(p.relative_to(ROOT)) for p in paths])
        for i, path in enumerate(paths):
            html = path.read_text()
            self.assertIn(f'class="tag" data-i18n>{i+1:02} · ', html)
            footer = html.split("<footer>")[1].split("</footer>")[0]
            self.assertEqual(re.findall(r'href="../(.*?)/index.html#design"', footer),
                             [p.parent.name for j, p in enumerate(paths) if abs(i - j) == 1])

    def test_only_owner_writes(self):
        writes = []
        submit = owner(8, writes.append)
        for entry in (submit, submit):
            self.assertFalse(handle(9, entry))
            self.assertTrue(handle(8, entry))
        self.assertEqual(writes, [8, 8])

    def test_entries_receive_only_submit(self):
        writes = []
        for limit, accepted in ((10, True), (8, False)):
            entry = assemble(limit, writes.append)
            self.assertEqual(entry(9), accepted)
        self.assertEqual(writes, [9])
        for ext in ("hpp", "py", "ts"):
            code = (ROOT / f"patterns/rule_ownership/owner.{ext}").read_text()
            entry_section = code.split("############ entry.")[1].split("############ assembly.")[0]
            self.assertNotRegex(entry_section, r"\b(write|owner|import|include)\b")

    def test_batch_window_and_serial_connection(self):
        html = chapter_path("chapter-02").read_text()
        script = html[html.index("  function plan("):html.index("  let scenario=")]
        script += """
            const examples = [0, 1, 3, 9].map(delay =>
                plan(delay).map(b => [b.reads.join(""), b.deadline, b.start, b.end]));
            console.log(JSON.stringify(examples));
        """
        output = subprocess.check_output(["deno", "eval", script], text=True)
        self.assertEqual(json.loads(output), [
            [["A", 0, 0, 4], ["B", 1, 4, 8], ["C", 3, 8, 12]],
            [["AB", 1, 1, 5], ["C", 4, 5, 9]],
            [["ABC", 3, 3, 7]],
            [["ABC", 9, 9, 13]],
        ])

    def test_durations_cannot_identify_a_parent(self):
        html = chapter_path("chapter-04").read_text()
        start = html.index("  const spans=")
        script = html[start:html.index("  controls(", start)]
        script += "console.log(JSON.stringify([candidate(true), candidate(false), spans]));"
        first, second, recorded = json.loads(subprocess.check_output(
            ["deno", "eval", script], text=True))

        def durations(tree):
            return sorted((s["name"], s["ms"]) for s in tree)

        def slow_parent(tree):
            return next(s["parent"] for s in tree if s["name"] == "B" and s["ms"] == 70)

        self.assertEqual(durations(first), durations(second))
        self.assertEqual((slow_parent(first), slow_parent(second)), (1, 3))
        self.assertEqual(second, recorded)

    def test_lock_vs_retry_timeline(self):
        html = chapter_path("chapter-03").read_text()
        start = html.index("  function race(")
        script = html[start:html.index("  controls(", start)]
        script += """
            const runs = [1, 5, 7].flatMap(t => [false, true].map(mode => {
                const {aEnd, bEnd} = race(t, mode);
                return [aEnd, bEnd];
            }));
            console.log(JSON.stringify(runs));
        """
        output = subprocess.check_output(["deno", "eval", script], text=True)
        self.assertEqual(json.loads(output), [
            [6, 8], [12, 3], [6, 8], [6, 9], [6, 9], [6, 9]
        ])

    def test_rebuild_out_of_order_spans(self):
        from itertools import permutations
        spans = [Span(Context("X", "1"), "", "A", 90, False),
                 Span(Context("X", "2"), "1", "B", 10, False),
                 Span(Context("X", "3"), "1", "C", 80, False),
                 Span(Context("X", "4"), "3", "B", 70, True)]
        other = Span(Context("Y", "4"), "3", "B", 5, False)
        for order in permutations(spans):
            index = rebuild([other, *order])
            self.assertCountEqual(index[Context("X", "1")], spans[1:3])
            self.assertEqual(index[Context("X", "3")], [spans[3]])
            self.assertEqual(index[Context("Y", "3")], [other])
        self.assertEqual(rebuild([spans[3]])[Context("X", "3")], [spans[3]])

    def test_concurrent_commits(self):
        store = Store(0)
        ready = Barrier(2)

        def change(value):
            ready.wait(timeout=5)
            return value + 1

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: attempt(store, change), range(2)))
        self.assertEqual(sorted(results), [False, True])
        self.assertTrue(attempt(store, lambda n: n + 1))
        self.assertEqual(store.read(), (2, 2))
        self.assertTrue(store.commit(2, 0))
        self.assertFalse(store.commit(0, 1))  # Same value, different version.

    def test_trace_preserves_parent_and_failure(self):
        spans = []

        def fail(ctx):
            raise ValueError("B failed")

        def call(ctx):
            observe(ctx, "2", "B", spans.append, fail)

        with self.assertRaisesRegex(ValueError, "B failed"):
            observe(Context("X", ""), "1", "A", spans.append, call)
        observe(Context("Y", ""), "1", "A", spans.append, lambda _: None)
        self.assertEqual([(s.current.trace, s.parent, s.failed) for s in spans],
                         [("X", "1", True), ("X", "", True), ("Y", "", False)])
        self.assertTrue(all(s.elapsed_ns >= 0 for s in spans))

    def test_cancel_children_before_and_after_wake(self):
        loop = Loop()
        events, done = [], []
        children = [loop.wait_for(events.append, lambda: done.append("A")) for _ in range(2)]
        events[0]()
        cancel_group(children)
        cancel_group(children)
        for wake in events:
            wake()
        loop.post(lambda: done.append("B"))
        self.assertTrue(loop.run_one())  # Skip the cancelled queue entry.
        self.assertEqual(done, [])
        self.assertTrue(loop.run_one())
        self.assertFalse(loop.run_one())
        self.assertEqual(done, ["B"])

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

    def test_event_loop_timeline(self):
        html = chapter_path("chapter-05").read_text()
        script = html[html.index("  function schedule("):html.index("  function story()")]
        script += """
            const cases = [[4, 2, true], [4, 2, false], [8, 2, true], [8, 2, false], [4, 6, false]];
            console.log(JSON.stringify(cases.map(args => {
                const {aStart, aEnd, bStart, bEnd} = schedule(...args);
                return [aStart, aEnd, bStart, bEnd];
            })));
        """
        output = subprocess.check_output(["deno", "eval", script], text=True)
        self.assertEqual(json.loads(output), [
            [4, 6, 6, 8], [4, 6, 0, 2],
            [8, 10, 10, 12], [8, 10, 0, 2],
            [6, 8, 0, 6],  # The loop cannot preempt B when I/O completes at 4.
        ])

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

    def test_adapter_joins_chunks_in_order(self):
        fetch = Mock(side_effect=[[b"a", b"", b"bc"], [], [b"\0", b"d"]])
        read = adapt(fetch)
        fetch.assert_not_called()
        self.assertEqual(preview(read, "first", 2), b"ab")
        fetch.assert_called_once_with("first")
        self.assertEqual(read("empty"), b"")
        self.assertEqual(read("last"), b"\0d")

    def test_wiring_preserves_the_callers_result(self):
        for parts in ([b"abc"], [b"a", b"bc"], [b"", b"ab", b"c"]):
            self.assertEqual(run(lambda _: parts, "k", 2), preview(lambda _: b"abc", "k", 2))

    def test_extension_points(self):
        for chapter in CHAPTERS:
            for ext in ("py", "ts", "hpp"):
                path = ROOT / f"{PAGES[chapter]}.{ext}"
                self.assertEqual(path.read_text().count("@to_implement"), 1, path)

    def test_diagram_change_scope_and_cycle(self):
        html = chapter_path("adapters").read_text()
        graph, _ = json.JSONDecoder().raw_decode(html.split("const stable=", 1)[1])
        script = html[html.index("  function impact("):html.index("  function select(")]
        script += """
            const graph = JSON.parse(Deno.args[0]);
            const affected = id => [...impact(graph, id).keys()].sort();
            const results = [affected("source"), affected("contract")];
            graph.contract.push("adapter");
            results.push(affected("source"));
            results.push([...impact(exposed, "source").keys()].sort());
            console.log(JSON.stringify(results));
        """
        output = subprocess.check_output(["deno", "eval", script, json.dumps(graph)], text=True)
        self.assertEqual(json.loads(output), [
            ["adapter", "source"], sorted(set(graph) - {"source"}), sorted(graph),
            sorted(set(graph) - {"adapter"})
        ])

    def test_core_without_adapter_in_all_languages(self):
        sample = ROOT / "patterns/module_boundaries"
        with tempfile.TemporaryDirectory() as sandbox:
            dest = Path(sandbox) / "module_boundaries"
            dest.mkdir()
            for ext in ("py", "ts", "hpp"):
                filename = "module_boundaries." + ext
                code = (sample / filename).read_text()
                header, *sections = re.split(r"^(?:// )?#{12} (\w+)\.\w+\n", code, flags=re.M)
                parts = dict(zip(sections[::2], sections[1::2]))
                self.assertEqual(set(parts), {"core", "adapter", "app"})
                (dest / filename).write_text(header + parts["core"])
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
            self.assertFalse(run("base", {"base"}))
            (packages / "base.py").write_text("ready = True")
            self.assertTrue(run("base", {"base"}))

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
