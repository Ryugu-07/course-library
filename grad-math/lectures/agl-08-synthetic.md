# 算术几何 08 · 合成算术上同调导读

> 如果所有比值都知道，为什么还不一定知道一个首项系数？

**现代算术几何与 L 函数 · 8/9**　[路线图](index.html#arithmetic-geometry)　研究导读 · [八篇原稿索引](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/history.md#december-25-2026) · [第 387 组概览](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/overview.tex) · 核读日期 2026-12-27

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 把零点约掉，留下什么

[椭圆曲线稿的说明](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/README.md)举了一个导子为 389 的秩二例子。记原曲线为 $E$，按 $-2,-1$ 作二次扭曲得到 $F_0,F_1$。按作者给出的消失阶，三个函数在 $1+h$ 的首项分别为 $a h^2,b,c h$，其中 $abc\ne0$。

**【证明】** 把分子和分母同时除以 $h^2$，立即得到

$$ \lim_{h\to0}\frac{L(E,1+h)L(F_0,1+h)}{L(F_1,1+h)^2}=\frac{ab}{c^2}. $$

这里严格证明的只是首项运算。若把三个系数都乘同一个非零常数，商完全不动。原稿还要独立确定扭曲的系数和商的中心值，才有可能反求 $a$。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="synthetic">同时放大三个教学系数，或只改变原曲线一项。哪种变化无法从商中察觉？</div>

## 2 · 带着四个问题读四篇稿

以下是作者论证的阅读路线。每一节给出需要在原稿中查证的接口，不把简化例子当作这些结论的证明。

**[I · 构造与 Riemann–Roch](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/README.md)。** 回忆射影直线的 $h^0-h^1$。新稿在两条算术轴上给截面复形定义 Euler 特征，公式中出现与 Artin 零点有关的平方和。把一个宽度取为零时，作者称只剩一次上同调贡献。阅读时先查测试除子如何在不知道零点位置时指定，再查重数在哪里进入。

**[II · Galois 比较](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/README.md)。** 第四讲要知道一个类限制到各地方后落在哪里。仅知道每个群有多大无济于事。例如从二阶群到自身，零映射的核有两个元素，恒等映射的核只有一个。作者要恢复的是包含限制映射的图表，并说明比较发生在哪个导出范畴中。

**[III · 周期、高度与调节子](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-III-Periods-heights-and-regulators-December-25-2026/README.md)。** 将开头的商对应到两个曲面 $E\times F_0$ 与 $F_1^2$。两边的总秩都是 2。作者用环路和通向有理点的路径同时记录周期与高度，并与整 Selmer 行列式比较。关注换基时两边如何同步缩放。

**[IV · 阿贝尔簇的 L 函数](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-IV-L-functions-of-abelian-varieties-December-25-2026/README.md)。** 相对比较还会给不同的几何单同源类轨道各留一个常数。知道全部椭圆曲线的答案也不能直接校准一个绝对单的阿贝尔曲面。作者转向同时控制各地方坐标的比较，再用乘积公式确定尺度，得到消失阶与首项绝对值。

## 3 · 为什么还需要数域主稿

绝对值相同的实首项可能相差一个负号。若 $h>0$ 且 $L(1+h)>0$，除以正的 $h^r$，再用首项极限非零，就可确定符号。困难在于如何证明所用的正性。

[数域主稿说明](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/README.md)将这一步联系到 Frobenius 迹和的抵消。它给出的区域是 $\Re s>1$ 与中心附近圆盘的并。这里只读了系列说明、概览和两篇 BSD 主定理的陈述，没有验算四卷技术证明。

<details markdown="1"><summary>自测 · 若只知商等于 3，另知 b=2、c=4，能算出什么？</summary>

代入 $ab/c^2=3$ 得 $a=24$。若只知商的绝对值，便只能断定 $|a|=24$。这组数用于练习，不是导子 389 的实测值。

</details>

</section>

## 速查与回看

先分清相对量、绝对值和有符号的首项。再区分中心附近的延拓与全平面延拓。四卷与主稿的作用不同，形式声明另见[第九讲](agl-09-verify.html)。
