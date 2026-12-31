# 现代 Agent 系统工程 · Agent 201

先试[入门课](site/start.html)，从[课程目录](site/index.html)进入，配合[练习包](site/agent201-lab.zip)和[本地说明](LAB.md)。只读源码可先从第 01、07、18、20 章开始。需要 Python 3.11 及以上。模型、GPU 和在线账号均为非必需项。

## 内容维护

- `start.md` 是入门练习。`seminar.md` 按章节号分组，各章头两行是目标和例题标题，末五行是问题、三个候选、答案序号、解析以及编程提示。中间是带步骤的讲解。

- `lessons/` 各章按独立一行的 `---` 分成开场、观察、原理、源码、实验解析和自测六段。最后一段第一行是问题。
- `sources.json` 前 20 项与章节一一对应。外部源码链接锁定提交与行号。文中 `@22:17:36` 这样的记号引用末尾的补充源码。换版本时重新核读行号，以及公开接口和课堂假设的边界。
- `mini201.py` 同时提供参考函数、成对输入与项目入口。`build_site.py` 解析语法树，按 `TARGETS` 只挖去一个待实现函数或方法，生成练习文件。请勿直接修改 `site/files/student201.py`。学习时把练习包解压到单独位置，避免之后重建覆盖作业。
- `bridge101.py` 使用原版 `agent-lab/course/projects/mini_codex.py` 重放。`workshop.py` 支持学生实现。`policy_lab.py` 用合成记录做单步策略学习。更改基础课的完成判断时同步复核 01、20 章和验收脚本。
- `projects.md` 与 `policy.md` 的结果由本地脚本生成。`field-notes.md` 单列模型和 AIGC 研读记录。外部版本复查见 [资料台账](../tools/ecosystem_snapshots.json)。

## 从仓库根目录复查

先按仓库说明准备 `requirements-build.txt` 里的构建依赖。

```sh
python3 tools/rebuild_all.py agent-lab agent-systems
python3 agent-systems/check_course.py
node --check agent-systems/assets/reader.js
python3 tools/course_audit.py
```

验收直接读取分发压缩包，在临时目录测试 20 个留空练习和逐个填好的副本。最后只补各项目所需的章节，比较学生版与参考版结果。页面展示的是构建时的输出，网页交互使用独立的浏览器端教学模型。
