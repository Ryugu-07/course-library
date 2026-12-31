"""Build the offline Agent 201 reader, exercises and captured Python outputs."""
import ast
import html
import inspect
import json
import re
import shutil
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

import mini201

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'
SITE.mkdir(exist_ok=True)
data = json.loads((ROOT / "sources.json").read_text())
lessons = data[:20]
extra = {x["id"]: x for x in data[20:]}
groups = [
    (1, 5, "自主执行", "让一个目标跨过进程退出和回执丢失。"),
    (6, 9, "实时与多模态", "当人改变主意，知道该拦下哪一个动作。"),
    (10, 14, "编排与服务", "让多个执行器合作，保留清楚的归属和边界。"),
    (15, 20, "评测与学习", "用失败轨迹区分接口缺陷和模型能力。"),
]
projects = ["mini", "studio", "dance", "tutor", "bot"]
course = "现代 Agent 系统工程"
esc = html.escape
kit = "agent201-lab.zip"
header = """<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Agent 201</title>
<script>try{{document.documentElement.dataset.theme=localStorage.getItem('theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')}}catch{{}}</script>
<link rel="stylesheet" href="assets/reader.css">
<link rel="stylesheet" href="../../course-shared/eclipse.css" id="eclipse-style">
</head><body id="top">
<header><div class="bar"><a class="brand" href="../../index.html"><svg width="25" height="25" fill="none" viewBox="0 0 28 28" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 4v18l11 3 11-3V4L14 7 3 4Zm11 3v18M7 9l3 1M7 13l3 1m8-4 3-1m-3 5 3-1"/></svg>课程库</a>
<a class="series" href="index.html">Agent 201</a>
<nav aria-label="主导航"><a class="wide" href="start.html">入门</a><a href="index.html#chapters">目录</a><a href="projects.html">项目</a><a class="wide" href="index.html#install">实验包</a></nav>
<button id="theme-toggle" type="button" aria-label="切换主题">昼夜</button></div></header>"""
footer = """<footer><a href="../../agent-lab/site/course/index.html">基础课 · SWE Agent</a><a href="#top">回到页首 ↑</a></footer>
<script src="../../course-shared/eclipse.js"></script><script src="assets/reader.js"></script></body></html>
"""


def page(path, title, body):
    (SITE / path).write_text(header.format(title=esc(title)) + body + footer, encoding="utf-8")


def src(r, lines):
    return f'https://github.com/{r["repo"]}/blob/{r["sha"]}/{r["path"]}#L{lines[0]}-L{lines[1]}'


def md(body):
    body = re.sub(r'@(\d+):(\d+):(\d+)', lambda m: src(extra[int(m[1])], m.groups()[1:]), body)
    return markdown.markdown(body, extensions=["tables", "fenced_code", "md_in_html"])


def code(txt):
    return highlight(txt, PythonLexer(), HtmlFormatter(cssclass="codeblock", nowrap=False))


def snapshot(obj):
    return '<pre class="output">' + esc(json.dumps(obj, ensure_ascii=False, indent=2)) + '</pre>'


def kitlink():
    return f'<a download href="{kit}">下载练习包 ↓</a>'


def navitem(n):
    r = lessons[n-1]
    return f'<a href="{r["slug"]}.html" data-number="{n}"><span>{n:02d}</span><b>{r["title"]}</b><i>{r["unit"]}</i></a>'


def sidebar(current):
    links = '<a class="first" href="start.html">入门 · 亲自验收一次</a>'
    for lo, hi, title, _ in groups:
        links += f'<h3>{title}</h3>'
        for n in range(lo, hi+1):
            r = lessons[n-1]
            attr = 'aria-current="page"' if current == n else ''
            links += f'<a {attr} data-number="{n}" href="{r["slug"]}.html">{n:02d}　{r["unit"]}</a>'
    return f'<aside><details class="directory" open><summary>全部章节 <small data-count></small></summary>{links}<h3>综合实践</h3><a href="projects.html">五项工作流</a></details></aside>'


def pager(n):
    def item(num, mark):
        if num < 1:
            title, slug = '入门课', 'start'
        elif num > 20:
            title, slug = '综合实践', 'projects'
        else:
            title, slug = lessons[num-1]['unit'], lessons[num-1]['slug']
        return f'<a href="{slug}.html">{mark} {title}</a>'
    return f'<div class="pager">{item(n-1, "←")}<button type="button" data-done="{n}" aria-pressed="false">标记学完</button>{item(n+1, "→")}</div>'


def plot(n):
    return f'<div class="simulation" data-sim="{n}"></div>' if n in (2, 6, 7, 8, 12, 15, 17, 20) else ''


def policy_experiment():
    result = subprocess.check_output([sys.executable, "-B", "policy_lab.py", "--steps", "300"],
                                     cwd=SITE / "files", text=True)
    entries = json.loads(result)
    rows = "".join(f'<tr><td>{k.replace("/", " / ")}</td><td>{v["correct"]}/6</td>'
                   f'<td>{v["false_accept"]}</td><td>{v["needless_recheck"]}</td></tr>'
                   for k, v in entries.items())
    table = ('<details><summary>查看 300 轮实测结果</summary><table>'
             '<thead><tr><th>观察 / 奖励</th><th>正确</th><th>误放</th><th>多查</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></details>')
    return md((ROOT / 'policy.md').read_text()).replace('<p>OUTPUT-policy</p>', table)


def start():
    exercise = """
<div class="simulation" id="replay">
<label>这次模拟的重测结果<select><option value="ok">通过</option><option value="fail">失败</option></select></label>
<ol></ol><b class="balance"></b>
<div class="decisions"><button data-choice="finish">交付</button><button data-choice="test">重测当前版</button><button data-choice="stop">报告阻塞</button></div>
<p role="status"></p><button data-reset>重新开始 ↺</button></div>"""
    body = md((ROOT / 'start.md').read_text()).replace('<p>REPLAY</p>', exercise)
    page("start.html", "替助手验收一次", f"""
<main class="reader">{sidebar(0)}<article>
<div class="kicker">入门课　/　约 5 分钟　·　先在网页里试</div>
<h1>你会让这个助手下班吗？</h1>
{body}
<div class="pager"><a href="index.html">← 课程目录</a><a class="primary" href="01-goals.html">开始第 01 章 →</a></div>
</article></main>""")


def read_seminar():
    sections = re.split(r"^# (\d+)\n", (ROOT / 'seminar.md').read_text(), flags=re.M)
    units = {}
    for i in range(1, len(sections), 2):
        lines = sections[i+1].strip().splitlines()
        goal, title = lines[:2]
        question, opts, answer, why, hint = lines[-5:]
        opts = opts.split('|')
        assert len(opts) == 3 and answer in ('1','2','3')
        choices = ''.join(f'<button type="button" aria-pressed="false">{letter}　{esc(opt)}</button>'
                          for letter,opt in zip('ABC',opts))
        quiz = f"""
<div class="quiz" data-answer="{answer}" data-hint="{esc(title)}">
<div class="kicker">轮到你判断</div><p>{esc(question)}</p>
<div class="choices" role="group" aria-label="选择一个答案">{choices}</div>
<p role="status"></p>
<details><summary>查看解析</summary><p><b>选 {"ABC"[int(answer)-1]}。</b>{esc(why)}</p></details></div>"""
        units[int(sections[i])] = (goal, title, md('\n'.join(lines[2:-5])), quiz, hint)
    assert set(units)==set(range(1,21))
    return units


def build_lesson(n, r):
    slug = r['slug']
    goal, heading, demo, quiz, hint = seminar[n]
    intro, observe, theory, guided, lab, qa = (ROOT / "lessons" / (slug+".md")).read_text().strip().split("\n---\n")
    question, answer = qa.split("\n", 1)
    assert len(intro) > 30 and len(theory) >= 175 and len(guided) > 65 and len(lab) > 70
    lo, hi, section, _ = next(g for g in groups if g[0] <= n <= g[1])
    a, b = r['lines']
    title, unit = r["title"], r["unit"]
    ref = '\n'.join(inspect.getsource(getattr(mini201, name)) for name in r["fn"].split(','))
    scen = inspect.getsource(mini201.scenario)
    branch = next(x for x in ast.walk(ast.parse(scen)) if isinstance(x, ast.If) and
                  ast.unparse(x.test) == f"n == {n}")
    input_code = textwrap.dedent('\n'.join(scen.splitlines()[branch.lineno:branch.end_lineno]))
    tests = (ROOT / "test_mini201.py").read_text()
    test = next(x for x in ast.walk(ast.parse(tests)) if isinstance(x, ast.FunctionDef)
                and x.name == f"test_{n:02}")
    checks = textwrap.dedent("\n".join(tests.splitlines()[test.lineno-1:test.end_lineno]))
    source = src(r, r['lines'])
    page(slug + ".html", title, f"""
<main class="reader">{sidebar(n)}
<article>
<div class="kicker">第 {n:02d} 章　/　{section}　·　{unit}</div>
<h1>{title}</h1><div class="lead">{md(intro)}</div>
<p class="goal"><strong>本章学会</strong>　{esc(goal)}</p>
<nav class="jump" aria-label="章内导航"><a href="#observe">例题</a><a href="#concept">原理</a><a href="#lab">实验</a><a href="#source">源码</a><a href="#build">编程</a><a href="#check">自测</a></nav>
<h2 id="observe">{esc(heading)}</h2>
{demo}
{plot(n)}
{quiz}
<div id="concept">{md(theory)}</div>
<h3>回到实际系统</h3>
{md(observe)}
<p class="ref"><a href="{r['link']}">对照资料 ↗</a>　{unit}　·　2026-12-31 核读</p>
<h2 id="lab">对照实验</h2>
<p><strong>{r["trial"]}。</strong> 先猜哪一项会变化，再展开下面的记录。网页里可以直接读结果。</p>
<details><summary>查看两组输入与本地复现命令</summary><p>这是 <code>scenario</code> 函数里本章的分支。A 令 <code>b=False</code>，B 令 <code>b=True</code>。数据库与工作目录按次隔离。</p>{code(input_code)}
<pre class="cmd">python3 mini201.py {n}
python3 mini201.py {n} --change</pre></details>
<details class="comparison"><summary>查看两次运行的实际输出和解析</summary>
<div class="runs"><div><b>A　原条件</b>{snapshot(mini201.example(n))}</div><div><b>B　改变条件</b>{snapshot(mini201.example(n, True))}</div></div>
{md(lab)}<small>以上记录由构建时运行本地 Python 示例生成。网页不会在设备上执行 Python。</small></details>
<p class="note">只学原理可以先<a href="#check">做迁移自测</a>。准备读代码时，从下面的函数入口开始。第一次运行请看<a href="start.html">入门课</a>。</p>
<h2 id="source">沿着源码读</h2>
<div class="source"><a href="{source}">{r["repo"]} <span>↗</span></a><small>{r["sha"][:9]}　·　L{a}–{b}</small><code>{r["path"]}</code></div>
{md(guided)}
<h2 id="build">动手实现</h2>
<p>在<a href="index.html#install">练习包</a>的 <code>student201.py</code> 搜索 <code># LAB {n:02d}</code>。先读测试，补齐 <code>{TARGETS[n-1]}</code>。第一次运行会看到 <code>NotImplementedError</code>，补完后再跑同一条命令，直到测试显示 <code>OK</code>。</p>
<pre class="cmd">python3 practice.py {n}</pre>
<details><summary>先读本章测试 · test_{n:02d}</summary>
<p>练习模式中，<code>m</code> 指向你的 <code>student201.py</code>。每次测试都分配独立的临时目录和数据库。</p>{code(checks)}</details>
<details><summary>卡住时看一条提示</summary><p>{esc(hint)}</p></details>
<details><summary>核对参考实现 · {esc(r['fn'])}</summary>{code(ref)}</details>
{policy_experiment() if n == 20 else ""}
<h2 id="check">迁移自测</h2>
<p>{esc(question)}</p><details><summary>参考解析</summary>{md(answer)}</details>
{pager(n)}
</article></main>""")


def home():
    listing = ''
    for i, (lo, hi, name, why) in enumerate(groups, 1):
        listing += f'<section class="part"><div><span class="kicker">PART　0{i}</span><h2>{name}</h2><p>{why}</p></div><div class="entries">{"".join(navitem(n) for n in range(lo,hi+1))}</div></section>'
    page('index.html', course, f"""
<main class="home"><div class="hero"><div><div class="kicker">AGENT　201　 /　 入门课　·　20 章　·　5 个项目</div>
<h1>{course}</h1>
<p class="lead">助手改好了代码，测试也亮了绿灯。你发现它先跑测试、后改文件。现在能交付吗？先当一次验收员，再把你的判断写进 Mini Codex。</p>
<div class="actions"><a class="primary" href="start.html" id="begin">先试一堂入门课 →</a><a href="01-goals.html">直接读第 01 章</a></div></div>
<div class="hero-demo"><div class="kicker">试一试　/　一次失联的渲染</div>
<div id="dispatch"></div><p id="outcome" aria-live="polite"></p>
<button id="retry" aria-pressed="false">重试时换一个编号</button><a href="05-durable.html">读第 05 章 →</a></div>
</div>
<div class="note"><b>第一次读</b>　入门课只需浏览器。每章先跟做一个例题，自己选一次，再看实验。想实践时再<a href="#install">下载练习包</a>。已有 <a href="../../agent-lab/site/course/28-project-mini-codex.html">SWE Agent 基础</a>的读者可直接进入源码部分。</div>
<section class="paths"><h2>选一件想做成的事</h2>
<p><b>让助手断线后继续工作</b>　<a href="01-goals.html">验收</a> → <a href="02-effort.html">预算</a> → <a href="03-persistent.html">恢复</a> → <a href="05-durable.html">重试</a> → <a href="projects.html">Mini Codex 2.0</a></p>
<p><b>做一个能随时叫停的助手</b>　<a href="06-computer.html">定位</a> → <a href="07-skydive.html">实时接管</a> → <a href="08-realtime.html">语音打断</a> → <a href="09-embodied.html">动作反馈</a></p>
<p><b>从失败记录里学习</b>　<a href="17-cost.html">算成本</a> → <a href="18-faults.html">造故障</a> → <a href="19-skills.html">提炼规则</a> → <a href="20-training.html">训练小策略</a></p></section>
<div class="sectiontitle" id="chapters"><h2>课程目录</h2><span data-count></span></div>
{listing}
<section class="part" id="install"><div><span class="kicker">LAB　/　PYTHON</span><h2>本地工作台</h2><p>Python 3.11 及以上<br>仅使用标准库</p></div>
<div><p>{kitlink()}　解压后在该文件夹打开终端。第一条跑参考实现，第二条检查你自己的练习，最后一条运行完整参考测试。</p>
<pre class="cmd">python3 mini201.py 1
python3 practice.py 1
python3 -m unittest -v test_mini201</pre>
<p>第一次运行练习会遇到未实现的函数。打开 <code>student201.py</code>，按章补齐。想阅读完整答案可下载 <a href="files/mini201.py">mini201.py</a>。Windows 可把 python3 换成 py。进度只记在当前浏览器。</p>
<p>代码使用确定性输入、临时数据库和模拟设备。无需密钥或模型，不会向真实联系人发送消息。产品说明和源码按 2026-12-31 选读，实验只复现所讨论的工程条件。</p>
<div class="actions"><a href="projects.html">综合实践与验收 →</a><a href="field-notes.html">模型与 AIGC 研读札记 →</a></div></div></section></main>""")


def other_pages():
    for path, title, label in [('projects', '把五个系统跑起来', '综合实践'), ('field-notes', '模型还在靠堆参数进步吗？', '模型与 AIGC · 研究札记')]:
        content = (ROOT / (path+'.md')).read_text()
        body = md(content)
        for name in projects:
            marker = f"<p>OUTPUT-{name}</p>"
            if marker in body:
                body = body.replace(marker, '<details><summary>查看参考输出</summary>'+snapshot(mini201.project(name))+'</details>')
        page(path+'.html', title, f'<main class="reader">{sidebar(0)}<article><div class="kicker">{label}　/　2026.12.31</div><h1>{title}</h1>{body}<p class="actions"><a href="index.html#chapters">← 回课程目录</a>{kitlink()}</p></article></main>')


TARGETS = ("verdict route checkpoint receive deliver locate Control.commit interrupt motion workflow "
               "accept Lease.finish admit Service.start prefix Memory.read metrics crash_trial audit_rule advantages").split()

def bundle():
    # Replace just one function or method per lesson; keep surrounding scaffolding.
    source = (ROOT / "mini201.py").read_text()
    tree = ast.parse(source)
    lines = source.splitlines()
    changes = []
    for n, name in enumerate(TARGETS, 1):
        names = name.split(".")
        node = tree
        for key in names:
            node = next(x for x in node.body if getattr(x, "name", None) == key)
        prefix = ' ' * node.body[0].col_offset
        changes.append((node.body[0].lineno-1, node.end_lineno,
                        [prefix+f'# LAB {n:02d} · {lessons[n-1]["title"]}',
                         prefix+f'raise NotImplementedError("LAB {n:02d}")']))
    for begin, end, insert in sorted(changes, reverse=True):
        lines[begin:end] = insert
    student = '\n'.join(lines)
    ast.parse(student)
    assets = SITE / 'files'
    assets.mkdir(exist_ok=True)
    members = ["policy_lab.py", "bridge101.py", "mini201.py", "practice.py", "workshop.py", "test_mini201.py", "LAB.md"]
    for name in members:
        shutil.copyfile(ROOT / name, assets / name)
    # Use the real, unchanged Agent 101 project in the paired replay.
    shutil.copyfile(ROOT.parent / "agent-lab/course/projects/mini_codex.py", assets / "mini_codex.py")
    members.append("mini_codex.py")
    (assets / "student201.py").write_text(student+"\n")
    with zipfile.ZipFile(SITE / kit, "w") as z:
        for name in members+["student201.py"]:
            entry = zipfile.ZipInfo(name, (2026, 12, 31, 0, 0, 0))
            z.writestr(entry, (assets / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    for file in (ROOT / "assets").iterdir():
        if file.is_file() and file.suffix in (".css", ".js"):
            (SITE / "assets").mkdir(exist_ok=True)
            shutil.copyfile(file, SITE / "assets" / file.name)
    bundle()
    seminar = read_seminar()
    home()
    start()
    for n, row in enumerate(lessons, 1):
        build_lesson(n, row)
    other_pages()
    print("Agent 201 · 20 chapters, 40 runs, 5 projects, exercises and research notes")
