# 算术几何 02 · 概形、层与粘合障碍

> 两张图上都有解，重叠区里差的那一项能否消掉？

**现代算术几何与 L 函数 · 2/9**　[路线图](index.html#arithmetic-geometry)　先修[仿射粘合](bridge-13-affine-gluing.html) · 【引用】[Stacks Project §30.8，射影空间的上同调](https://stacks.math.columbia.edu/tag/01XS)

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 一条直线为什么要两张图

在域 $k$ 上，仿射概形 $\operatorname{Spec}R$ 同时带着素理想组成的空间和记录局部函数的结构层。在基本开集 $D(f)$ 上可以除以 $f$，函数环变成 $R_f$。

射影直线 $\mathbf P^1$ 用 $U_0=\operatorname{Spec}k[t]$ 和 $U_1=\operatorname{Spec}k[u]$ 粘成。交集上 $u=t^{-1}$，所以那里允许 Laurent 多项式。比如 $t^{-1}$ 在交集上合法，在第一张图的原点却有极点。

层的粘合公理说，局部截面若在重叠区相同，就唯一拼成整体截面。下面的问题更早一步：能否先把给定的差异用局部修改消掉？

## 2 · 只剩一项的商空间

对线丛 $\mathcal O(d)$，选取局部标架，使第二张图的多项式在第一张图的标架中写成 $t^d g(t^{-1})$。两个局部修正能产生的差为

$$ \delta(f,g)=f(t)-t^d g(t^{-1}). $$

【引用】这两张仿射图和交集都是仿射的，拟凝聚层在此覆盖上的 Čech 复形可以计算层上同调。零次群是 $\ker\delta$，一次群是交集上的 Laurent 多项式模去 $\operatorname{im}\delta$。

**【证明】** 取 $d=-2$。第一张图能消去指数至少为 0 的项，第二张能消去指数至多为 $-2$ 的项。例如 $t^3+7t^{-1}+t^{-4}$ 在商中仅剩 $7t^{-1}$。在特征 7 中连这一项也消失。基向量 $t^{-1}$ 本身总在，故一次群维数为 1。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="sheaves">调节线丛次数 d，查看两张图各能处理哪些幂。d 为 −2 时，唯一缺口是 −1。</div>

## 3 · 从缺口读出 Euler 特征

若 $d\ge0$，能同时出现在两边的指数是 $0,\ldots,d$。若 $d<0$，两边没有公共指数。另一方面，两边都够不到的是 $d<j<0$。所以

$$ h^0=\max(d+1,0),\qquad h^1=\max(-d-1,0). $$

相减总得 $\chi=d+1$。这是射影直线上的计算。[第八讲](agl-08-synthetic.html)再见到 Euler 特征时，可以沿用交替计数的直觉，但复形和大小的定义都要重新核对。

<details markdown="1"><summary>自测 · d = −1 时两个群分别多大？</summary>

两边没有公共指数，也没有缺口，所以两个群都为零。Euler 特征为零这一条信息本身不足以推出两个群都为零。

</details>

</section>

## 速查与回看

对 $\mathbf P^1_k$ 上的 $\mathcal O(d)$，$H^0$ 看匹配，$H^1$ 看无法消去的差。用两图计算依赖覆盖的无高次上同调性质。
