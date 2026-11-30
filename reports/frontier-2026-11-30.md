# 前沿週報提案（2026-11-30，Asia/Shanghai）

窗口：2026-11-23 上午之後至 2026-11-30 上午（Asia/Shanghai）。上週週報已寫到 11/23 上午；本輪只列此後的實質進展，以及 11/23 當天已發生、但未寫進上週稿的兩條官方發布。倉庫 [Ryugu-07/course-library](https://github.com/Ryugu-07/course-library) 的 main 仍停在 [a35424f5](https://github.com/Ryugu-07/course-library/commit/a35424f5a8c42d86b0d9396f101a29f033540c22)（10/28 PR #3），沒有新提交、沒有開放 PR。本輪只提案，未改課程內容、未開 PR。

11/2、11/9、11/23 週報裡尚未獲准寫入的條目，本輪不重列。第 1、2 條是上週第 1、4 條的後續，應與先前提案一併看。

本週分量最大的是第 1 條（原庫機器檢查全部完成，並出現已通過同等檢查的短證）和第 2 條（楊–米爾斯委員會公開剩餘材料，質量隙仍未證）。建議先寫：1（更新原擬新講）＋2，以及 3（Lean 用來核量子電路）、4（迴圈 Transformer 選型）。第 5 條是開源肢體模型與評測架，標了中。其餘軌道沒有足以改寫教材的轉向。請告訴我要寫哪些。

## 數學／物理

1. 黎曼假設：原庫檢查全部跑完，並出現已核過的短證｜高
   - 一手：[Sutherland 原庫核對頁](https://math.mit.edu/~drew/grh/)（最後更新 2026-11-27 17:27 UTC＝11-28 01:27 Asia/Shanghai，頁面寫明 All checks have finished）；[Sutherland 短證核對頁](https://math.mit.edu/~drew/shortgrh/)（同一時間戳，全部檢查已結束）；[lsernau/grh-lean](https://github.com/lsernau/grh-lean)（commit 72fead10，2026-11-25 公開；README 為準）；[Schoenfeld 等價庫](https://github.com/AndrewVSutherland/schoenfeld-rh-lean)；[Lean／Mathlib 社群 11/21 聲明](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/)（本窗口未改文）；[Alpöge 原說明](https://alpo.ge/remark.pdf)；[Clay 黎曼假設題頁](https://www.claymath.org/millennium/riemann-hypothesis/)（仍是未解題陳述，未提及此次形式化）
   - 事實：上週稿寫到 Lean 預設／偏執核心對原庫 export 的重放，以及端到端 lake comparator，仍在進行。本窗口這兩項都已通過。原庫（175,187 個模組、15,531,759 行代碼）上，Lean 偏執核心於 11-23 19:01 UTC（11-24 03:01 Asia/Shanghai）接受全 export；lake comparator（Lean v4.36.0，對準規範挑戰檔）於 11-25 21:49 UTC（11-26 05:49 Asia/Shanghai）報告 “Your solution is okay!”，耗時 122 小時 45 分。Sutherland 頁在 11-27 17:27 UTC 標為全部檢查結束，包括先前已通過的編譯、三條標準公理、沙箱重建、export 位元組一致、leanchecker、nanoda、con-leche／con-ron 的 --compare，以及此次補完的預設／偏執核心與端到端 comparator。
   - 11-25 另公開一份短證：Luke Sernau 寫明，它以 Alpöge 的證明為底，並與 Anthropic 同事及 Claude 合作產生；許可證是 Apache 2.0，版權標為 Anthropic, PBC。倉庫有兩個獨立 Lake 專案，證明的是同一組五條定理（Mathlib 的 RiemannHypothesis，以及 zeta／Dirichlet L 函數的零點陳述；GRH 範圍與原庫相同，仍只到 Dirichlet L）。可讀版約 803 個檔、299,902 行代碼；緊湊版約 794 個檔、76,149 行代碼。Sutherland 對兩版都跑完檢查：兩邊編譯通過，五條定理只依賴 propext／Classical.choice／Quot.sound，內核重放、兩機獨立 export 位元組一致，nanoda、con-leche、con-ron 及其 --compare 均接受；lake comparator --paranoid（Lean v4.35.0）對兩版都報告 “Your solution is okay!”。可讀版的 lean4lean 需要 332 GB 記憶體，較小的機器（128 GB）那一次被中途停下、沒有裁決，較大的機器已通過；不要把中途終止寫成 lean4lean 拒絕。
   - 同一核對頁還記錄一條算術後果：Schoenfeld 1976 年的顯式界（對所有 x ≥ 73.2，|ψ(x) − x| < √x log²x / (8π)）等價於 RiemannHypothesis，以及把緊湊版的 riemannHypothesis 接上去之後的界本身，都通過了 lake comparator --paranoid（等價檢查於 11-26 17:23 UTC，端到端界於 11-26 19:51 UTC）。Sutherland 寫明：Schoenfeld 庫同樣只通過機器檢查，也是 AI 代寫。
   - README 原文寫：證明只通過了機器檢查；沒有數學家從頭讀完，也沒有伴隨的論文。這不是新的獨立證明，也不是 Clay 頒獎。ERH 仍未見到釋出。社群 11/21 對原庫的聲明未改。
   - 放置：(b) 維持上週提案，新開 ai-course/lectures/21-rh-lean.md，把本週材料寫進去，不要另開第三講。建議在原大綱上加兩節：⑧ 11-25 至 11-27 原庫剩餘檢查全部通過（偏執核心與端到端 lake comparator 的時間與結果）；⑨ 短證是同一組定理的縮編（行數、兩版、Anthropic 版權、機器檢查通過、無人讀完、無論文），以及 Schoenfeld 界是已核過的推論、不是另一條千年題。20-lean-proves.md「## 5. 研究案例」仍只加 2–3 句指向新講。不要寫成「RH 已獲 Clay 獎」「ERH 已證」或「數學家已經讀懂短證」。

2. 楊–米爾斯第四份聲明：剩餘材料已公開，質量隙仍未證｜高
   - 一手：[KITP 工作組頁（11-25 更新）](https://www.kitp.ucsb.edu/statement-by-the-yangmills-working-group)；[第四份聲明 PDF（2026-11-25）](https://www.kitp.ucsb.edu/sites/default/files/4th-Statement-About-Quantum-YangMills-Theory_Nov-25.pdf)（Douglas、Gross 主席、Jaffe、Klebanov、Nekrasov）；[submissions 索引（Updated 25 November 2026）](https://github.com/yang-mills-group/submissions)；[11-15 非正式稿倉庫](https://github.com/yang-mills-group/OpenAI-informal-20261115)（README 寫明 1,147 頁，PDF：continuum-yang-mills-theory.pdf）；[11-4 擾動匹配評估摘要](https://github.com/yang-mills-group/submissions/blob/main/docs/assessments/november-4-assessment.pdf)；[十月評估](https://github.com/yang-mills-group/YM/blob/main/docs/assessment-1.pdf)；[Clay 題頁](https://www.claymath.org/millennium/yang-mills-the-maths-gap/)
   - 事實：上週稿仍停在 11/9 第三份聲明，並寫「1,147 頁手稿仍未公開」。11-25 委員會改口：在社群就「延後公開」的政策做成公開討論之前，他們不再扣住材料，當日公開手上全部剩餘 OpenAI 材料，「這次公開不是背書」，各件標為未評估（unassessed），已知問題一併附上，正式評估隨後補。索引現在列出：十月非正式稿與純 YM 構造（已有具名作者、經小組通過的十月評估）；11-4 的擾動匹配 YM、有質量 QCD；11-15 的手徵 SU(5)，以及涵蓋上述三個十一月構造的 1,147 頁更新稿（第 VI 部分自第 760 頁起為有質量 QCD，第 VII 部分自第 923 頁起為三代手徵 SU(5)）。十月評估的結論未改：構造給出滿足 Wightman 公理的理論，但沒有證明無限體積極限唯一，也沒有質量隙，因此不是完整的 Jaffe–Witten 問題。11-4 一頁摘要補了「每一有限階都對上指定的擾動參考」，並重申兩次提交都未建立質量隙或唯一無限體積極限；索引寫明這些較晚的摘要是 GPT Astra 在人工監督下生成，human review remains limited，不要把它們當成與十月評估同一等級的小組通過文件。第四份聲明還說：OpenAI 最初拿來作為判定標準的形式定理「稍弱」，小組另寫了更強的測試，第一次提交通過了；先前工作的歸屬也不完整。
   - 放置：(a) physics-course/lectures/pp-03-qcd-hadrons.md 既有「### 2026-10-28 研究窗口」後加 2026-11-25 前沿補充，寫清四點：手稿與後續 Lean 已公開、公開≠背書、十月存在性結論未改、質量隙／唯一無限體積／Clay 獎仍開著；並提醒較晚摘要的人工審閱有限。20-lean-proves.md §5 加一句指向，對照第 1 條「檢查完成仍不是頒獎」。不要寫成「楊–米爾斯千年題已解決」或「QCD／SU(5) 已獲委員會認證」。

3. DeepMind 用 Gemini 4 代理團隊找出、並用 Lean 核過量子電路｜中高
   - 一手：[DeepMind 部落格 2026-11-23](https://deepmind.google/blog/finding-faster-quantum-algorithms-with-agents-and-formal-verification/)（Shirobokov、Jaderberg、Babbush 署名）；[arXiv:2611.09822](https://arxiv.org/abs/2611.09822)（頁面日期 2026-11-16，官方解讀以 11-23 部落格為準；上週週報未列入）；[GitHub google-deepmind/formal-quantum-computation](https://github.com/google-deepmind/formal-quantum-computation)
   - 事實：作者用多組彼此獨立的 Gemini 4 代理，對形式化的正確性與代價規格搜索量子程式，再用 Lean 證明後寫入共用筆記；每四小時各隊在虛擬會議上交換想法。官方部落格給出的數字是：慣性約束聚變相關電路的計算代價（量子位元與操作的綜合指標）降為 11.8 倍、邏輯量子位元從 5,650 降到 4,338；一種光化學反應模擬便宜 8 倍；藥物代謝相關的細胞色素 P450 模擬改進 2.5 倍、記憶從 481 降到 333 量子位元；某一個平行 Grover 實現加快 2.57 倍；用於把數字載入量子態的 arcsin 例程加快 290 倍。摘要把聚變寫成約 12 倍，寫教材時用部落格的 11.8 倍。作者明確寫：這些電路若要跑科學模擬，所需資源仍超過第一代糾錯量子電腦大概能提供的量。教學點不是「量子電腦已經能算聚變」，而是：這類電路無法在經典機器或現有小裝置上測，他們改用 Lean 裡的量子 Hoare 邏輯來核正確性與代價，並開源庫、規格與已核解答。這是預印本加公司部落格，不是期刊論文。
   - 放置：(a) ai-course/lectures/20-lean-proves.md「## 5. 研究案例」加 2026-11-23 前沿補充（Lean 也可以核「無法經典模擬的算法」，核過的是規格裡的正確性與代價，不是硬體已跑通）；並在 physics-course/lectures/qi-02-algorithms.md 相應節加同樣幾句，指向開源庫。不要把 290 倍寫成通用量子加速，也不要寫成應用已經能上機。

## AI／Agent

4. GLM-5.4：旗艦級迴圈 Transformer，權重與 API 都還沒放｜中高
   - 一手：[Z.ai 部落格 2026-11-23](https://z.ai/blog/glm-5.4)；[官方模型頁](https://docs.z.ai/guides/llm/glm-5.4)
   - 事實：這是 11-23 當日發布、未寫入上週稿的條目。GLM-5.4 把已預訓練的 GLM-5 基座中 28 層權重共用、每 token 跑兩遍；官方把基座寫在 750B 量級，並自稱智能可與 2T–3T 參數的模型相比（作者說法）。三項工程改動是：每輪獨立的 per-token 閘、跨圈共用稀疏 KV 再加上第二圈的滑動窗口、第二圈重用第一圈的稀疏注意力索引。官方寫明：從零訓練的迴圈模型，在同樣預訓練算力下仍落後非共用模型，所以他們是繼續訓練已有基座，而不是從零訓迴圈網。30B 等參對照（約多 10% 訓練算力）是作者實驗；旗艦模型承認容易陷入過長的「馬拉松式思考」。現已對 GLM Coding Plan、ZCode、Z.ai Chat 開放；文頁寫 API Coming Soon，權重「計劃在完成必要的安全加固後負責任地開源」，截至本掃描尚未見到正式權重或公開 API。可與上週的 Inkling 2 Mini（中間 12 層跑三遍）對讀：迴圈次數是隱藏算力，標稱參數低估前向代價；兩者結構相似，但規模與開放程度不同。
   - 放置：(a) ai-course/lectures/10-model-landscape.md 在上週提案的「2026-11 選型卡」加一條 GLM-5.4（幾句＋來源，標清權重／API 未放、2T–3T 是作者自比）；並在 19-inference-serving.md 或 frontier-02-reasoning-rl.md 接在 Inkling 2 Mini 旁，寫迴圈深度、KV 與索引重用。不要寫成已經開源，也不要採用「已追平 2T–3T 模型」的宣傳句當作獨立評測。

5. SenseNova-RoboRSI-27B：開源 27B，用同一套權重從模擬走到真機夾爪｜中
   - 一手：[Hugging Face 介紹（Published November 25, 2026）](https://huggingface.co/blog/sensenova/roborsi)；[權重卡 sensenova/SenseNova-RoboRSI-27B](https://huggingface.co/sensenova/SenseNova-RoboRSI-27B)；[商湯英文新聞稿 2026-11-25](https://www.sensetime.com/en/news/sensenova-roborsi-27b-full-release-20261126-1138)
   - 事實：完整版給所有任務同一組工具，模型可以檢查 VLA 提出的軌跡、只執行其中一段，或自己寫程式來定位夾爪（Code as Policy）。作者在 RoboDojo 新的 Agent 協議下（評測時不給任務專用示例、技能或預設流程），報 seed 0、layout 0 的平均進度 34.7（Preview 重測為 10.0），比 RoboDojo 團隊為 GPT-6 Astra 登記的 27.6 高 7.1 分；在他們的共用 Harness 對照裡略高於 GPT-6.1 Sol 的 33.7。消融：只改 Harness 到 24.8，只訓模型到 32.2，兩者一起到 34.7。同一組 27B 權重搬到真機：Piper 把物體放入碟中 6／10，Piper X 疊方塊 9／10。這是作者自報，而且模擬分數來自單一 seed／layout，不是完整排行榜重放；真機是平行夾爪機械臂，不是靈巧手，也不是矽谷新創把 Astra 接到靈巧手上的新演示。教學點與上週 ForceHarness／JustRUA 同一條線：差距往往在模型與 harness 怎麼一起演，而不只是換一個更大的 VLA。許可證需以 Hugging Face 模型卡為準，寫入時再核一次 SPDX，不要提前寫死。
   - 放置：(a) auto-course/lectures/20-learning-control.md「三、sim2real」或「五、真正有前景的落点」加 2026-11-25 前沿補充，寫清單一 seed／layout、作者自報、夾爪而非靈巧手。可在 ai-course/lectures/research-07-vision-language-action.md 或 research-08-embodied-evaluation.md 鏡像 1–2 句，並刷新 embodied-evaluation-protocols 帳目。

## 本週不單獨立項（仍有追蹤）

- ETH：獨立審查仍無裁決、仍無會議日期，組織者「參與≠認證」未改。只刷新 eth-refutation-2026-10 帳目，不重列上週第 3 條。
- Navier–Stokes Lean 錯譯（[arXiv:2610.08144](https://arxiv.org/abs/2610.08144)）未見 v2 或官方更正；局部光滑化仍無公開筆記。只刷新帳目。
- Qwen4 較小規模開放權重：截至約 11-28 的公開追蹤，仍未釋出；Qwen4-Max 仍是 API。不要把「即將」寫成已放。
- deepseek-harness：11-28 發布 dsh-v0.2.3-alpha.3，在 alpha.2 之上加了雲端語音轉寫、實驗性朗讀、Office 預覽、即時通訊外掛與 Connectors 分頁等，仍是 prerelease。上週第 8 條若獲准，寫入時改指最新 alpha，不必另開條。DeepInfer 本窗口無新的正式切割。
- ComfyUI：最新是 11-28 的 v0.46.4，屬 11-18 的 v0.46.0 修補，沒有新的破壞性功能。只刷新 comfyui-core-manager-registry-templates。
- 生命科學／醫學：本窗口未核到基因編輯、mRNA／個人化疫苗或細胞治療的新批准。lonvo-z 的 PDUFA 仍是 2027-03-10。deramiocel 在上週完整回應函之後，公司表示打算申訴、說明會改期，沒有新的評審結論，不重列。Neuralink VOICE 無新的正式臨床結局數據。
- 晶片與材料：沒有核到足以改寫教材的製程、封裝或開源 EDA 轉向；材料／超導／電池的單篇論文未達本週立項門檻。化學仍無對應課程，本週也沒有需單標「尚無課程」的重大結果。
- Clone Torso 4、GR00T 2 權重仍未見到正式上市或開放。本窗口沒有核到矽谷新創把 GPT-6 Astra 接到靈巧手的新的一手演示（第 5 條是開源 27B 加夾爪）。

## 素材帳目（過期項）

以倉庫 tools/ecosystem_snapshots.json（as_of 2026-10-28）為準，今天（11/30）已過期：

- eth-refutation-2026-10、local-smoothing-all-dimensions-2026-10、yang-mills-existence-2026-10（皆原到期 11/04，已逾期 26 日）：第 2 條與「不單獨立項」中的 ETH／局部光滑化即為本輪追蹤。建議寫入時把 YM 到期延到 12/14，狀態改成「存在性評估未改、11-25 已公開剩餘材料與 1,147 頁手稿、質量隙仍開、較晚摘要人工審閱有限」；ETH／局部光滑化若仍無裁決或筆記，可再延到 12/14。
- 上週已過期、本輪有新材料或可一併刷新：lean-what-a-check-guarantees（第 1、3 條）、gpt-6.1-terra（頁面仍在；選型卡改記 6.2／Neon／Hy4／本週 GLM-5.4）、deepseek-harness（alpha.3）、deepseek-deepinfer（無新切割）、agent-permissions-and-evals（本窗口無足以改寫教材的權限規則變化）、minimax-h3、qwen-image-2.1、qwen3.8-27b、comfyui-core-manager-registry-templates（v0.46.4）。
- 本週剛到期（verified_on 2026-10-28、review_days 30，到期 11/27）：graft-and-alignment-auditors（本窗口無新的一手結果）、embodied-evaluation-protocols（第 5 條）、math-research-reading、biomed-clinical-frontier（本窗口無新的核心批准或 III 期正文）。寫入獲准條目時一併延期並改狀態。
- 未過期、不必本週強寫：swe-agent-and-evaluation-harness（約 12/19）、energy-materials-2026、computational-materials-ai、python-free-threading-and-inference、bio-models-and-function（皆約 12/27），以及更長週期的功能安全、數位孿生、氣候指標、後量子、Maia 架構。

核准後再寫：只新增、不刪舊文；新文字用繁體、放進注明日期的「前沿補充」；更新帳本；只重建動到的課程並跑審計；開 PR。直接合併仍未授權。完整稿亦在本倉庫 frontier-reports 分支的 reports/frontier-2026-11-30.md。
