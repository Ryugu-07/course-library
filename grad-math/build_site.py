#!/usr/bin/env python3
"""
研究生数学讲义库 · 站点生成器（与 ai/comfy/math-course 同引擎）

用法: ~/ai-course/.venv/bin/python build_site.py
COURSE 中已注册全部规划页；缺失文件构建时跳过并提示——它同时是进度清单。
"""

import html
import hashlib
import re
import shutil
import time
from pathlib import Path

import markdown
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).parent
LECTURES = ROOT / "lectures"
SITE = ROOT / "site"
SHARED = ROOT.parent / "course-shared"

LEARNING_LAB_RE = re.compile(r'data-learning-lab="([a-z0-9-]+)"')
LEARNING_HEAD = """<link rel="stylesheet" href="assets/learning/learning.css">
<script>
document.documentElement.classList.add('cl-js');
window.setTimeout(function () {
  document.documentElement.classList.add('cl-fallback-ready');
}, 4000);
try {
  document.documentElement.setAttribute(
    'data-reading-mode',
    localStorage.getItem('course-reading-mode') === 'reference' ? 'reference' : 'learn'
  );
} catch (error) {
  document.documentElement.setAttribute('data-reading-mode', 'learn');
}
</script>"""

SITE_TITLE = "研究生数学讲义库"
SITE_SUBTITLE = "定理 · 证明 · 对标教材"

COURSE = [
    ("总览", [
        ("00-intro.md", "00 · 使用指南：标注体系与教材对照"),
    ]),
    ("概率与分析线", [
        ("mt-01-measure-expectation.md", "测度概率 I · 测度论语言与期望"),
        ("mt-02-lln.md", "测度概率 II · 独立性与大数定律"),
        ("mt-03-conditional-martingale.md", "测度概率 III · 条件期望与鞅"),
        ("mt-04-martingale-convergence.md", "测度概率 IV · 鞅收敛与应用"),
        ("hdp-01-subgaussian.md", "高维概率 I · 亚高斯与集中不等式"),
        ("hdp-02-random-vectors.md", "高维概率 II · 随机向量与降维"),
        ("hdp-03-random-matrices.md", "高维概率 III · 随机矩阵与谱界"),
        ("hdp-04-chaining.md", "高维概率 IV · 链式法与经验过程"),
        ("sc-01-brownian-rigorous.md", "随机分析 I · 布朗运动的严格构造"),
        ("sc-02-ito-integral.md", "随机分析 II · Itô 积分的构造"),
        ("sc-03-ito-formula-sde.md", "随机分析 III · Itô 公式与 SDE 理论"),
        ("sc-04-girsanov.md", "随机分析 IV · Girsanov 与 Feynman–Kac"),
        ("pde2-01-distributions.md", "现代 PDE I · 分布与弱导数"),
        ("pde2-02-sobolev.md", "现代 PDE II · Sobolev 空间"),
        ("pde2-03-elliptic.md", "现代 PDE III · 椭圆方程弱解理论"),
    ]),
    ("统计与学习线", [
        ("as-01-convergence-tools.md", "渐近统计 I · 收敛工具箱"),
        ("as-02-mle-asymptotics.md", "渐近统计 II · MLE 渐近理论"),
        ("as-03-testing-asymptotics.md", "渐近统计 III · 三大检验与局部理论"),
        ("slt-01-pac.md", "统计学习 I · PAC 框架与有限类"),
        ("slt-02-vc.md", "统计学习 II · VC 理论"),
        ("slt-03-rademacher.md", "统计学习 III · Rademacher 复杂度"),
        ("slt-04-stability-online.md", "统计学习 IV · 稳定性与在线学习"),
        ("mdp-01-bellman.md", "MDP I · Bellman 算子与压缩"),
        ("mdp-02-iteration.md", "MDP II · 价值迭代与策略迭代"),
        ("mdp-03-stochastic-approx.md", "MDP III · 随机逼近与 Q 学习"),
    ]),
    ("优化与计算线", [
        ("cvx-01-conjugate.md", "凸优化 I · 共轭函数与 Fenchel 对偶"),
        ("cvx-02-first-order.md", "凸优化 II · 一阶方法收敛性证明"),
        ("cvx-03-splitting.md", "凸优化 III · 增广拉格朗日与 ADMM"),
        ("cvx-04-interior-point.md", "凸优化 IV · 内点法与 SDP"),
        ("nla-01-svd-stability.md", "数值线代 I · SVD、QR 与后向稳定性"),
        ("nla-02-eigen.md", "数值线代 II · 特征值算法"),
        ("nla-03-krylov.md", "数值线代 III · Krylov 子空间方法"),
        ("ma-01-norms-perturbation.md", "矩阵分析 I · 范数、谱半径与扰动"),
        ("ma-02-psd-functions.md", "矩阵分析 II · 半正定、Schur 补与矩阵函数"),
        ("ma-03-perron.md", "矩阵分析 III · Perron–Frobenius"),
    ]),
    ("信息与传输线", [
        ("it2-01-aep.md", "信息论进阶 I · AEP 与典型集"),
        ("it2-02-channel.md", "信息论进阶 II · 信道编码定理"),
        ("it2-03-rate-distortion.md", "信息论进阶 III · 率失真与大偏差"),
        ("ot-01-monge-kantorovich.md", "最优传输 I · Monge–Kantorovich 与对偶"),
        ("ot-02-wasserstein.md", "最优传输 II · Wasserstein 几何与 Brenier"),
        ("ot-03-computational.md", "最优传输 III · Sinkhorn 与生成模型"),
    ]),
    ("几何与代数线", [
        ("mfld-01-manifolds.md", "流形几何 I · 光滑流形与切空间"),
        ("mfld-02-forms-stokes.md", "流形几何 II · 微分形式与 Stokes"),
        ("mfld-03-riemannian.md", "流形几何 III · 黎曼度量与测地线"),
        ("mfld-04-curvature.md", "流形几何 IV · 曲率"),
        ("at-01-fundamental-group.md", "代数拓扑 I · 同伦与基本群"),
        ("at-02-covering.md", "代数拓扑 II · 覆盖空间与 van Kampen"),
        ("at-03-homology.md", "代数拓扑 III · 同调"),
        ("alg2-01-groups-advanced.md", "代数进阶 I · Sylow 与可解群"),
        ("alg2-02-galois.md", "代数进阶 II · Galois 对应"),
        ("alg2-03-insolvability.md", "代数进阶 III · 五次不可解"),
    ]),
    ("基础衔接 · 代数到几何", [
        ("bridge-01-modules.md", "基础 I · 模、商与正合性"),
        ("bridge-02-localization.md", "基础 II · 局部化与素谱入口"),
        ("bridge-03-complexes.md", "基础 III · 链复形与同调计算"),
        ("bridge-04-sheaves.md", "基础 IV · 层、限制与粘合"),
        ("bridge-05-tensor-tor.md", "基础 V · 张量积、平坦性与 Tor"),
        ("bridge-06-cech.md", "基础 VI · Čech 与射影直线"),
        ("bridge-07-ext.md", "基础 VII · Hom、Ext 与扩张"),
        ("bridge-08-connections.md", "基础 VIII · 联络、水平截面与 D-模"),
        ("bridge-11-tangent-spaces.md", "基础 XI · 局部环与切空间"),
        ("bridge-12-homotopy-cones.md", "基础 XII · 链同伦与映射锥"),
        ("bridge-13-affine-gluing.md", "基础 XIII · 仿射图粘合与态射"),
        ("bridge-14-fibers-base-change.md", "基础 XIV · 纤维与基变换"),
        ("bridge-15-nonflat-derived-fibers.md", "基础 XV · 非平坦族与导出纤维"),
        ("bridge-16-intersections-tor.md", "基础 XVI · 相交、接触阶与 Tor"),
        ("bridge-20-derived-products.md", "基础 XX · 导出纤维积与乘法"),
        ("bridge-21-derived-category-roofs.md", "基础 XXI · 导出范畴与roofs"),
        ("bridge-22-d-modules.md", "基础 XXII · 一般D模与奇点"),
        ("bridge-23-moduli-stacks.md", "基础 XXIII · 模叠与自同构"),
    ]),
    ("基础衔接 · 随机分析与路径", [
        ("bridge-09-wick-limits.md", "基础 IX · Wick 平均与 L² 极限"),
        ("bridge-10-markov-paths.md", "基础 X · Markov 桥与路径枚举"),
        ("bridge-17-continuous-control.md", "基础 XVII · 连续路径熵与控制"),
        ("bridge-18-heat-distributions.md", "基础 XVIII · 热核与随机分布"),
        ("bridge-19-products-reconstruction.md", "基础 XIX · 分布乘积与重建"),
    ]),
    ("真实数据与综合项目", [
        ("project-01-co2-trends.md", "真实数据 · CO₂趋势与相关误差"),
    ]),
    ("学习路线与连续作业", [
        ("route-01-derived-readiness.md", "路线验收 · 整数分解到导出观点"),
        ("route-02-stochastic-readiness.md", "路线验收 · 路径熵与随机场极限"),
    ]),
    ("研究前沿 · 专题课程", [
        ("frontier-01-schrodinger-bridge.md", "前沿 I · Schrödinger 桥与路径空间"),
        ("frontier-02-singular-spde.md", "前沿 II · 奇异 SPDE 与重整化"),
        ("frontier-03-geometric-langlands.md", "前沿 III · 几何 Langlands"),
        ("frontier-04-resolution.md", "前沿 IV · 从尖点到奇点消解"),
    ]),
    ("研究课程 · 现代数论入口", [
        ("nt-01-elliptic-counting.md", "数论 I · 有限域上的椭圆曲线"),
        ("nt-02-elliptic-group.md", "数论 II · 椭圆曲线群与有理点"),
        ("nt-03-modular-forms.md", "数论 III · 模形式与 q 展开"),
        ("nt-04-frobenius-galois.md", "数论 IV · Frobenius 与 Galois 表示"),
        ("nt-05-bsd.md", "数论 V · BSD 与消失阶"),
    ]),
    ("现代算术几何与 L 函数", [
        ("agl-01-places.md", "算术几何 01 · 数域与局部视角"),
        ("agl-02-sheaves.md", "算术几何 02 · 概形、层与粘合障碍"),
        ("agl-03-dual.md", "算术几何 03 · 阿贝尔簇与对偶性"),
        ("agl-04-selmer.md", "算术几何 04 · Galois 上同调与 Selmer 群"),
        ("agl-05-height.md", "算术几何 05 · 高度、周期与调节子"),
        ("agl-06-artin.md", "算术几何 06 · Artin L 函数与扭曲"),
        ("agl-07-leading.md", "算术几何 07 · 强 BSD 与算术体积"),
        ("agl-08-synthetic.md", "算术几何 08 · 合成算术上同调导读"),
        ("agl-09-verify.md", "算术几何 09 · 怎样核读 AI 数学证明"),
    ]),
    ("研究课程 · 微观到宏观", [
        ("kinetic-01-liouville-marginals.md", "动理学 I · Liouville 与边缘分布"),
        ("kinetic-02-boltzmann-collisions.md", "动理学 II · 碰撞与 Boltzmann 方程"),
        ("kinetic-03-hydrodynamic-limits.md", "动理学 III · 流体极限与闭合"),
        ("kinetic-04-wave-kinetics.md", "动理学 IV · 波湍流与共振"),
    ]),
]

MD_EXTENSIONS = [
    "tables", "footnotes", "attr_list", "md_in_html", "admonition", "toc",
    "pymdownx.arithmatex", "pymdownx.superfences", "pymdownx.highlight",
    "pymdownx.betterem", "pymdownx.tilde",
]
MD_CONFIG = {
    "pymdownx.arithmatex": {"generic": True},
    "pymdownx.highlight": {"css_class": "highlight", "guess_lang": False},
    "toc": {"permalink": "", "toc_depth": "2-3"},
}

PAGE_TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {site_title}</title>
<link rel="stylesheet" href="assets/katex/katex.min.css">
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/pygments.css">{learning_head}
<script>
(function() {{
  var t = localStorage.getItem('theme');
  if (!t) t = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', t);
}})();
</script>
</head>
<body>
<button id="sidebar-toggle" aria-label="目录">☰</button>
<nav id="sidebar">
  <div class="site-head">
    <a class="site-title" href="index.html">{site_title}</a>
    <div class="site-subtitle">{site_subtitle}</div>
  </div>
  {nav}
  <div class="sidebar-foot">
    <button id="theme-toggle">☀ / ☾</button>
    <div class="build-time">构建于 {build_time}</div>
  </div>
</nav>
<main id="content">
<article>
{toc_block}
{body}
</article>
<footer class="pager">
  {prev_link}
  {next_link}
</footer>
</main>
<script defer src="assets/katex/katex.min.js"></script>
<script defer src="assets/katex/auto-render.min.js"></script>
<script defer src="assets/site.js"></script>{learning_scripts}
</body>
</html>
"""


def learning_assets(src: str):
    names = list(dict.fromkeys(LEARNING_LAB_RE.findall(src)))
    if not names:
        return "", ""
    missing = [name for name in names if not (SHARED / "labs" / f"{name}.js").exists()]
    if missing:
        raise FileNotFoundError(f"Missing learning lab scripts: {', '.join(missing)}")
    scripts = ['<script defer src="assets/learning/learning.js"></script>']
    if any(name.startswith("research-") for name in names):
        if not (SHARED / "research-renderer.js").is_file():
            raise FileNotFoundError("Missing research lab renderer")
        version = hashlib.sha256((SHARED / "research-renderer.js").read_bytes()).hexdigest()[:12]
        scripts.append(f'<script defer src="assets/learning/research-renderer.js?v={version}"></script>')
    if "research-co2-observations" in names:
        data_path = SHARED / "projects" / "co2-observations" / "data.js"
        digest = hashlib.sha256(data_path.read_bytes()).hexdigest()[:12]
        scripts.append(f'<script defer src="assets/learning/projects/co2-observations/data.js?v={digest}"></script>')
    for name in names:
        version = ""
        if name.startswith("research-"):
            digest = hashlib.sha256((SHARED / "labs" / f"{name}.js").read_bytes()).hexdigest()[:12]
            version = f"?v={digest}"
        scripts.append(f'<script defer src="assets/learning/labs/{name}.js{version}"></script>')
    return "\n" + LEARNING_HEAD, "\n" + "\n".join(scripts)


def previous_build_time(out: Path, fallback: str) -> str:
    if not out.exists():
        return fallback
    match = re.search(
        r'<div class="build-time">构建于 ([^<]+)</div>',
        out.read_text(encoding="utf-8"),
    )
    return match.group(1) if match else fallback


def html_name(md_name: str) -> str:
    if md_name == "00-intro.md":
        return "index.html"
    return md_name.replace(".md", ".html")


def build_nav(current_html: str, existing: set) -> str:
    parts = []
    for part_title, lectures in COURSE:
        items = []
        for md_name, nav_title in lectures:
            if md_name not in existing:
                items.append(f'<li class="pending"><span style="opacity:.45">{html.escape(nav_title)} ⏳</span></li>')
                continue
            href = html_name(md_name)
            cls = ' class="active"' if href == current_html else ""
            items.append(f'<li{cls}><a href="{href}">{html.escape(nav_title)}</a></li>')
        parts.append(
            f'<div class="nav-part"><div class="nav-part-title">{html.escape(part_title)}</div>'
            f'<ul>{"".join(items)}</ul></div>'
        )
    return "\n".join(parts)


def flat_lectures():
    out = []
    for _, lectures in COURSE:
        out.extend(lectures)
    return out


def render_page(md_name, nav_title, prev_item, next_item, build_time, existing):
    src = (LECTURES / md_name).read_text(encoding="utf-8")
    learning_head, learning_scripts = learning_assets(src)
    md = markdown.Markdown(extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)
    body = md.convert(src)
    toc = getattr(md, "toc", "")
    toc_block = ""
    if toc and toc.count("<li>") + toc.count("<li ") >= 3:
        toc_block = f'<details class="page-toc"><summary>本页目录</summary>{toc}</details>'

    def pager(item, label, cls):
        if item is None:
            return f'<span class="pager-slot {cls}"></span>'
        return (
            f'<a class="pager-slot {cls}" href="{html_name(item[0])}">'
            f'<span class="pager-label">{label}</span>{html.escape(item[1])}</a>'
        )

    title = nav_title.split("·", 1)[-1].strip() if "·" in nav_title else nav_title
    return PAGE_TMPL.format(
        title=html.escape(title), site_title=SITE_TITLE, site_subtitle=SITE_SUBTITLE,
        nav=build_nav(html_name(md_name), existing), toc_block=toc_block, body=body,
        prev_link=pager(prev_item, "上一页", "prev"),
        next_link=pager(next_item, "下一页", "next"),
        build_time=build_time,
        learning_head=learning_head, learning_scripts=learning_scripts,
    )


def write_pygments_css():
    light = HtmlFormatter(style="default").get_style_defs(".highlight")
    dark_raw = HtmlFormatter(style="native").get_style_defs(".highlight")
    dark_lines = [('html[data-theme="dark"] ' + l) if l.startswith(".highlight") else l
                  for l in dark_raw.splitlines()]
    (SITE / "assets" / "pygments.css").write_text(
        light + "\n\n/* dark */\n" + "\n".join(dark_lines), encoding="utf-8")


def main():
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "assets").mkdir(exist_ok=True)
    for asset in ["style.css", "site.js"]:
        src = ROOT / "tools" / asset
        if src.exists():
            shutil.copy(src, SITE / "assets" / asset)
    learning_dst = SITE / "assets" / "learning"
    if learning_dst.exists():
        shutil.rmtree(learning_dst)
    if SHARED.exists():
        shutil.copytree(SHARED, learning_dst)
    # 图片：把 images/ 源目录整体拷进 site/assets/img/（GPT/matplotlib 生成的插图放这里）
    img_src = ROOT / "images"
    if img_src.exists():
        img_dst = SITE / "assets" / "img"
        if img_dst.exists():
            shutil.rmtree(img_dst)
        shutil.copytree(img_src, img_dst)
    write_pygments_css()

    build_time = time.strftime("%Y-%m-%d %H:%M")
    all_items = flat_lectures()
    existing = {m for m, _ in all_items if (LECTURES / m).exists()}
    missing = [m for m, _ in all_items if m not in existing]
    items = [it for it in all_items if it[0] in existing]
    for i, (md_name, nav_title) in enumerate(items):
        out = SITE / html_name(md_name)
        previous = out.read_text(encoding="utf-8") if out.exists() else None
        page_time = previous_build_time(out, build_time)
        page = render_page(md_name, nav_title,
                           items[i - 1] if i > 0 else None,
                           items[i + 1] if i < len(items) - 1 else None,
                           page_time, existing)
        if page != previous:
            page = render_page(md_name, nav_title,
                               items[i - 1] if i > 0 else None,
                               items[i + 1] if i < len(items) - 1 else None,
                               build_time, existing)
            out.write_text(page, encoding="utf-8")
        print(f"✓ {out.name}")
    print(f"\n完成: {len(items)} 页已建 / {len(missing)} 页待写 → {SITE}/")
    if missing:
        print("待写:", " ".join(m.replace('.md','') for m in missing[:12]), "…" if len(missing) > 12 else "")


if __name__ == "__main__":
    main()
