## Verdict

**有條件採納 W0→W1/W2 路線，但目前的「完成」判準不成立。** 主要缺口不是翻譯速度，而是頁面搬移後的來源追溯、內容完整性，以及 `--drift` 作為硬 gate 的可靠性。先固定來源範圍與驗收契約，再批次翻譯。以下基於所給盤點，並唯讀核對目前 repo；沒有實作或重跑 gate。

### Q1｜mirror 拆頁：採嚴格鏡像，否決永久保留舊單檔

將 `docs-zh/concepts/execution.md` 拆為 `execution/index.md`，把 `docs-zh/concepts/reconciliation.md` 搬到 `execution/reconciliation.md`，新增 `execution/algorithms.md`、`execution/policies.md`；將 `data/order_book_depth10.md` 改為 `data/order_book_depth.md`。只留舊單檔加頂註會讓路徑鏡像持續失配，也使現有 drift 依相對路徑尋找原文的契約永久落在 `[MANUAL]`（`ai-analysis/scripts/link_check.py:94-99`）。既然用途是長期 code-reading corpus，維持 1:1 鏡像比較可追蹤；日後上游再改目錄，做一次明確的來源→目標 migration。

**W0 不能只移檔。** 舊 `execution.md` 本身已有「執行演算法」及「對帳回報」段落（`ai-analysis/docs-zh/concepts/execution.md:282-375,501-537`），而舊 `reconciliation.md` 也有獨立完整的對帳譯文。應先做 **EN 舊節 → EN 新節 → ZH 譯文段落** 的 mapping，辨識搬移、重複、改寫、全新增內容；演算法舊譯段落應移往新 algorithms，對帳段落則以新 reconciliation 的完整結構去重併入，不得把同一概念複製成兩份。新 policies 是獨立工作單元。`OrderBookDepth10`→`OrderBookDepth` 亦要核實術語、型別與行為有無變更，不能只改檔名。每頁檔頭原文連結、譯註、README、跨頁相對連結同步調整；必要時保留導航用途的索引連結於 README，而不是留下無對應原文的「舊翻譯頁」。

### Q2｜「最後對齊」：採 upstream commit `55c0e82053`，加來源一致性驗證

欄位應指**譯者實際對齊的 EN 原文樹版本**，所以選 upstream `55c0e82053`，不選 fork HEAD `831bb9f8ba` 作為語義預設。這次唯讀 `git diff 55c0e82053..HEAD -- docs` 僅見 `docs/AGENTS.md`、`docs/CLAUDE.md` 變更，尚未看到兩版 docs 內容頁有差別，故本次 pin 可用。若未來 fork 自行改 EN 原文，必須先確定翻的是 upstream tree 還是 fork tree；不同內容不能共用相同的「已對齊」宣告。最強的可追溯紀錄是 `target commit + EN path + git blob hash`（或等價的內容指紋），commit 負責溯源，blob 負責驗內容身分。

**先修 drift 比較語義。** 現有 `link_check.py:107-129` 固定比較 `<每頁 hash>..HEAD`，且 `--drift` 即使有 `[DRIFT]`、`[MANUAL]` 仍 exit 0；它目前是 advisory。要選明確的目標 EN ref（例如這次 rc7 upstream tip），驗證 ref 可取、對應路徑存在、來源 tree／blob 合乎宣稱，再把指定範圍的 `DRIFT/MANUAL/缺頁` 轉成真正的非零退出狀態。原文版本不可只藉「改檔頭 hash」宣告完成：只有內容覆蓋與語義審核過關後才更新。搬移頁須保留舊 EN path 與舊 baseline 的一次性 provenance 記錄，以免路徑變更讓 diff 無法回推舊譯對應何處。

### Q3｜W1 半自動化邊界：以「語義能否逐塊比對」分類，不以新增/刪除行數分類

| 類別 | 可做的事 | 必要判準 |
| --- | --- | --- |
| A：機械變換 | 路徑／錨點批量替換、byte-identical 程式碼塊搬移、純格式／拼寫／標點一致化、可驗證的相同段落移動 | 變換前後語義字串或程式碼內容相等；映射唯一，沒有名稱碰撞或斷鏈；仍通過結構 gate。**機械改名不是一律 A**，API/type/enum 名稱必檢查是否改合約。 |
| B：機械定位＋人工翻譯／審核 | 獨立的新解說段落、可明確定位的局部增補、未改附近定義的導覽/延伸閱讀 | 節錨唯一，前後依賴不變；新增段落由人審語境、術語與指向。純新增段落也不宜直接機器貼成已完成中文。 |
| C：人工重判後重譯 | 定義／限制／條件／否定詞、風控及 order state、重試/對帳權威、預設值、參數或 API、程式碼範例、表格欄位/行含意、範例輸入輸出、圖示/流程、段落拆併與標題語義改變 | 需看整個相依節與變更前後上下文，重新做 EN→ZH 覆蓋對帳；只靠 hunk 貼補會遺漏連動敘述。 |

每個 agent 交付 `EN 節錨 / change hunk → ZH 節錨 / 處理分類 / 人審證據` 的簡短 receipt。主 session 對高風險 C 類抽取**獨立於翻譯 agent** 的語義檢查，不能把同一 agent 的自評當驗收。

### Q4｜>150 行：採按節翻譯為預設，但明訂升級整頁重翻條件

行數僅做派工排序，因 rename/split 及 Markdown 排版可造成大量 churn。判定單位應改成**新 EN 目標頁的節與語義覆蓋率**；出現以下任何訊號，提升為「整頁重新建立譯文結構，逐節重譯」：

1. 新舊節無法形成穩定一對一／多對一 mapping（重排、拆併、跨頁移動或新模型取代舊模型）。
2. 約三分之一以上的**實質節**已重寫或新增，或局部貼補會使同一關鍵術語／不變量在不同段落互相矛盾。三分之一是啟動人工評估的工作門檻，不是品質統計事實。
3. 關鍵域的約束改變（reconciliation、execution policies、risk、order/fill、持久化/重試），或範例、表格、預設值與文字形成跨節相依鏈，逐 hunk 校對已不能保證完整性。
4. 第一次局部整併後，對照 section inventory 仍出現未知去向、重複節或大量二次修補。

**明確優先候選：`execution/reconciliation.md`。** 新 EN 已有約 1,012 行且大量新節（`docs/concepts/execution/reconciliation.md:1-1005`），原 ZH `concepts/reconciliation.md` 僅到約 333 行；行數不能直接推論缺譯比例，但新結構與約束已大幅擴展，建議以新 EN 結構為骨架，舊譯只作可逐節驗證的材料。`execution/policies.md` 是新目標頁，須完整翻譯；`execution/algorithms.md` 則先檢查舊 `execution.md` 相關段落能否乾淨遷移。其餘 30 頁不因 >150 行一概整頁重翻。

### Q5｜現有波次 gate 不夠；補四個必要機械契約與一項語義驗收

原草案 `檔頭 hash + link_check 0 fail + term_gate pass + --drift 該波歸零` **不能證明已對齊**：

- **來源／集合完整性（硬 gate）**：固定 `EN ref`、每頁 EN 路徑與 blob，逐項建立 `README row ↔ target EN page ↔ translated page` 雙向集合比對，保證無重複、無 orphan、無漏頁／意外降範圍。舊 128 頁若一進一出且新增 algorithms/policies 兩頁，**目標為 130 頁**；現有 `65 + 58 = 123` 是舊來源變動頁集合，**沒有包含這兩個新增目標頁**。W0 後重算 W1/W2 分母與 5 clean 頁基準，勿直接沿用原 65/58 工作包。對新增 EN 頁做單獨 discovery，因現有 drift 只掃已有 ZH 頁（`link_check.py:84-99`）。
- **差異覆蓋（硬 gate）**：每個目標 EN H2/H3 與重要表格、directive、code fence 建立對應 ZH 節/範例，標示「原樣沿用／已更新／新增／明確排除」；每個 EN diff hunk 均有處置；對新頁做全文節覆蓋。尤其檔頭在**最後**寫入，驗證不得以更新 hash 本身充數。
- **解析／連結可靠性（硬 gate）**：保持 Markdown fence、表格欄結構、directive 語法、相對連結、檔頭原文指向可解析；檢查跨頁更名後的舊路徑殘留與目標 `#anchor` 是否存在。現有 `link_check.py:22-81` 主要驗檔案存在，fragment anchor 沒驗，未配對 fence 僅 WARN；需要新增或補充檢查並有負向測例。程式碼示例／API literal 與 EN 預期版本逐節核對，除非附註明確說明偏離。
- **機械退出與波次邊界（硬 gate）**：`--drift` 必須能在指定 wave 內對任何 DRIFT/MANUAL/missing/orphan 非零退出，並對工作樹未提交的來源變動 fail-closed；目前 `link_check.py:126-129` 永遠回 0。`term_gate.py:83-102` 檢查所有 ZH 頁、只涵蓋 B 類部分詞，且 `SKIP_ZH` 和標題/程式碼有豁免（`term_gate.py:26-44,67-72`）；全域綠可作必要條件，但不是某頁「內容正確」的證明。遇到其他波次尚未通過時，要清楚區分 global failure 與本波次狀態。
- **語義驗收（必備人工判準）**：每頁至少核對改動節的「主詞／否定／條件／預設值／數字／範例／適用範圍」，高風險 C 類另做獨立 reviewer spot check。README 原有六項 gate 還包括全節翻譯、譯註檢查與索引更新（`ai-analysis/README.md:202-209`）；原草案不能把這三項縮成 hash/連結/術語。

### Q6｜最容易做壞的三件事

1. **假性 clean（最高風險）**：先更新 hash，或僅靠 drift/term/link 綠燈；工具仍會對遺漏整節的譯文宣稱 clean。對策：來源 blob + 節/hunk coverage receipt + 人工語義驗收，最後才更新 header。
2. **拆頁遺漏／重複／舊語義混入**：execution 的算法與對帳舊譯跨新頁重複，或 recon/policies 的新約束未被納入；新頁被當成 W0 完工。對策：W0 建 mapping、唯一 owner、README 雙向集合驗證；拆頁只標 structure migrated，直到 W2 驗證完才標 aligned。
3. **局部貼補產生相互矛盾的系統模型**：order lifecycle、reconciliation authority、retry/fill 等新規格在不同段落仍沿用舊譯，造成學習與後續實作判斷錯誤。對策：按 semantic unit 判斷局部或整頁重翻，高風險節採獨立審核並追溯 EN 原文。

### 建議波次（可交付與驗收順序）

| 波次 | 范圍與順序 | 完成條件 |
| --- | --- | --- |
| G0：baseline/gate 契約 | 固定 upstream SHA 與目標 docs 檔案集合；記錄 3 筆 old→new 移轉及 execution 子節去向；列出 EN 新增頁；定義 wave machine-check/receipt 格式 | 無漏頁／重複／集合不一致；drift 有可靠的機械失敗語義；明確記下這次翻譯的目標 EN snapshot |
| W0：結構遷移 | 搬/拆 ZH 檔、調整檔頭原文連結與 README，為 algorithms/policies 建待譯項（**不能先標已對齊**） | 路徑一一映射、章節來源去向表、舊路徑殘留與連結檢查通過；new page 明確 pending |
| Pilot：驗收校準 | 取 1 頁輕度、1 頁高風險及 1 筆搬移頁驗證 A/B/C 分類、coverage receipt 與驗收責任 | 有可重複操作的工單模板，且能故意製造漏節／壞錨點而被 gate 發現 |
| W2a：高風險優先 | 先做 execution/reconciliation/policies/algorithms 與其他 >150 行高風險頁；每批約 3–5 頁；必要時全頁重建 | 每頁語義/內容覆蓋與獨立審核完成 |
| W1＋W2b：滾動補齊 | 低/中風險頁可按原 8–10 頁批次與 W2a 平行，但每檔單 writer；其他重度頁按依賴排序；**W0 後重算分組** | 每批 gate/README/receipt 機械及語義驗收，更新對應 hash |
| Final：全集閉合 | 全 corpus 檢查、README 雙向計數、全域 term/link/anchor、target-ref drift、跨頁術語/不變量抽查 | `0 drift / 0 manual / 0 missing / 0 orphan`（僅在清單完整且 EN snapshot 未變時成立），130 頁基準若變動須附原因 |

### 紅燈／不可宣布完成

**R1** `--drift` 仍為永遠 exit 0 的 advisory 卻被當硬 gate；**R2** 新增的 algorithms/policies 漏算或「只更新 hash」就標完成；**R3** W0 沒有 old/new section provenance 和重複去除；**R4** source pin 指向 upstream 而工作內容其實來自不同 fork docs blob；**R5** 高風險執行/對帳語義節沒有獨立對照。任一紅燈存在，只能報「結構已移轉／翻譯仍待校」，不得報本波已 aligned。

**已核對的實體錨點：** `ai-analysis/scripts/link_check.py:84-130`、`ai-analysis/scripts/term_gate.py:23-102`、`ai-analysis/README.md:202-219`、`ai-analysis/docs-zh/concepts/execution.md:282-537`、`ai-analysis/docs-zh/concepts/reconciliation.md:18-333`、`docs/concepts/execution/{index,reconciliation,algorithms,policies}.md`。此 verdict 為 advisory，未更動源碼、譯文、README 或 Git。
