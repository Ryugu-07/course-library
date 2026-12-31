# 2026 年 12 月 31 日补充核读

本次只给三组新记录设置核查日。[Agent 201 的源码索引](../agent-systems/sources.json)保存版本与行号。模型与工作流的证据、课堂算例和原课程入口见[研读札记](../agent-systems/field-notes.md)。

## agent201-autonomy-and-realtime

核读 Goals 示例、推理强度、自动化、Skydive 公告、实时会话、动态工作流、A2A 和 App Server。产品的输入优先级与公开 SDK 中断语义分开讲解。代际编号和队列是课程实现。后续修改原版 Mini Codex 的完成语义时，需要同步重放第 1 章的三条记录，复查第 20 章的训练输入。

## hybrid-attention-and-memory

对照 GLM-5.3-Flash 的模型卡与 Transformers 特定版本的实现，区分激活、上下文读取和额外预测头。Qwen4 12 月 7 日更新用来教解码验证。12 月 29 日 FlashOptim 接入与 30 日 vLLM KV 卸载布局改动均按仓库提交说明，未声称已进入本机版本。草稿分歧的预印本只读摘要，未复测吞吐或显存。

## aigc-editing-and-forecast

核读 Ideogram 4.6 Dev 的单序列条件、采样默认值与 Comfy 接入说明，另读 ForecastCache 实验节点的源码及 H3 FP8 模型卡。区分预测跳步和低精度加载。尚未在实际显卡上复现，不更新硬件门槛或给出画质承诺。

## 本轮课程落地

模型 21–24 讲增加候选召回、整轮解码、舍入补偿、主存恢复四个算例。ComfyUI 24–25 讲对照固定的 Ideogram 编辑模板和 ForecastCache 源码，新增矢量海报、外推偏差与耗时分解。所有课堂计时均为合成数据。Agent 201 加入入门重放和 20 个带反馈的判断题。自动复查见 `tools/check_model_systems.js` 和 `agent-systems/check_course.py`。
