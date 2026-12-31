"""Mini Codex 2.0 · edit a disposable Python fixture without evaluating its text.

Usage: python workshop.py --pause, then python workshop.py --resume PATH.
Default execution uses a temporary directory. No API keys required.
"""
import argparse
import ast
import json
import tempfile
from pathlib import Path
from contextlib import closing

import mini201

TEMPLATE = "def normalized(value):\n    return value + 1\n"
FIXED = TEMPLATE.replace("+ 1", "+ 2")
CASES = [(0, 2), (3, 5), (-5, -3)]


def observe(text):
    """Interpret our tiny fixture's increment, never execute a submitted program."""
    if text not in (TEMPLATE, FIXED):
        return False
    delta = ast.parse(text).body[0].body[0].value.right.value
    return all(x + delta == target for x, target in CASES)


def planner(text, missing):
    """Deterministic demo provider. The executor, not the provider, admits tools."""
    if not observe(text):
        return "patch"
    return "test" if "test" in missing else "scope"


def run(folder, pause=False, provider=planner, runtime=mini201):
    target = folder / "exercise.py"
    with closing(runtime.connect(folder / "session.db")) as db:
        version, state = runtime.resume(db, "exercise")
        if not version:
            with target.open("x", encoding="utf8") as f:
                f.write(TEMPLATE)
            state = {"revision": 1, "snapshot": TEMPLATE, "budget": 6, "evidence": [],
                     "history": [], "required": ["test", "scope"], "status": "active"}
            version = runtime.checkpoint(db, "exercise", 0, state)
        while True:
            text = target.read_text(encoding="utf8")
            if text != state["snapshot"]:
                return {"status": "conflict", "action": "review local changes"}
            status, missing = runtime.verdict(state["required"], state["revision"], state["evidence"], state["budget"])
            if status == "verified":
                reply = runtime.deliver(db, "report/" + str(state["revision"]), json.dumps(state["evidence"]))
                if state["status"] != "verified":
                    state["status"] = status
                    runtime.checkpoint(db, "exercise", version, state)
                return {**state, "receipt": reply}
            if status == "blocked":
                return {**state, "status": status, "missing": missing}
            action = provider(text, missing)
            if action == "patch":
                if text != TEMPLATE or runtime.route(state["budget"], 2, True, [("demo", "high", 2, 1)]) == "defer":
                    return {"status": "blocked", "reason": "patch refused"}
                target.write_text(FIXED, encoding="utf8")
                state.update(revision=state["revision"]+1, snapshot=FIXED)
                state["budget"] -= 2
            elif action in ("test", "scope"):
                ok = observe(text) if action == "test" else text == FIXED
                state["evidence"].append([action, state["revision"], ok])
                state["budget"] -= 1
            else:
                return {"status": "blocked", "reason": "unregistered action"}
            state["history"].append(action)
            version = runtime.checkpoint(db, "exercise", version, state)
            if pause:
                return {**state, "next": "resume"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pause", action="store_true")
    mode.add_argument("--resume", type=Path)
    parser.add_argument("--student", action="store_true", help="use labs 01, 02, 03 and 05 from student201")
    args = parser.parse_args()
    if args.student:
        import student201 as runtime
    else:
        runtime = mini201
    if args.resume:
        if not (args.resume / "session.db").is_file():
            parser.error("use a lab folder created by --pause")
        result = run(args.resume, runtime=runtime)
    elif args.pause:
        folder = Path(tempfile.mkdtemp(prefix="agent201-"))
        result = run(folder, True, runtime=runtime)
        option = "--student " if args.student else ""
        print(f'python3 workshop.py {option}--resume "{folder}"')
    else:
        with tempfile.TemporaryDirectory() as folder:
            result = run(Path(folder), runtime=runtime)
    print(json.dumps(result, indent=2))
