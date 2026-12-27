# 算术几何 04 · Galois 上同调与 Selmer 群

> 一个类在每个地方都像是由点产生的，能断定它来自同一个整体点吗？

**现代算术几何与 L 函数 · 4/9**　[路线图](index.html#arithmetic-geometry)　先修[数域与地方](agl-01-places.html) · 【引用】[Milne，Elliptic Curves，书页 112–114](https://www.jmilne.org/math/Books/EC2.pdf)

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 一次选择留下的差

在数域 $K$ 上给定椭圆曲线 $E$，取整数 $n\ge2$。在代数闭包上，乘 $n$ 映射满射。给定 $P\in E(K)$，取 $nQ=P$。即使 $P$ 的坐标属于 $K$，选出的 $Q$ 也未必如此。

对绝对 Galois 群 $G_K$ 的元素 $\sigma$，记 $z_\sigma=\sigma Q-Q$。因为 $n z_\sigma=\sigma P-P=0$，差值落在 $E[n]$。分两步作用得到

$$ z_{\sigma\tau}=z_\sigma+\sigma z_\tau. $$

这就是 1-余循环条件。将 $Q$ 换成 $Q+T$，其中 $T\in E[n]$，差值多出 $\sigma T-T$。模掉这种余边界，连续余循环给出 $H^1(K,E[n])$ 的元素。

**【证明】** 如果这个类为零，就有 $z_\sigma=\sigma T-T$。于是 $Q-T$ 被所有 $\sigma$ 固定，是 $K$ 上的点，且 $n(Q-T)=P$。反过来，若一开始就能取有理的 $Q$，差值全为零。这说明 Kummer 映射的定义域自然是 $E(K)/nE(K)$。

## 2 · 每个地方都过关之后

把同一构造放到每个 $K_v$。全局类若限制到每个地方都在当地 Kummer 映射的像中，就属于 $\mathrm{Sel}_n(E/K)$。各地方的见证点可以不同。

【引用】记 $\mathcal S$ 为 $H^1(K,E)$ 到所有 $H^1(K_v,E)$ 的限制映射的核。由 Kummer 正合列得到

$$ 0\to E(K)/nE(K)\to\mathrm{Sel}_n(E/K)\to\mathcal S[n]\to0. $$

中间项除掉来自全局点的部分，剩下的正是局部平凡、被 $n$ 杀掉的障碍类。这里不用预先假设整个 Ш 有限。

## 3 · 上界差在哪里

若 $n=2$，上式各项都是 $\mathbb F_2$ 向量空间。设 $s$ 是 2-Selmer 维数，$t$ 是有理 2-扭维数，$u$ 是 $\mathcal S[2]$ 的维数。有限生成群分解给出 $s=r+t+u$。若 $s=4,t=1$，只能立刻读出 $r\le3$。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="selmer">固定 s=4、t=1，比较 u=0 和 u=2。两个维数账目分别给出 r=3 和 r=1。</div>

<details markdown="1"><summary>自测 · 若另有三个独立的无限阶点，能推出什么？</summary>

独立性给 $r\ge3$，与上界合并得到 $r=3,u=0$。这只消去了被 2 杀掉的部分。仅凭这一层无法排除奇数阶障碍。独立性要另证，不能靠列出三个不同的点。

</details>

</section>

## 速查与回看

本课 $\mathcal S$ 表示 Tate–Shafarevich 群 Ш。Selmer 群同时容纳有理点模倍点的像和局部平凡障碍。知道一层的维数通常只给秩的上界。
