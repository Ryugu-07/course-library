# 数论 V · BSD 猜想为什么要数导数？

> 一条曲线在有理数上可能有无穷多点。另一边，有个解析函数在 1 处恰好等于零。只知道这两句话，能区分曲线上有一个还是两个独立的无穷方向吗？先修[椭圆曲线群](nt-02-elliptic-group.html)和 [Frobenius](nt-04-frobenius-galois.html)。

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 把无穷分出层次

一个人把账本里的每笔改变都记成整数步。如果只能沿一条线前进、后退，可达位置有无限多。如果能沿两个互相独立的方向走，位置仍是可数无穷。区别要看需要几根独立的轴。

对定义在有理数域上的椭圆曲线 $E$，Mordell 定理告诉我们有理点构成有限生成阿贝尔群。由结构定理，

$$ E(\mathbb Q)\simeq \mathbb Z^r\oplus T,\qquad T\text{ 有限}. $$

有限阶点组成 $T$。把它们的影响除掉，剩下的自由方向数 $r$ 是代数秩。取抽象群 $\mathbb Z\oplus\mathbb Z/2\mathbb Z$，虽然生成整个群至少要两个生成元，自由秩却只有 1。第二个方向走两步就回到原点。等价地，把群与 $\mathbb Q$ 在 $\mathbb Z$ 上作张量积，扭部分消失，剩余向量空间的维数正是 $r$。

## 2 · 每个素数交来一小段数据

回到[第一讲](nt-01-elliptic-counting.html)的曲线 $y^2=x^3+x+1$。模 5 连同无穷远点共有 9 个点，所以 $a_5=5+1-9=-3$。在好约化素数处，局部因子按下式写：

$$ L_p(E,s)=\frac{1}{1-a_p p^{-s}+p^{1-2s}}. $$

取 $T_p=p^{-s}$ 作形式变量，分母就是 $1-a_p T_p+p T_p^2$。把 $p=5$ 代回去，得到 $1+3T_5+5T_5^2$。这沿用了上一讲的迹与行列式，点表变成了一个函数。

在 $\Re s>3/2$，Hasse 界 $|a_p|\le 2\sqrt p$ 使欧拉乘积绝对收敛。坏素数还要依约化类型使用相应因子。中心 $s=1$ 落在这个保证范围之外。对 $\mathbb Q$ 上的椭圆曲线，模性定理把它与权 2 新形式相连，给出所需的解析延拓。把若干局部因子在 1 处相乘，读不出整个延拓函数的消失阶。

## 3 · 为什么知道函数值仍然不够

把 $s=1+h$ 代入 Taylor 展开，记第一个非零项的次数为 $r_{\rm an}$：

$$ L(E,1+h)=c h^{r_{\rm an}}+O(h^{r_{\rm an}+1}),\qquad c\ne 0. $$

若 $L(E,1)\ne0$，消失阶为 0。若它为零，接着问一次导数是否为零。试比较 $h$、$h^2$、$h^3$，三者在中心的函数值相同。前两者可以靠左右变号区分，但一次和三次都变号。怎么再分？

<div class="learning-lab" data-learning-lab="local-shapes" data-shape="order">当 h 减半，模型 h、h²、h³ 分别缩小到原值的 1/2、1/4、1/8。观察变号只能识别奇偶性。</div>

由展开式，$L(E,1+h/2)/L(E,1+h)$ 在 $h\to0$ 时趋于 $2^{-r_{\rm an}}$。图中使用的是单项式，真实函数还存在余项和数值误差。特别小的非零常数项能让一次有限精度测量看似遇见零点。

## 4 · 两个版本分别声称什么

**秩公式**主张 $r=r_{\rm an}$。它把一个群需要的自由方向数与一个函数首次出现非零导数的阶数联系起来。若已知首个非零导数为二阶，这个等式预言自由秩是 2。它没有告诉你如何列出所有有理点。

**首项公式**还要解释 $c$。在常用的有理数域约定下，以最小 Néron 微分在全部实点上的绝对积分为实周期 $\Omega_E$，预期有

$$
\frac{L^{(r)}(E,1)}{r!}
=\frac{\Omega_E\,\mathrm{Reg}(E)\,\#\mathcal{S}(E)\,\prod_p c_p}{(\#T)^2}.
$$

这里用 $\mathrm{Reg}(E)$ 表示自由部分的高度配对行列式，秩零时按 1 计。$c_p$ 是局部 Tamagawa 数，只有有限多个不等于 1。式中 $\mathcal{S}(E)$ 是本页对 Tate–Shafarevich 群（通常记作 Ш）的简写，它衡量局部可解而整体未必可解的一类障碍，其有限性也属于完整陈述的内容。实周期若只在单位连通分支上取，分支因子要相应调整。

<details markdown="1"><summary>自测 · 若 L(1+h) 的首项为 6h²，首项公式左边填 6 还是 12？</summary>

二阶导数在 1 的值是 12，除以 $2!$ 后才是 6。秩公式只用到指数 2。把同一个例子换成 $9h^2$，秩预言不变，首项公式面对的约束却变化了。

</details>

</section>

## 速查与延伸阅读

| 看到的量 | 能直接读出的内容 |
|---|---|
| $p+1-\#E(\mathbb F_p)$ | 好素数处的迹 |
| $L(E,1)=0$ | 解析秩至少为 1 |
| 第一个非零导数的阶数 | 解析秩，须另说明与代数秩相等的依据 |
| 首项系数 | 还涉及周期、高度、局部因子与有限群 |

[Clay 原问题](https://www.claymath.org/millennium/birch-and-swinnerton-dyer-conjecture/) · [Milne，Elliptic Curves](https://www.jmilne.org/math/Books/EC2.pdf) · [回看素数与零点](../../math-course/site/complex-04-primes.html)。

## 研究进展 · 从秩到首项（2026 年 12 月 27 日）

回到 $6h^2$ 和 $9h^2$。把 $h$ 减半，两项都会缩成四分之一，做比值时系数正好被消掉。已知消失阶为 $r$，怎样区分它们？换一个观察量：

$$ \lim_{h\to0}\frac{L(E,1+h)}{h^r}=c. $$

取 $r=2$，两份示例给出 6 和 9。强 BSD 要从曲线的算术数据独立给出这个数。

[12 月 19 日的手稿组](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/history.md#december-19-2026)提出了有理数域上椭圆曲线的秩公式，以及数域上阿贝尔簇的 Ш 有限性。两项合起来仍未给出一般的首项系数。[Clay 12 月 23 日公告](https://www.claymath.org/news/millennium-prize-problems-update-2/)讨论的是这一轮，时间早于下列新稿。

**12 月 25 日版，27 日公开合入。** OpenAI 的[椭圆曲线稿，定理 1.1](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/build/main.tex#L195-L209)提出对所有 $E/\mathbb Q$ 证明首项公式。[数域稿，定理 1.1](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/build/main.tex#L155-L181)进一步覆盖任意数域 $K$ 上的阿贝尔簇 $A$。一般公式的分母是 $A$ 和对偶簇 $A^\vee$ 的有理扭点群阶之积。椭圆曲线与自身对偶，才写成了熟悉的平方。

### 合成算术上同调在这里做什么？

假如只知道两个首项系数之比是 $2:3$，那么 $(6,9)$ 和 $(12,18)$ 都符合。要得到精确的值，还要确定共同尺度。沿着这个问题读 [Synthetic Arithmetic Cohomology 四篇手稿](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/history.md#december-25-2026)，能看出各篇的分工。

| 阅读顺序 | 在作者的论证中追问什么 |
|---|---|
| I · 构造与 Riemann–Roch | 怎样让上同调群的长度反映 Artin 零点及其重数？ |
| II · Galois 比较 | 用有限系数时，怎样从新构造中读回整体到局部的 Galois 上同调映射？ |
| III · 周期、高度与调节子 | 怎样把周期和高度配对放进同一套行列式计算，比较两个算术体积？ |
| IV · 阿贝尔簇的 $L$ 函数 | 怎样确定相对比较留下的尺度，得到消失阶和首项的绝对值？ |

**绝对值还差一步。** $6h^2$ 与 $-6h^2$ 的首项绝对值相同。数域主稿利用 Frobenius 迹和的抵消，在实数 $s>1$ 上确定正号。这里给出的延拓区域是 $\Re s>1$ 加上中心附近的一个圆盘。不能由此推出一般情形下整个复平面的亚纯延拓和函数方程。

**核读范围。** 本次对照了两篇主稿的定理、系列说明及 [Lean 形式化范围](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/docs/387.md)，没有逐篇验算证明或独立重放 Lean。OpenAI 将[这些材料](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/README.md)列为研究资料。想核对扭曲情形的结论究竟到哪一步，可读 [AI 课的声明对照](../../ai-course/site/20-lean-proves.html#bsd-387)。

继续学习：[现代算术几何与 L 函数九讲](index.html#arithmetic-geometry) · [直接读强 BSD 的算术体积](agl-07-leading.html)。
