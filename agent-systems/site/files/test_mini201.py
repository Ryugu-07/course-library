"""Offline exercises. STUDENT=1 selects your implementation."""
import asyncio
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path

if os.getenv("STUDENT") == "1":
    import student201 as m
else:
    import mini201 as m


class Lab(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "t.db"
        self.db = m.connect(self.path)
        self.addCleanup(self.db.close)

    def test_01(self):
        with self.assertRaises(ValueError):
            m.verdict(set(), 1, [], 0)
        self.assertEqual(m.verdict({"x"}, 3, [("x", 2, True)], 0), ("blocked", ["x"]))
        self.assertEqual(m.verdict({"x"}, 3, [("x", 3, True)], 0), ("verified", []))
        self.assertEqual(m.verdict({"x"}, 3, [("x", 3, True), ("x", 3, False)], 1), ("active", ["x"]))

    def test_02(self):
        pool = [("a", "low", 1, 0), ("b", "high", 2, 1)]
        self.assertEqual(m.route(4, 2, False, pool), "a/low")
        self.assertEqual(m.route(3, 2, True, pool), "defer")
        self.assertEqual(m.route(4, 2, True, pool), "b/high")

    def test_03(self):
        self.assertEqual(m.checkpoint(self.db, "x", 0, {"a": 1}), 1)
        with self.assertRaises(ValueError):
            m.checkpoint(self.db, "x", 0, {})
        self.assertEqual(m.resume(self.db, "x"), (1, {"a": 1}))
        self.assertEqual(m.example(3, True), ("conflict", (2, {"step": "paused"})))

    def test_04(self):
        self.assertEqual([m.receive(self.db, "A", "B", 5, t, 3) for t in (4, 6, 8, 9)],
                         ["early", "queued", "duplicate", "expired"])

    def test_05(self):
        with self.assertRaises(TimeoutError):
            m.deliver(self.db, "one", "job", True)
        self.assertEqual(m.deliver(self.db, "one", "job"), "replayed")
        with self.assertRaises(ValueError):
            m.deliver(self.db, "one", "other")

    def test_06(self):
        self.assertEqual(m.example(6), (250, 130))
        self.assertIsNone(m.example(6, True))
        self.assertIsNone(m.locate((8, 4), (0, 0), 2, 1, 1, (1, 1, 4, 4)))

    def test_07(self):
        c = m.Control()
        c.transfer(True)
        self.assertEqual(c.commit(c.epoch, "x"), "discard")
        c.transfer(False)
        self.assertEqual(c.commit(1, "x"), "discard")
        self.assertEqual(c.commit(c.epoch, "x"), "applied")
        self.assertEqual(c.applied, ["x"])

    def test_08(self):
        self.assertEqual(m.interrupt(1000, 8000, 600, "submitted"),
                         dict(audio_end_ms=125, discard_ms=475, tool="reconcile"))
        with self.assertRaises(ValueError):
            m.interrupt(28801, 24000, 1200, "pending")

    def test_09(self):
        self.assertEqual(m.motion(4, [(2, 0, 0), (3, 0, 0), (4, 5, 2)]),
                         [(2, 2), (2, 0), (2, 0)])

    def test_10(self):
        calls = []

        async def run():
            calls.append("ran")
        with self.assertRaises(ValueError):
            asyncio.run(m.workflow({"x": ["x"], "y": []}, {"x": run, "y": run}))
        self.assertFalse(calls)
        self.assertEqual(m.example(10)[1]["merge"], 3)

    def test_11(self):
        self.assertEqual(m.example(11), ["completed", "duplicate", "terminal"])
        self.assertEqual(m.example(11, True)[2], "wrong-stream")

    def test_12(self):
        l = m.Lease()
        a, b = l.claim("A", 1, 3), l.claim("A", 4, 3)
        self.assertFalse(l.finish("A", a, 5, "old"))
        self.assertTrue(l.finish("A", b, 6, "new"))
        self.assertFalse(l.finish("A", b, 6, "again"))
        self.assertEqual(l.value, "new")

    def test_13(self):
        with self.db:
            self.db.execute("INSERT INTO quota VALUES ('a',5)")
        with self.assertRaises(ValueError):
            m.admit(self.db, ("a", {"x"}), "a", "x", -1)

        def request(i):
            with closing(sqlite3.connect(self.path)) as db:
                return m.admit(db, ("a", {"x"}), "a", "x", 1)
        with ThreadPoolExecutor(max_workers=6) as pool:
            self.assertEqual(list(pool.map(request, range(20))).count("admitted"), 5)
        self.assertEqual(m.example(13, True), ["denied", "denied"])

    def test_14(self):
        api = m.Service()
        api.start("A", "1", "a")
        api.start("B", "1", "a")
        self.assertEqual(api.after("A", 1), [])
        with self.assertRaises(ValueError):
            api.start("A", "1", "b")
        self.assertEqual(m.example(14), [])

    def test_15(self):
        self.assertEqual(m.prefix([1, 2, 3], [1, 4, 3, 5]), (1, 3))
        self.assertEqual(m.prefix([], [1]), (0, 1))

    def test_16(self):
        self.assertEqual(m.example(16), (False, "SVG", None))
        self.assertEqual(m.example(16, True), (False, None, None))

    def test_17(self):
        self.assertIsNone(m.metrics([(False, 5, 1)])["per_success"])
        self.assertEqual(m.metrics([(True, i, 1) for i in range(1, 21)])["p95_ms"], 19)
        self.assertEqual(m.example(17)["per_success"], 4.5)

    def test_18(self):
        self.assertEqual([v[1] for v in m.example(18).values()], [1, 1, 1])
        self.assertEqual([v[1] for v in m.example(18, True).values()], [1, 2, 2])

    def test_19(self):
        self.assertEqual(m.propose([("unknown", False)] * 3), set())
        self.assertEqual(m.example(19)[0], "candidate")
        self.assertEqual(m.example(19, True)[0], "reject")

    def test_20(self):
        self.assertEqual(m.advantages([0, 1, 2]), [-1, 0, 1])
        self.assertEqual(m.advantages([0, 0, 0]), [0, 0, 0])
        with self.assertRaises(ValueError):
            m.advantages([1])


@unittest.skipIf(os.getenv("STUDENT") == "1", "reference integration suite")
class Integration(unittest.TestCase):
    def test_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            cmd = [sys.executable, str(Path(__file__).with_name("mini201.py")), "resume", "--db", str(Path(folder)/"t.db")]
            self.assertEqual(json.loads(subprocess.check_output(cmd + ["--drop-ack"]))["status"], "unknown")
            restored = json.loads(subprocess.check_output(cmd))
            self.assertEqual(restored["receipt"], "replayed")
            self.assertEqual(restored, json.loads(subprocess.check_output(cmd)))
            self.assertEqual(restored["budget"], 0)

    def test_workshop(self):
        from workshop import run
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(run(root, True)["history"], ["patch"])
            self.assertEqual(run(root)["status"], "verified")
            self.assertEqual(run(root)["receipt"], "replayed")
            (root / "exercise.py").write_text("user edit")
            self.assertEqual(run(root)["status"], "conflict")
            self.assertEqual((root / "exercise.py").read_text(), "user edit")
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(run(Path(folder), provider=lambda *_: "test")["status"], "blocked")

    def test_projects(self):
        self.assertEqual(m.project("mini")["receipt"], "replayed")
        self.assertFalse(m.project("studio")["late_accepted"])
        self.assertEqual(m.project("dance")["position"], 2)
        self.assertEqual(m.project("tutor")[9], "ask")
        self.assertEqual(m.project("bot")[1], ["created", "quota"])
