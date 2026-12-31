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
    if not required:
        raise ValueError("empty acceptance contract")
    latest = {k: passed for k, rev, passed in evidence if rev == revision}
    missing = sorted(k for k in required if latest.get(k) is not True)
    if not missing:
        return "verified", []
    return ("blocked" if budget <= 0 else "active"), missing


# 02 A cost reservation is separate from the provider's effort hint.
def route(budget, reserve, hard, choices):
    # (model, effort, estimated upper cost, capability)
    allowed = [x for x in choices if x[2] + reserve <= budget and x[3] >= int(hard)]
    if not allowed:
        return "defer"
    model, effort, _, _ = min(allowed, key=lambda x: x[2])
    return f"{model}/{effort}"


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
    raw = json.dumps(body, sort_keys=True)
    with db:
        if expected == 0:
            tx = db.execute("INSERT OR IGNORE INTO goals VALUES (?,1,?)", (key, raw))
        else:
            tx = db.execute("UPDATE goals SET version=version+1,body=? WHERE id=? AND version=?",
                            (raw, key, expected))
        if not tx.rowcount:
            raise ValueError("stale checkpoint")
    return expected + 1


def resume(db, key):
    row = db.execute("SELECT version,body FROM goals WHERE id=?", (key,)).fetchone()
    return (row[0], json.loads(row[1])) if row else (0, {})


# 04 A slot is the scheduled occurrence, never the delivery timestamp.
def receive(db, source, event, slot, now, ttl):
    if now < slot:
        return "early"
    if now - slot > ttl:
        return "expired"
    with db:
        cur = db.execute("INSERT OR IGNORE INTO inbox VALUES (?,?,?)", (source, event, slot))
    return "queued" if cur.rowcount else "duplicate"


# 05 Simulated receiver owns a durable idempotency key and the effect itself.
def deliver(db, key, payload, drop_ack=False):
    with db:
        op = db.execute("INSERT OR IGNORE INTO receipts VALUES (?,?)", (key, payload))
        prior, = db.execute("SELECT payload FROM receipts WHERE id=?", (key,)).fetchone()
        if prior != payload:
            raise ValueError("key collision")
    if drop_ack:
        raise TimeoutError("receipt committed; reply missing")
    return "created" if op.rowcount else "replayed"


# 06 A frame has an origin and scale. Coordinates are local to its crop.
def locate(pixel, crop, scale, frame, current, box):
    if frame != current or scale <= 0:
        return None
    x, y = (offset + pt / scale for pt, offset in zip(pixel, crop))
    left, top, right, bottom = box
    return (x, y) if left <= x < right and top <= y < bottom else None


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
        if self.human or epoch != self.epoch:
            return "discard"
        self.applied.append(action)
        return "applied"


# 08 Playhead counts samples actually heard, not packets received.
def interrupt(samples, sample_rate, sent_ms, tool_state):
    if sample_rate <= 0 or samples < 0 or samples * 1000 > sample_rate * sent_ms:
        raise ValueError("invalid playhead")
    heard = samples * 1000 // sample_rate
    return {"audio_end_ms": heard, "discard_ms": sent_ms - heard,
            "tool": "reconcile" if tool_state == "submitted" else "cancel_pending"}


# 09 Feedback from a small one-dimensional simulator.
def motion(target, frames, max_age=2, limit=2):
    position = 0
    path = []
    for now, observed_at, observed_position in frames:
        fresh = 0 <= now - observed_at <= max_age
        step = max(-limit, min(limit, target - observed_position)) if fresh else 0
        position += step
        path.append((position, step))
    return path


# 10 Compile a bounded plan and execute only allowlisted pure functions.
async def workflow(graph, tools, width=2):
    if not graph or len(graph) > 16 or width < 1:
        raise ValueError("size")
    if not set(graph) <= tools.keys() or any(set(ds) - graph.keys() for ds in graph.values()):
        raise ValueError("unknown dependency or tool")
    todo, layers = set(graph), []
    while todo:
        layer = sorted(k for k in todo if not todo.intersection(graph[k]))
        if not layer:
            raise ValueError("cycle")
        layers.append(layer)
        todo.difference_update(layer)
    fence, done = asyncio.Semaphore(width), {}

    async def run(k):
        async with fence:
            return await tools[k](*(done[d] for d in graph[k]))

    for layer in layers:
        async with asyncio.TaskGroup() as group:
            tasks = {k: group.create_task(run(k)) for k in layer}
        done.update({k: t.result() for k, t in tasks.items()})
    return layers, done


async def unit(*parents):
    await asyncio.sleep(0)
    return 1 + sum(parents)


# 11 A small state machine, not a wire-compatible A2A server.
def accept(task, message):
    if (message["context"], message["task"]) != (task["context"], task["task"]):
        return "wrong-stream"
    if message["id"] in task["seen"]:
        return "duplicate"
    if task["status"] in ("completed", "failed", "canceled"):
        return "terminal"
    if message["status"] not in ("working", "completed", "failed", "canceled"):
        return "invalid"
    task["seen"].add(message["id"])
    task["status"] = message["status"]
    return task["status"]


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
        if value is None or self.value is not None or now >= self.until:
            return False
        if (self.owner, self.seq) != (worker, seq):
            return False
        self.value = value
        return True


# 13 principal is injected by a trusted boundary, not read from a prompt.
def admit(db, principal, tenant, tool, cost):
    if not principal or principal[0] != tenant or tool not in principal[1]:
        return "denied"
    if type(cost) is not int or cost < 1:
        raise ValueError("cost")
    with db:
        debit = db.execute("UPDATE quota SET remaining=remaining-? WHERE tenant=? AND remaining>=?",
                           (cost, tenant, cost))
    return "admitted" if debit.rowcount else "quota"


# 14 Virtual service. A new request ID is not a new operation.
class Service:
    def __init__(self):
        self.events, self.ops = [], {}

    def start(self, thread, key, prompt):
        prior = self.ops.get((thread, key))
        if prior:
            if prior[1] != prompt:
                raise ValueError("operation conflict")
            return prior[0]
        turn = len(self.ops) + 1
        self.ops[thread, key] = turn, prompt
        self.events.append((len(self.events) + 1, thread, turn, "started"))
        return turn

    def after(self, thread, cursor):
        return [e for e in self.events if e[1] == thread and e[0] > cursor]


# 15 Input lists contain synthetic blocks, not tokenizer IDs.
def prefix(previous, current):
    matched = 0
    for a, b in zip(previous, current):
        if a != b:
            break
        matched += 1
    return matched, len(current) - matched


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
        row = self.rows.get((scope, key))
        return row[1] if row and now < row[2] else None


# 17 Nearest-rank p95. Include timeouts at their observed cutoff.
def metrics(rows):
    latencies = sorted(ms for ok, ms, price in rows)
    successes = sum(bool(ok) for ok, ms, price in rows)
    n = len(rows)
    if not n:
        raise ValueError("empty run")
    return {"pass": f"{successes}/{n}", "p95_ms": latencies[math.ceil(.95*n)-1],
            "per_success": sum(r[2] for r in rows) / successes if successes else None}


# 18 Reopen the database at a controlled crash boundary.
def crash_trial(path, stable, cut):
    with closing(connect(path)) as db:
        if cut != "before":
            try:
                deliver(db, "job/1", "draft", drop_ack=(cut == "after"))
            except TimeoutError:
                pass
    with closing(connect(path)) as db:
        status = deliver(db, "job/1" if stable else "job/2", "draft")
        return status, db.execute("SELECT count(*) FROM receipts").fetchone()[0]


# 19 Distill a typed rule from repeated corrections. Never execute trace text.
def propose(trace):
    errors = [tag for tag, ok in trace if not ok]
    return {tag for tag in errors if tag in {"stale", "ambiguous"} and errors.count(tag) >= 2}


def audit_rule(rule, holdout):
    errors = [(tag, stop) for tag, stop in holdout if (tag in rule) != stop]
    return "reject" if errors else "candidate", errors


# 20 Group-relative credit, without gradient updates.
def advantages(rewards):
    if len(rewards) < 2:
        raise ValueError("need a group")
    mean, std = statistics.mean(rewards), statistics.stdev(rewards)
    return [round((x - mean) / (std + 1e-4), 3) for x in rewards]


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
