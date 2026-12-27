# 算术几何 06 · Artin L 函数与扭曲

> 为什么只看素数除以 4 的余数，就能改写一个欧拉因子？

**现代算术几何与 L 函数 · 6/9**　[路线图](index.html#arithmetic-geometry)　先修[Frobenius 与 Galois 表示](nt-04-frobenius-galois.html) · 【引用】[Milne，Class Field Theory，导论 Artin L-functions](https://www.jmilne.org/math/CourseNotes/CFT.pdf)

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 一个只有两个取值的表示

从 $\mathbb Q(i)/\mathbb Q$ 开始。Galois 群只有恒等与复共轭两个元素。非平凡的一维复表示 $\chi$ 把它们分别送到 $1,-1$。

取奇素数 $p$。算术 Frobenius 在剩余域上做 $p$ 次幂，因此只需看 $i^p$。若 $p\equiv1\pmod4$，结果是 $i$；若 $p\equiv3\pmod4$，结果是 $-i$。这两个情形分别对应分裂和惰性。素数 2 分歧，单独处理。

## 2 · 从特征值到因子

在未分歧处令 $T=p^{-s}$。Artin 局部因子取 $\det(1-\rho(\mathrm{Frob}_p)T)^{-1}$。对上面的一维表示，它就是 $1/(1-\chi(p)T)$。一般的分歧情形需限制到惯性群不变子空间。

【证明】把非平凡表示与平凡表示直和，两块的行列式相乘。在 $p=5$ 得到 $(1-T)^{-2}$；在 $p=3$ 得到 $1/((1-T)(1+T))=(1-T^2)^{-1}$。前者有两个范数为 $p$ 的素理想，后者只有一个范数为 $p^2$ 的素理想，正好复现高斯整数的局部计数。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="artin">切换奇素数，逐项比较平凡表示和符号表示的乘积。</div>

## 3 · 把符号放到椭圆曲线上

要区分 $L(s,\chi)$ 和 $L(E,\chi,s)$。后一种把椭圆曲线的两个局部特征值都乘上 $\chi(p)$。在好约化且未分歧处，迹被乘一次，行列式被乘两次。因为符号的平方为 1，分母变成

$$ 1-\chi(p)a_pT+pT^2. $$

这一步的行列式计算只说明局部因子怎么变。中心消失阶和首项系数还取决于整个函数。对二次扩张，点群复化后可以拆成共轭作用的正负两个特征空间；第九讲要读的等变秩声明把这种分解推广到一般表示。

<details markdown="1"><summary>自测 · 在 p=3，若原分母是 1−2T+3T²，扭曲后是哪一个？</summary>

得到 $1+2T+3T^2$。这是代数代入练习。把所有非恒定系数同时变号会错，因为二次项得到了两次符号。

</details>

</section>

## 速查与回看

先确认表示、Frobenius 约定和分歧集合，再取行列式。直和对应局部因子相乘；张量上一维表示会缩放每个特征值。
