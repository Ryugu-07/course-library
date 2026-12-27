# 算术几何 09 · 怎样核读 AI 数学证明

> 看到一个项目宣布完成形式化，怎样判断它证明的是不是你关心的那个命题？

**现代算术几何与 L 函数 · 9/9**　[路线图](index.html#arithmetic-geometry)　[第 387 组范围](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/docs/387.md) · [形式化目录](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/formalization.yaml) · 固定版本 0364b3e，2026-12-27

<div data-learning-page></div>
<section class="learning-layer" markdown="1">

## 1 · 先写下能区分两句话的例子

任务是核查“Artin 扭曲的首项公式也已由这个声明验证”。先写 $6h^2$ 和 $9h^2$。任何只看消失阶的结论都放过了这对例子。它们未必来自真实曲线，但足以提醒我们去声明中寻找关于系数的第二条等式。

在 [StrongBSD](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/ComparatorChallenges/StrongBSD.lean#L153-L174) 中，先找 <code>analyticOrderAt</code>，再找到 <code>iteratedDeriv r L 1 / r.factorial</code>。前者读指数，后者读首项。接着向上看变量的类型、最小方程的条件、高度配对和整数基。读到一个含条件的全称命题，还要问满足条件的数据是否存在。

## 2 · 同一个目录，三个不同目标

[NumberFieldBSD](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/ComparatorChallenges/NumberFieldBSD.lean#L626-L631) 的目标先给出算术数据存在性，再给正实数 $c$，要求所有许可的算术数据都算出同一数值。最后把归一化导数等同于它。只读最后一行，无法知道 $c$ 是任意常数还是算术表达式。

[EquivariantBSDRank](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/ComparatorChallenges/EquivariantBSDRank.lean#L180-L189) 的终点是消失阶等于交织映射空间的维数。对不可约复表示，这个维数读出它出现的重数。用二次扩张举例，若共轭的正负特征空间维数为 3 和 2，则符号表示挑出后者，预测消失阶为 2。没有一行给出上述归一化导数的值。

<div class="learning-lab" data-learning-lab="arithmetic-reading" data-topic="verify">对照三份目标，预测能否从指定等式区分 6h² 与 9h²，再展开依据。</div>

[扭曲论文说明](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Artin-twists-and-the-equivariant-Birch-and-Swinnerton-Dyer-conjecture-December-25-2026/README.md)另讨论了首项的模，以及特征标取有理值时的系数。手稿讨论的范围可以宽于这个单独的 Lean 目标。

## 3 · 分清题面、解答和重放

在挑战文件里看到 <code>sorry</code>，先辨明文件角色。[StrongBSD 的比较配置](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/lean/ComparatorChallenges/StrongBSD.json)分别指定挑战模块、解答模块、目标定理及允许公理。题面留空不能说明解答也留空；反过来，配置存在也不能证明解答已通过重放。

写审阅结论时分别记录：固定提交与文件、读过的定义和量词、实际运行过的检查、仍未核对的环节。[MIT 公布的较早检查](https://math.mit.edu/~drew/openai-bsd/index.html)涉及上一组的弱 BSD 等目标。比对其中的版本和定理名，不要把它移到这一组强 BSD 上。

<details markdown="1"><summary>自测 · 只读完三个挑战声明，能签署哪一句结论？</summary>

可以说“这份数域目标写出了消失阶与首项等式，这份扭曲目标只写出消失阶”。不能说“本次已独立重放解答、核对了所有数学定义并验收原论文”。这也是本讲实际完成的核读边界。

</details>

</section>

## 速查与回看

核查顺序：底域与对象 → 存在性与量词 → 消失阶或首项 → 目标与解答模块 → 实际重放记录。继续读 [AI 课程中的声明审计](../../ai-course/site/20-lean-proves.html#bsd-387)。
