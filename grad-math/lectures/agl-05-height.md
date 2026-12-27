# 算术几何 05 · 高度、周期与调节子

> 同一张格子换两根生成向量，面积会变吗？如果只抽走一半格点呢？

**现代算术几何与 L 函数 · 5/9**　[路线图](index.html#arithmetic-geometry)　先修[阿贝尔簇与对偶](agl-03-dual.html) · 【引用】[Milne，Abelian Varieties，高度与 Néron–Tate 配对](https://www.jmilne.org/math/CourseNotes/AV.pdf)

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 给有理点量大小

普通对数高度用既约分数的分子和分母衡量复杂度：$h(a/b)=\log\max(|a|,|b|)$。例如 $1/101$ 在实轴上接近零，高度却比 $1/2$ 大。对椭圆曲线上的非扭点，采用下列规范化：

$$ \widehat h(P)=\frac12\lim_{m\to\infty}4^{-m}h(x(2^mP)). $$

【骨架】倍点的横坐标高度满足 $h(x(2P))=4h(x(P))+O(1)$。归一化后相邻两项之差由常数乘 $4^{-m}$ 控制，几何级数收敛，极限存在。标准高度在扭点取零；其二次性与自由部分上的正定性引用高度定理。

把这个二次型极化，约定 $\langle P,Q\rangle=(\widehat h(P+Q)-\widehat h(P)-\widehat h(Q))/2$。沿对角线便得到 $\widehat h(P)$。比较不同来源时需检查是否使用同一个因子 2。

## 2 · 行列式到底依赖什么

取模去扭点后的整数基，令 $G$ 为配对矩阵，调节子是 $\det G$。在这个内积下，它等于基本平行多面体体积的平方。用教学矩阵 $G=\begin{pmatrix}2&1\\1&3\end{pmatrix}$，得到 5。

**【证明】** 新向量在原基下的坐标按列组成 $M$。双线性给出 $G'=M^\mathsf{T}GM$，故 $\det G'=(\det M)^2\det G$。整数换基的行列式是 $\pm1$。若将第二根向量换成两倍，行列式变成 20，因为你量到的是指数 2 的子格。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="height">选择剪切换基或换成指数 2 的子格，观察基本区域与 Gram 行列式。</div>

## 3 · 周期从哪里来

在 $\mathbb Q$ 上取全局最小方程的 Néron 微分 $\omega$，实周期用 $\Omega_E=\int_{E(\mathbb R)}|\omega|$。它测量实点空间，调节子测量有理点的自由格。实点若有两个连通分支，平移把两个分支互换并保持不变微分，只积分单位分支会少一半。

<details markdown="1"><summary>自测 · 秩为零，调节子是否等于零？</summary>

此时矩阵是空矩阵，行列式约定为 1。若误写为 0，首项公式会把每条秩零曲线的非零中心值都变成零。

</details>

</section>

## 速查与回看

真换基不改变调节子；指数 $m$ 子格给出的行列式多出 $m^2$。核对高度的因子、实积分的分支和所取基是否生成整个自由格。
