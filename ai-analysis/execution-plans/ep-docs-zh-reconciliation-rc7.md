# EP: docs-zh 對帳——rc3→rc7 merge 後 128→137 頁同步

> **ep_type**: implementation（docs mode 主體＋一支 stdlib-only 工具腳本強化）
>
> **狀態：🚧 進行中**——✅ G0（`6803934d5b` 硬 gate 上線）｜✅ W0（`ef668b0b17` 結構遷移，gate 124/0/8/0）｜✅ Pilot（三頁全過 gate：funding_rate_update 96 分／accounting 9.3 分＋R5 獨立對照 5/5 pass／execution/index 93 分；模板定稿＝`reports/docs-zh-reconciliation/per-page-workorder.md`；term_gate HTML 註釋豁免落地）｜**進行中＝W2a 首批 execution family（reconciliation/algorithms/policies）**

baseline: `831bb9f8ba`（2026-10-17，rc7 升級波收尾 HEAD）
EN source pin: `55c0e82053`（upstream/master v2.0.0rc7 tip；fork 對 docs/ 的本地變更僅 AGENTS.md/CLAUDE.md，內容頁零差——已核對 `git diff 55c0e82053..HEAD -- docs`）
規劃討論: codex advisory（job `job-mvc9i61a-3xuq3l`，2026-10-17）——verdict 全文 `ai-analysis/reports/rc7-upgrade/docs-zh-plan-review-codex.md`；**有條件採納**，本 EP 的 gate 契約與波次結構即其裁決的落地。

## 背景與範圍

rc7 merge（`ca61072532`）後 docs-zh 語料 drift 盤點：5 clean / 120 drifted / 3 manual；123 頁 EN 原文變動合計 15,662 行（≤10 行 25 頁／11-50 行 40 頁／51-150 行 28 頁／>150 行 30 頁；機械改名僅 ~1.2%）。EN 結構變更三筆：

1. `docs/concepts/execution.md` 拆為 `execution/{index,reconciliation,algorithms,policies}.md`
2. `docs/concepts/reconciliation.md` → `execution/reconciliation.md`
3. `docs/concepts/data/order_book_depth10.md` → `order_book_depth.md`

**目標集合＝137 頁**。構成：現有 128 − 3 舊頁（execution.md、reconciliation.md、order_book_depth10.md 遷移）＋ 4 execution family 新頁（index、reconciliation、algorithms、policies）＋ 7 範圍內新增 EN 頁（concepts 4：simulation-modules、behavioral_models、data/catalog、python；developer_guide 3：callback_dispatch、python_adapters、runtime_conformance）＋ order_book_depth 改名。EN universe＝**原翻譯 EP 宣告範圍**（concepts 全量＋developer_guide 全量＋四支 how_to Rust authoring 頁）——api_reference/getting_started/how_to 其餘不屬範圍；G0 gate 以此 universe 對帳（2026-10-17 裁定）。舊 65/58 工作包分母在 W0 後重算，不直接沿用。

## 已決策勿重辯

1. **嚴格鏡像**（Q1）：mirror 目錄跟隨 EN 拆頁；不留舊單檔＋頂註。W0 須建「EN 舊節→EN 新節→ZH 段落」mapping，演算法舊譯移往 algorithms、對帳段落以新 reconciliation 結構去重併入，同一概念不得複製成兩份；policies 為全新翻譯單元。`OrderBookDepth10`→`OrderBookDepth` 須核實術語/型別/行為變更，非僅改檔名。
2. **對齊基準＝upstream commit**（Q2）：檔頭「最後對齊」指 `55c0e82053`（譯者實際對齊的 EN 樹），非 fork HEAD；每頁另記 EN blob hash（commit 溯源＋blob 驗內容身分）。檔頭 hash 只在內容覆蓋＋語義驗收過關後**最後**寫入。
3. **半自動化三分類**（Q3）：A 機械變換（語義字串相等＋映射唯一）／B 機械定位＋人工翻譯／C 人工重判重譯（定義、否定詞、條件、預設值、API/參數、code sample、表格、跨節相依）。機械改名非一律 A——API/type/enum 名稱必檢查合約。每 agent 交付「EN 節錨/change hunk → ZH 節錨/分類/人審證據」receipt；C 類高風險節由獨立於翻譯 agent 的 reviewer 抽查。
4. **>150 行頁預設按節重翻**（Q4）：行數僅做派工排序；升級整頁重翻的訊號＝節 mapping 不穩定／≥⅓ 實質節重寫或新增／關鍵域約束改變（reconciliation、execution policies、risk、order/fill、持久化）／整併後仍出現未知去向或重複節。**execution/reconciliation.md 為明確優先深度重翻候選**（新 EN ~1,012 行大幅擴展，舊譯僅 ~333 行）。
5. **gate 硬化是前置**（Q5/R1）：`--drift` 現為 advisory（有 DRIFT/MANUAL 仍 exit 0）——G0 先把它變成可作波次硬 gate 的形態，才進入任何翻譯波次。

## 波次

| 波次 | 內容 | 完成條件 |
|---|---|---|
| **G0** gate 契約 | link_check.py 強化：`--drift --en-ref <ref> [--wave <file>]` 模式——固定 target EN ref、驗 ref 可取與路徑存在、指定範圍內 DRIFT/MANUAL/missing/orphan 非零退出、未提交來源變動 fail-closed；README↔EN↔ZH 雙向集合對帳；ZH 檔頭 EN blob hash 記錄面；負向測例（先 RED） | 負向測例綠（故意漏節/壞 hash 會被擋）；對當前樹跑出 5/120/3 盤點與本 EP 一致 |
| **W0** 結構遷移 | 3 筆 mirror 搬移/拆頁＋舊→新節 mapping 表（落 EP 附錄）＋README 索引重排＋algorithms/policies 建待譯項（標 pending，**不得標已對齊**） | 路徑一一映射、章節去向表、舊路徑殘留 0、link_check 全綠；新頁 pending 明確 |
| **Pilot** 驗收校準 | 1 輕度頁＋1 高風險頁＋1 搬移頁，驗證 A/B/C 分類、coverage receipt 模板、獨立 reviewer 抽查流程 | 工單模板可重複；故意漏節/壞錨點能被 gate 抓到（負向演練） |
| **W2a** 高風險優先 | execution/{reconciliation,policies,algorithms,index}＋其餘 >150 行頁；每批 3-5 頁 | 每頁 coverage receipt＋獨立語義審核；檔頭 hash 最後寫入 |
| **W1+W2b** 滾動補齊 | 輕/中風險 8-10 頁批次，與 W2a 平行（每檔單 writer）；W0 後重算分組 | 每批機械 gate＋README 更新＋receipt |
| **Final** 全集閉合 | 全 corpus 雙向計數、全域 term/link/anchor、target-ref drift、跨頁術語/不變量抽查 | `0 drift / 0 manual / 0 missing / 0 orphan`（137 頁基準變動須附原因）；全 137 頁 consistency 報告齊（gate 第 7 項逐頁累積） |

## 紅燈（任一存在只能報「結構已移轉/翻譯仍待校」，禁報 aligned）

- **R1** drift 仍 exit-0 advisory 卻當硬 gate 用
- **R2** algorithms/policies 漏算或「只更新 hash」標完成
- **R3** W0 無 old/new section provenance、重複未去除
- **R4** source pin 指 upstream 但工作內容實為不同 blob
- **R5** 高風險執行/對帳語義節無獨立對照

## 每頁 gate（沿用六項＋第七項，第 3/4 項升級為 G0 硬化版）

1. 全節翻譯（對照原文無略節；`:::` directive 完整）——以 coverage receipt 證明
2. 譯註涵蓋 v1 殘留
3. term_gate（必要條件，非充分——語義正確性靠人審＋獨立抽查）
4. link_check（含 G0 硬化面：drift exit code、blob hash、集合對帳）
5. README 表更新
6. commit（`git add ai-analysis/`，僅指名檔）
7. **consistency 單檔檢查**（user 2026-10-17 指定）：對該頁跑 `/consistency <zh 頁路徑>`——六維（自洽／矛盾／順序／自包含／精準度／S-N）whole-document 檢查，🔴/🟡 findings 修完才過；報告節錄進該波 receipt。W0 結構遷移頁同理（重組後全文自洽是遷移品質的一部分）

## AC

- [ ] G0：負向測例（漏節、壞 blob hash、未提交來源變動）皆被非零退出攔下；正向 137 頁集合對帳輸出
- [ ] W0：3 筆遷移＋節 mapping 表落地；舊路徑殘留 rg 0 命中；新頁 pending
- [ ] Pilot：3 頁完成＋模板定稿（含 consistency 步驟）＋負向演練紀錄
- [ ] W2a/W1/W2b：137 頁全部 coverage receipt 齊；execution family 4 頁有獨立 reviewer 簽核
- [ ] Final：`0 drift / 0 manual / 0 missing / 0 orphan` @ `55c0e82053`；跨頁術語抽查 10 頁

## 進度 checkpoint（2026-10-17 22:05，/at 結算）

- **已收線 commits**：G0 `6803934d5b`｜W0 `ef668b0b17`｜Pilot `5b6529245a`｜W2a 批次一 execution family `d5ee2b8da6`｜批次二五大頁 `1c4ed111e8`。
- **Gate 現態**：`114 drifted / 0 manual / 7 missing / 0 orphan` @ `55c0e82053`、clean 16／137（`link_check.py --drift --en-ref 55c0e82053`）；term_gate 275 pairs 0 bare；link_check 1753 全解析。
- **在飛**：W2a 批次三五頁（spec_data_testing／architecture／live／dst／strategies）impl-lite 平行中——落地後照既有驗收節奏（每頁 consistency＋風險頁 R5→fix 批→glossary 批→gates→commit）。
- **剩餘地圖**：W2a 還有 ~14 頁（>150 行：message_bus 339 起）；W1（≤50 行 ~68 頁）＋W2b（51-150 行 ~27 頁＋7 新頁——`concepts/data/catalog.md` 須吸收 data/index 頁尾待分流 11 節，見其 banner 分歧清單）→ Final。派工底冊＝`reports/docs-zh-reconciliation/wave-plan.md`；單頁模板＝同目錄 `per-page-workorder.md`；receipt/consistency 報告同目錄 `receipts/`、`consistency/`。
- **執行指令（user 已裁定）**：全部派 flash（impl-lite）；每頁 gate 第 7 項 consistency 必跑；高風險 C 類 R5 獨立對照；每批 commit（授權基礎＝「更新doc zh OK，codex討論後開卡實作」＋「context夠你全跑完」——resume session 依 outward rule 重新驗證後續用）。
- **順手清清單**：glossary 6 詞 C 表標「補注後升 B」（lead-in／建構間距／流量控制視窗／事件段／進場均價／重述——各 1-9 處補注即可升）；`proxy` 與 `process-local` 未入表待裁決。
