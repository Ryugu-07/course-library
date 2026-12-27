# 算术几何 07 · 强 BSD 与算术体积

> 已知零点恰好是二阶，再测出二阶导数，能检查算术公式的哪一部分？

**现代算术几何与 L 函数 · 7/9**　[路线图](index.html#arithmetic-geometry)　先修[BSD 与消失阶](nt-05-bsd.html) · 【引用】[Clay 原问题](https://www.claymath.org/millennium/birch-and-swinnerton-dyer-conjecture/) · [数域稿定理 1.1](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-Birch-and-Swinnerton-Dyer-conjecture-for-abelian-varieties-over-number-fields-December-25-2026/build/main.tex#L155-L181)

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 先把两边放在同一尺度

沿用有理数域上的椭圆曲线 $E$。记自由秩为 $r$，有限扭点群为 $T$，用 $\mathcal S$ 表示 Ш。假设秩公式成立，Taylor 展开的首项系数是 $c=L^{(r)}(E,1)/r!$。强 BSD 的首项等式写作

$$ c=\Omega_E\,\mathrm{Reg}(E)\,\frac{\#\mathcal S\,\prod_p c_p}{(\#T)^2}. $$

[第五讲](agl-05-height.html)给出了前两个因子的测量约定。[第四讲](agl-04-selmer.html)中的局部平凡障碍在分子出现，这里需要整群有限。$c_p$ 计数 Néron 模型在剩余域上的分支群有理点，好约化处为 1。坏素数的贡献要逐一保留。

## 2 · 一次能查出错误的试算

以下是教学数据，不对应指定曲线。取 $r=2$，$L''(E,1)=24$，$\Omega_E=2$，$\mathrm{Reg}=3$，$\prod c_p=2$，$\#T=2$。先算左边得到 $24/2=12$。右边除了 Ш 之外相乘得到 $2\times3\times2/4=3$。若等式成立，它要求 $\#\mathcal S=4$。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="leading">固定这组数据，选取不同指数的子格，观察用错调节子会如何改变反推的群阶。</div>

取指数 2 的子格，调节子变成 12。代入后会得到另一个整数 1。这个错误躲过了整数性检查。若取指数 3，反推出 $4/9$，就能立即发现输入或约定出了问题。两种结果都说明从近似值猜出整数无法代替证明。

## 3 · 一般数域需要改哪几处

把 $E/\mathbb Q$ 换为 $A/K$，高度配对的两端是 $A(K)$ 与 $A^\vee(K)$ 的自由部分，取配对矩阵行列式的绝对值。分母相应换成两个扭点群的阶之积。周期要综合所有无穷地方，并按底域判别式和有限地方的微分基准归一化。不能把一个实积分直接照搬过去。

**研究状态 · 2026-12-27。** [OpenAI 第 387 组](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/docs/387.md)报告了这两种首项公式及相应形式化。这里讲解问题与声明的范围，未独立重放证明。[第八讲](agl-08-synthetic.html)解释为什么从系数之比走到等式还有额外工作。

<details markdown="1"><summary>自测 · 如果忘了除以阶乘，同时误用指数 2 子格，两处错误会抵消吗？</summary>

不会。左边放大 2 倍，右边的调节子放大 4 倍，反推的群阶变成 $4\times2/4=2$。逐个写出缩放因子比只看末尾数字更可靠。

</details>

</section>

## 速查与回看

先核导数阶与阶乘，再核周期、自由格、局部因子和扭点。代入教学数据只能检验算术一致性，不能证明真实曲线满足 BSD。
