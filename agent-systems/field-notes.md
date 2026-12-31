这一轮有六处值得学。两条是 12 月 27 日课程复查后合入的工程改动，其余是前次没有讲透的架构、解码和素材控制。模型规模仍然重要。只看总参数，会漏掉上下文怎样读取、低精度更新怎样保存、上一轮算出的东西还能用多久。

这六个方向已分别写入 [AI 原理与工程](../../ai-course/site/index.html) 和 [ComfyUI 工作流](../../comfyUI-course/site/index.html)。可直接进入[长文找回](../../ai-course/site/21-hybrid-attention.html)、[草稿验证](../../ai-course/site/22-speculative.html)、[低精度更新](../../ai-course/site/23-optimizer-memory.html)、[缓存搬运](../../ai-course/site/24-kv-offload.html)、[精细编辑](../../comfyUI-course/site/24-ideogram-edit.html)和[视频验收](../../comfyUI-course/site/25-forecast-cache.html)。

以下数字来自所链接的官方说明或标明的课堂算例。源码核读不等于本机性能复测。仓库合并时间也不保证已出现在你的稳定版里。

## 01　架构 · 同样的历史，要逐字读几次？

[GLM-5.3-Flash 模型卡](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/main/README.md)列出 320B 总参数和 18B 激活参数。更有教学意义的一句是它组合了稀疏和线性注意力，并使用 mHC。对照 [Transformers 5.24.1 的实现说明](https://huggingface.co/docs/transformers/v5.24.1/en/model_doc/glm5_next)，该版本的实现还注明不含 MTP 层。仓库名相同，运行的计算路径可能不同。

**接续 [Transformer](../../ai-course/site/06-transformer.html)。** 先分开两个问题。专家路由在决定用哪些参数，稀疏注意力在决定读哪些位置。许多线性注意力方案则把历史递推为一份可更新状态。三者改变的成本项不同。课堂假设一个查询有 65,536 个候选位置，只回读 2,048 个，候选打分对数缩小到 1/32。还要付定位、访存和其他层的代价，整机延迟不会自动变成 1/32。

做一组配对题。两篇文档长度相同，一篇要求逐字找回开头的编号，另一篇要求估计整篇趋势。把关键信息依次放到开头、中间与末尾，控制干扰项数。按位置报告找回率、峰值显存与首词延迟，不能拿平均摘要分证明精确回忆。

## 02　解码 · 主模型不换，输出也可能更快

[Qwen4 的 12 月 7 日版本说明](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/README.md)记录了只更新多词元预测模块、主权重不变的情况。[课程第 10 章](../../ai-course/site/10-model-landscape.html)已提到这件事。下一步适合补验证机制。[Google 的端侧案例](https://research.google/blog/accelerating-gemini-nano-models-on-pixel-with-frozen-multi-token-prediction/)展示如何共享主干隐藏状态和缓存，由较轻的模块提议后续词元。

举一个贪心解码算例。草稿提议 A、B、C、D，主模型在匹配前缀下依次认可 A、B，却在第三步选 X。这轮可交付 A、B、X，D 所依赖的前缀已经变了。随机采样若想保留目标分布，需要相应接受和纠正机制，不能靠“取两个模型中分数更高的答案”。

比较每次验证实际推进的词元、草稿开销、首词时间和并发吞吐。[12 月 21 日预印本](https://arxiv.org/abs/2612.35041)还提出利用草稿与验证的分歧估计不确定性。此处只读摘要，值得复现。两个模型意见一致也可能一起出错。

## 03　训练 · 一次小更新为什么会消失？

[12 月 29 日 Transformers 合并的 FlashOptim 接入](https://github.com/huggingface/transformers/commit/09cb35c90ecd82ab98019eb028e3422138d40af1)涉及优化器状态量化和低精度权重的主权重修正。[原始实现](https://github.com/databricks/flashoptim)与[论文](https://arxiv.org/abs/2602.23349)早于这次合并。新增的是训练框架接入。

在 1 的上方，BF16 相邻值相距 1/128。每步从 1 加 0.001 并立即舍回 BF16，按最近值舍入，第一次仍是 1，以后也可能一直是 1。先在高精度里累计八次再舍入，结果就能越过第一个间隔。优化器一阶矩、二阶矩和参数副本各占空间。只开启混合精度计算，也不代表参数已经以低精度存储。

**接续 [神经网络训练](../../ai-course/site/04-neural-networks.html)。** 固定数据顺序和更新次数，比较峰值显存、消失的更新比例、验证损失及断点恢复后的偏差。节省空间与保持数值精度需要同时验收。

## 04　推理服务 · 为什么缓存命中了还在等？

[vLLM 12 月 30 日的改动](https://github.com/vllm-project/vllm/commit/52d2113ba464b1ad973aeac92d141e17e65ba8cb)加入 CPU 侧按层排列和合并连续搬运区间的支持。配合 [KV offloading 文档](https://docs.vllm.ai/en/stable/features/kv_offloading_usage/) 看，命中只回答数据是否存在，还要问数据此刻在哪一级内存。

假设两端都连续的块编号为 1、2、3、8、9，可以分两段搬运。若 2 与 3 跨过注册内存边界，即便编号连续，也要再分段。传输总字节数没变，节约的是每次发起操作的固定开销。用同样的命中率和字节数，对照碎片与连续布局，报告恢复首词时间和尾部延迟。适合接在 [推理服务](../../ai-course/site/19-inference-serving.html) 的容量计算后。

## 05　图像编辑 · 把“要改的”和“要保留的”分开评分

[Ideogram 4.6 Dev 官方说明](https://ideogram.ai/models/4.6-dev/)给出了可核读的结构，文字、参考图和待生成图像的词元在单一序列中交互。官方基础流程描述为 34 层、12 步、无分类器自由引导。不能把另一模型上调高 CFG 的经验直接套进这里。[ComfyUI 的接入记录](https://blog.comfy.org/p/ideogram-46-open-weights-are-now)可用于核对模板。官方称开放权重，使用时分别查权重条款、插件和素材授权。

**接在 [Qwen-Image 2.1](../../comfyUI-course/site/23-qwen-image-2-1.html) 之后。** 用自制海报，只改日期，固定参考图和输出尺寸。记录日期字符是否正确、标志框是否位移、非目标区域是否变色。比较无参考、单参考、增加版式参考三个条件。多参考同时增加输入长度，应另记峰值显存和耗时。把原图原样返回会得满分保留度，却没完成任务。

## 06　视频 · 少算一次去噪，哪里最先坏？

[ComfyUI 12 月 22 日的 ForecastCache 提交](https://github.com/Comfy-Org/ComfyUI/commit/dd235f0d0f3b43079258702d99e97f6ceba9f1d9)加入实验节点。代码用实际计算过的历史来预测略过步骤的输出，设有开始、结束范围和连续预测上限，max_skip 默认 2。它发生在采样步骤里，跳过一次模型计算不等于删掉一帧视频。

用同一段自制的静物与快速侧移镜头，固定权重、种子、分辨率、调度器和步数。先禁用，再比较上限 1 与 2。记录真实前向次数、总耗时、边缘重影、文字漂移和音画偏差。若本来 30 次前向变成 20 次，调用数比为 1.5。假设前向外另有 10 个单位固定成本，每次前向花 1，端到端加速只有 40/30。实际还要计预测本身。

[H3 的另一条路线](https://huggingface.co/nvidia/MiniMax-H3-FP8)只量化指定 Transformer，卡片说明是 Diffusers 的 T2VA 管线。它没有证明你原来的 [ComfyUI H3 图](../../comfyUI-course/site/22-minimax-h3.html)能直接替换所有组件。做实验时不要同时换量化格式与缓存策略。

## 这几条线如何连回 Agent 201

[第 15 章](15-context.html)讲复用相同提示前缀，[第 17 章](17-cost.html)讲成本分母，[第 20 章](20-training.html)讲训练信号。把三者与上面的缓存放在一起，先问复用的是相同数据、搬移已有数据、还是预测尚未计算的值。最后一种必须把画质回归放进验收。
