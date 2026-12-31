"""Agent 201. Offline lab, Python 3.11+. No shell, network or real device actions."""
import argparse
import asyncio
import json
import math
import sqlite3
import statistics
import tempfile
from contextlib import closing
from pathlib import Path


# 01 A plan can end while a goal stays open.
def verdict(required, revision, evidence, budget):
    # LAB 01 · 什么时候才算完成了目标？
    raise NotImplementedError("LAB 01")


# 02 A cost reservation is separate from the provider's effort hint.
def route(budget, reserve, hard, choices):
    # (model, effort, estimated upper cost, capability)
    # LAB 02 · 推理强度该花在哪一步？
    raise NotImplementedError("LAB 02")


# 03 One transaction and one revision check per transition.
def connect(path):
    db = sqlite3.connect(path, timeout=3)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS goals(
            id TEXT PRIMARY KEY, version INTEGER, body TEXT);
        CREATE TABLE IF NOT EXISTS inbox(
            source TEXT, event TEXT, slot INTEGER, PRIMARY KEY(source,event,slot));
        CREATE TABLE IF NOT EXISTS receipts(
            id TEXT PRIMARY KEY, payload TEXT);
        CREATE TABLE IF NOT EXISTS quota(
            tenant TEXT PRIMARY KEY, remaining INTEGER);
    """)
    return db


def checkpoint(db, key, expected, body):
    # LAB 03 · 关掉窗口，谁记得下一步？
    raise NotImplementedError("LAB 03")


def resume(db, key):
    row = db.execute("SELECT version,body FROM goals WHERE id=?", (key,)).fetchone()
    return (row[0], json.loads(row[1])) if row else (0, {})


# 04 A slot is the scheduled occurrence, never the delivery timestamp.
def receive(db, source, event, slot, now, ttl):
    # LAB 04 · 一个提醒为什么来了两次？
    raise NotImplementedError("LAB 04")


# 05 Simulated receiver owns a durable idempotency key and the effect itself.
def deliver(db, key, payload, drop_ack=False):
    # LAB 05 · 已经执行，回执却丢了
    raise NotImplementedError("LAB 05")


# 06 A frame has an origin and scale. Coordinates are local to its crop.
def locate(pixel, crop, scale, frame, current, box):
    # LAB 06 · 截图上的一点，落在了哪里？
    raise NotImplementedError("LAB 06")


# 07 The final check and the virtual click share a single event-loop turn.
class Control:
    def __init__(self):
        self.epoch = 1
        self.human = False
        self.applied = []

    def transfer(self, human):
        self.human = human
        self.epoch += 1

    def commit(self, epoch, action):
        # LAB 07 · 人接管过一次，旧动作还能执行吗？
        raise NotImplementedError("LAB 07")


# 08 Playhead counts samples actually heard, not packets received.
def interrupt(samples, sample_rate, sent_ms, tool_state):
    # LAB 08 · 用户只听见了前半句
    raise NotImplementedError("LAB 08")


# 09 Feedback from a small one-dimensional simulator.
def motion(target, frames, max_age=2, limit=2):
    # LAB 09 · 画面还在，动作已经迟到
    raise NotImplementedError("LAB 09")


# 10 Compile a bounded plan and execute only allowlisted pure functions.
async def workflow(graph, tools, width=2):
    # LAB 10 · 让程序决定下一步跑什么
    raise NotImplementedError("LAB 10")


async def unit(*parents):
    await asyncio.sleep(0)
    return 1 + sum(parents)


# 11 A small state machine, not a wire-compatible A2A server.
def accept(task, message):
    # LAB 11 · 同一段对话里，任务可以换几次？
    raise NotImplementedError("LAB 11")


# 12 Single coordinator, monotonic logical clock. Workers stage results.
class Lease:
    def __init__(self):
        self.owner, self.seq, self.until, self.value = None, 0, 0, None

    def claim(self, worker, now, ttl, capable=True):
        if self.value is not None or not capable or ttl <= 0 or now < self.until:
            return None
        self.owner, self.until = worker, now + ttl
        self.seq += 1
        return self.seq

    def finish(self, worker, seq, now, value):
        # LAB 12 · 两台机器都说自己完成了渲染
        raise NotImplementedError("LAB 12")


# 13 principal is injected by a trusted boundary, not read from a prompt.
def admit(db, principal, tenant, tool, cost):
    # LAB 13 · 谁有权花掉最后一份配额？
    raise NotImplementedError("LAB 13")


# 14 Virtual service. A new request ID is not a new operation.
class Service:
    def __init__(self):
        self.events, self.ops = [], {}

    def start(self, thread, key, prompt):
        # LAB 14 · 网络重连后，按钮还要再点一次吗？
        raise NotImplementedError("LAB 14")

    def after(self, thread, cursor):
        return [e for e in self.events if e[1] == thread and e[0] > cursor]


# 15 Input lists contain synthetic blocks, not tokenizer IDs.
def prefix(previous, current):
    # LAB 15 · 为什么只加一把工具，缓存就掉了？
    raise NotImplementedError("LAB 15")


# 16 Scope, version and expiry are independent.
class Memory:
    def __init__(self):
        self.rows = {}

    def put(self, scope, key, value, revision, expires, source):
        old = self.rows.get((scope, key))
        if old and revision <= old[0]:
            return False
        self.rows[scope, key] = (revision, value, expires, source)
        return True

    def read(self, scope, key, now):
        # LAB 16 · 记住一次纠正，何时该忘？
        raise NotImplementedError("LAB 16")


# 17 Nearest-rank p95. Include timeouts at their observed cutoff.
def metrics(rows):
    # LAB 17 · 每次调用更便宜，交付就更便宜吗？
    raise NotImplementedError("LAB 17")


# 18 Reopen the database at a controlled crash boundary.
def crash_trial(path, stable, cut):
    # LAB 18 · 把进程停在最坏的一瞬间
    raise NotImplementedError("LAB 18")


# 19 Distill a typed rule from repeated corrections. Never execute trace text.
def propose(trace):
    errors = [tag for tag, ok in trace if not ok]
    return {tag for tag in errors if tag in {"stale", "ambiguous"} and errors.count(tag) >= 2}


def audit_rule(rule, holdout):
    # LAB 19 · 一次成功修复，值得变成永久技能吗？
    raise NotImplementedError("LAB 19")


# 20 Group-relative credit, without gradient updates.
def advantages(rewards):
    # LAB 20 · 该改提示、工具，还是更新模型？
    raise NotImplementedError("LAB 20")


def example(chapter, change=False):
    """Two deterministic experiments per chapter. Temporary storage only."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "lab.sqlite"
        with closing(connect(path)) as db:
            return scenario(chapter, change, db, path)


def scenario(n, b, db, path):
    if n == 1:
        evidence = [("test", 1, True), ("diff", 2, True), ("test", 2, b)]
        return verdict({"test", "diff"}, 2, evidence, 1)
    if n == 2:
        return route(8 if b else 7, 2, True, [("fast", "low", 2, 0), ("deep", "high", 6, 1)])
    if n == 3:
        checkpoint(db, "T", 0, {"step": "tested"})
        with closing(connect(path)) as other:
            rev, state = resume(other, "T")
            if b:
                checkpoint(db, "T", rev, {"step": "paused"})
            try:
                checkpoint(other, "T", rev, {"step": "reported"})
            except ValueError:
                return "conflict", resume(other, "T")
            return state, resume(other, "T")
    if n == 4:
        return [receive(db, "schedule", "daily", 10, t, 5) for t in (11, 16 if b else 15)]
    if n == 5:
        try:
            deliver(db, "render/7", "v1", True)
        except TimeoutError:
            return deliver(db, "render/8" if b else "render/7", "v1"), db.execute(
                "SELECT count(*) FROM receipts").fetchone()[0]
    if n == 6:
        return locate((400, 200), (50, 30), 2, 7, 8 if b else 7, (240, 120, 260, 140))
    if n == 7:
        c = Control()
        planned = c.epoch
        if b:
            c.transfer(True)
            c.transfer(False)
        return c.commit(planned, "preview"), c.epoch, c.applied
    if n == 8:
        return interrupt(12000, 24000, 1200, "submitted" if b else "pending")
    if n == 9:
        return motion(3, [(0, 0, 0), (4, 0 if b else 4, 0 if b else 2)])
    if n == 10:
        graph = {"read": ["merge"] if b else [], "check": [], "merge": ["read", "check"]}
        try:
            return asyncio.run(workflow(graph, {k: unit for k in graph}))
        except ValueError as e:
            return str(e)
    if n == 11:
        task = dict(context="C", task="T", status="working", seen=set())
        return [accept(task, dict(context="C", task=t, id=i, status=s))
                for t, i, s in [("T", 1, "completed"), ("T", 1, "completed"),
                                ("Q" if b else "T", 2, "working")]]
    if n == 12:
        worker = Lease()
        a = worker.claim("A", 0, 5)
        c = worker.claim("B", 5 if b else 4, 5)
        return a, c, worker.finish("A", a, 6, "old"), worker.finish("B", c, 7, "new"), worker.value
    if n == 13:
        with db:
            db.execute("INSERT INTO quota VALUES ('lab',3)")
        return [admit(db, ("guest" if b else "lab", {"read"}), "lab", "read", 2) for _ in range(2)]
    if n == 14:
        api = Service()
        api.start("T", "r1", "render")
        api.start("T", "r2" if b else "r1", "render")
        return api.after("T", 1)
    if n == 15:
        prior = ["policy", "tools", "doc", "q1"]
        return prefix(prior, ["policy", "tools+image" if b else "tools", "doc", "q2"])
    if n == 16:
        m = Memory()
        m.put("A", "format", "SVG", 2, 10, "user")
        ok = m.put("A", "format", "PNG", 1, 20, "old run")
        return ok, m.read("A", "format", 10 if b else 9), m.read("B", "format", 9)
    if n == 17:
        return metrics([(True, 200, 2), (True, 300, 2), (b, 1100 if b else 900, 5)])
    if n == 18:
        return {cut: crash_trial(path.parent / (cut + ".db"), not b, cut)
                for cut in ("before", "after", "ack")}
    if n == 19:
        rule = propose([("stale", False)] * 2 + [("ok", True)])
        return audit_rule(rule, [("stale", True), ("ok", False), ("ambiguous", b)])
    if n == 20:
        return advantages([1, 1, 1] if b else [0, 1, 2])
    raise ValueError(n)


# Capstone: goal, budget, crash window, resumption, late writer, evidence.
def advance(path, lose_reply=False):
    with closing(connect(path)) as db:
        version, state = resume(db, "course")
        if not version:
            state = {"revision": 1, "operation": "course/1", "status": "active",
                     "budget": 8, "plan": ["check", "draft"], "evidence": []}
            version = checkpoint(db, "course", 0, state)
        if state["status"] != "active":
            return state
        model = route(state["budget"], 2, True, [("deep", "high", 6, 1)])
        if model == "defer":
            raise ValueError("budget")
        # This local artifact is the only side effect. Never pay twice for retries.
        payload = json.dumps({"revision": state["revision"], "title": "Lab report", "model": model})
        reply = deliver(db, state["operation"], payload, lose_reply)
        saved = db.execute("SELECT payload FROM receipts WHERE id=?", (state["operation"],)).fetchone()[0]
        state["evidence"] = [("check", state["revision"], saved == payload),
                             ("draft", state["revision"], bool(json.loads(saved)["title"]))]
        state["budget"] -= 8
        state["status"], missing = verdict(state["plan"], state["revision"], state["evidence"], state["budget"])
        state.update(receipt=reply, missing=missing)
        checkpoint(db, "course", version, state)
        return state


def project(name):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "run.db"
        if name == "mini":
            try:
                advance(path, True)
            except TimeoutError:
                pass
            return advance(path)
        if name == "studio":
            queue = Lease()
            a = queue.claim("gpu-a", 0, 5)
            b = queue.claim("gpu-b", 6, 8)
            late = queue.finish("gpu-a", a, 7, {"frames": 9})
            queue.finish("gpu-b", b, 8, {"frames": 12, "size": [640, 480]})
            result = queue.value
            evidence = [("length", b, result["frames"] == 12), ("shape", b, result["size"] == [640, 480])]
            return {"late_accepted": late, "manifest": result, "gate": verdict({"length", "shape"}, b, evidence, 0)}
        if name == "dance":
            control = Control()
            observations = [(0, 0, 0), (1, 1, 2), (6, 1, 2)]
            for i, (_, step) in enumerate(motion(4, observations)):
                epoch = control.epoch
                if i == 1:
                    control.transfer(True)
                control.commit(epoch, step)
            return {"accepted_steps": control.applied, "position": sum(control.applied),
                    "owner": "human" if control.human else "agent"}
        if name == "tutor":
            memory = Memory()
            memory.put("student", "topic", "leases", 1, 12, "quiz")
            memory.put("student", "topic", "goals", 2, 9, "student")
            return {t: memory.read("student", "topic", t) or "ask" for t in [7, 9, 13]}
        if name == "bot":
            with closing(connect(path)) as db:
                db.execute("INSERT INTO quota VALUES ('course',1)")
                db.commit()
                events = [receive(db, "calendar", "digest", t, t, 2) for t in [1, 1, 2]]
                out = []
                for slot, status in zip([1, 1, 2], events):
                    if status == "queued":
                        gate = admit(db, ("course", {"draft"}), "course", "draft", 1)
                        out.append(deliver(db, f"draft/{slot}", "review") if gate == "admitted" else gate)
                return events, out
    raise ValueError(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", help="1–20, mini, studio, dance, tutor, bot, or resume")
    parser.add_argument("--change", action="store_true", help="run variant B")
    parser.add_argument("--db", type=Path, help="dedicated local lab database for resume")
    parser.add_argument("--drop-ack", action="store_true")
    args = parser.parse_args()
    if args.lab == "resume":
        if not args.db:
            parser.error("resume requires --db")
        try:
            output = advance(args.db, args.drop_ack)
        except TimeoutError:
            output = {"status": "unknown", "next": "resume with the same --db without --drop-ack"}
    elif args.lab.isdigit():
        output = example(int(args.lab), args.change)
    else:
        output = project(args.lab)
    print(json.dumps(output, ensure_ascii=False, indent=2))
