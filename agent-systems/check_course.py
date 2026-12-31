"""Check the actual student download and the reader after a build, without network access."""
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from build_site import ROOT, SITE, TARGETS, lessons, kit, src


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                assert value not in self.ids, value
                self.ids.add(value)
            if key in ("href", "src"):
                self.links.append(value)


def check_pages():
    pages = {p: Page(p) for p in SITE.glob("*.html")}
    assert len(pages) == 24
    assert sum("data-sim=" in p.read_text() for p in pages) == 8
    for file, page in pages.items():
        for link in page.links:
            parsed = urlsplit(link)
            if parsed.scheme:
                assert parsed.scheme == "https", link
                continue
            target = (file.parent / parsed.path).resolve() if parsed.path else file
            assert target.is_file(), (file.name, link)
            if parsed.fragment and target in pages:
                assert parsed.fragment in pages[target].ids, link
    for i, lesson in enumerate(lessons, 1):
        file = SITE / (lesson["slug"] + ".html")
        body = file.read_text()
        assert body.count('class="quiz"') == 1 and '卡住时看一条提示' in body
        assert body.index('id="observe"') < body.index('id="concept"') < body.index('id="source"')
        assert re.fullmatch('[a-f0-9]{40}', lesson["sha"])
        assert src(lesson, lesson["lines"]) in pages[file].links
        assert {'build','observe','source','lab','check'} <= pages[file].ids
        assert f"# LAB {i:02d}" in body and body.count('class="output"') == 2
    assert 'id="replay"' in (SITE / "start.html").read_text()
    projects = (SITE / "projects.html").read_text()
    assert "OUTPUT-" not in projects and projects.count('class="output"') == 5
    assert 'agent-systems/site/index.html' in (ROOT.parent / 'index.html').read_text()
    print("PASS: 24 pages, source anchors, 8 controls, 40 observations, 5 projects")


def implementation(text, name):
    node = ast.parse(text)
    for part in name.split('.'):
        node = next(x for x in node.body if getattr(x, "name", "") == part)
    return node.lineno - 1, node.end_lineno


def check_kit():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with zipfile.ZipFile(SITE / kit) as archive:
            assert set(archive.namelist()) == {"student201.py", "mini201.py", "practice.py", "bridge101.py", "mini_codex.py", "policy_lab.py",
                                              "workshop.py", "test_mini201.py", "LAB.md"}
            for member in archive.namelist():
                payload = archive.read(member)
                assert (SITE / "files" / member).read_bytes() == payload
                if member == "mini_codex.py":
                    assert (ROOT.parent / "agent-lab/course/projects" / member).read_bytes() == payload
                elif member != "student201.py":
                    assert (ROOT / member).read_bytes() == payload
                (folder / member).write_bytes(payload)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", STUDENT="0", PYTHONUTF8="1")

        def run(*args):
            return subprocess.run([sys.executable, "-B", *args], capture_output=True, text=True,
                                  encoding="utf-8", cwd=tmp, env=env, timeout=30)

        suite = run("-m", "unittest", "-q", "test_mini201")
        assert suite.returncode == 0, suite.stderr
        print(suite.stderr.strip())
        bridge = run("bridge101.py")
        assert bridge.returncode == 0, bridge.stderr
        replay = [json.loads(line) for line in bridge.stdout.splitlines()]
        assert [r["101"] for r in replay] == ["completed"] * 3, "review 101 comparison"
        assert [r["201"][0] for r in replay] == ["active", "active", "verified"]
        print("PASS: 101 replay, failed check, stale pass and valid pass")
        for steps in (300, 3000):
            res = run("policy_lab.py", "--steps", str(steps))
            assert res.returncode == 0, res.stderr
            lab = json.loads(res.stdout)
            assert [item["correct"] for item in lab.values()] == [3, 3, 3, 6]
            assert lab["presence/contract"]["needless_recheck"] == 3
            assert lab["revision/shortcut"]["false_accept"] == 3
        assert 'OUTPUT-policy' not in (SITE / "20-training.html").read_text()
        print("PASS: 2x2 policy experiment at 300 and 3000 updates")
        for name in ("mini", "studio", "dance", "tutor", "bot"):
            result = run("mini201.py", name)
            assert result.returncode == 0 and json.loads(result.stdout), (name, result.stderr)
        target = folder / "student201.py"
        blank, solved = target.read_text(), (folder / "mini201.py").read_text()
        assert blank.count("# LAB ") == len(TARGETS) == 20
        solutions = {}
        for number, name in enumerate(TARGETS, 1):
            target.write_text(blank)
            args = ("practice.py", str(number))
            fail = run(*args)
            assert fail.returncode == 1 and f"NotImplementedError: LAB {number:02}" in fail.stderr, fail.stderr
            # Start from the original blank file each time to catch hidden prerequisites.
            a, b = implementation(blank, name)
            c, d = implementation(solved, name)
            lines = blank.splitlines()
            solutions[number] = (a, b, solved.splitlines()[c:d])
            lines[a:b] = solved.splitlines()[c:d]
            target.write_text("\n".join(lines) + "\n")
            ok = run(*args)
            assert ok.returncode == 0, (number, ok.stderr)
        prerequisites = {"mini": [1, 2, 3, 5], "studio": [1, 12], "dance": [7, 9],
                         "tutor": [16], "bot": [4, 5, 13]}
        for name, required in prerequisites.items():
            lines = blank.splitlines()
            for a, b, replacement in sorted((solutions[n] for n in required), reverse=True):
                lines[a:b] = replacement
            target.write_text("\n".join(lines)+"\n")
            own = run("student201.py", name)
            correct = run("mini201.py", name)
            assert own.returncode == 0 and own.stdout == correct.stdout, (name, own.stderr)
            if name == "mini":
                own = run("workshop.py", "--student")
                assert own.returncode == 0 and json.loads(own.stdout)["status"] == "verified", own.stderr
        print("PASS: all five student projects with only the listed prerequisites")
    print("PASS: original archive, five CLIs, 20 independent exercises fail blank and pass filled")


if __name__ == "__main__":
    check_pages()
    check_kit()
