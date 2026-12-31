"""Compare 101's actual run_agent to a revision-aware judge on identical events."""
import io
import json
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import mini_codex as base
from mini201 import verdict


def compare(order):
    """The file edit is real. A fixture replaces shell execution and the provider."""
    change = base.ToolCall("edit", "apply_patch",
                           {"path": "value.py", "old_text": "1", "new_text": "2"})
    check = base.ToolCall("check", "run_shell", {"command": "fixture test"})
    scripts = {"failed": [change, check], "stale": [check, change], "passed": [change, check]}
    actions = iter(scripts[order])

    def scripted_reply(self, history, tools):
        item = next(actions, None)
        return "done", [item] if item else [], {"role": "assistant", "content": "done"}

    def fixture_test(self, command):
        assert command == "fixture test"
        text = (self.workspace / "value.py").read_text()
        # A different fixture expects 3, so the patch to 2 should fail.
        ok = text == ("value = 3\n" if order == "failed" else
                      "value = 1\n" if order == "stale" else "value = 2\n")
        return base.ToolResult(ok, "run_shell", exit_code=0 if ok else 1)

    with tempfile.TemporaryDirectory() as home:
        log = Path(home) / "trace.jsonl"
        target = Path(home) / "value.py"
        target.write_text("value = 1\n")
        args = SimpleNamespace(workspace=home, yes=False, provider="demo",
                               task="update the fixture", transcript=log, max_turns=4)
        with patch.object(base.DemoProvider, "complete", scripted_reply), \
                patch.object(base.WorkspaceTools, "run_shell", fixture_test), \
                redirect_stdout(io.StringIO()):
            base.run_agent(args)
        events = [json.loads(s) for s in log.read_text(encoding="utf-8").splitlines()]
        rev, evidence = 1, []
        for event in events:
            if event["event"] != "tool.completed":
                continue
            result = event["result"]
            if result["tool"] == "apply_patch" and result["ok"]:
                rev += 1
                evidence.append(("diff", rev, result["output"]["path"] == "value.py"))
            if result["tool"] == "run_shell":
                evidence.append(("test", rev, result["ok"] and result["exit_code"] == 0))
        return {"case": order, "revision": rev, "evidence": evidence,
                "101": events[-1].get("status", events[-1]["event"]),
                "201": verdict({"diff", "test"}, rev, evidence, 1)}


if __name__ == "__main__":
    for case in ("failed", "stale", "passed"):
        print(json.dumps(compare(case)))
