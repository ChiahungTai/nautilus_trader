# EP: docs-zh 對帳——rc3→rc7 merge 後 128→137 頁同步

> **ep_type**: implementation（docs mode 主體＋一支 stdlib-only 工具腳本強化）
>
> **狀態：✅ 完成（2026-10-18）**——137/137 頁對齊 `55c0e82053`，硬 gate 全綠（`0 drifted / 0 manual / 0 missing / 0 orphan`）；137 頁 consistency 報告齊（139 份）；家族調和 7+2 項裁定收斂；codex 檢查腿四跑（W2b 尾/W2b 終/新頁/W1）全 0🔴。term_gate 336 pairs 0 bare、link_check 1986 全解析。glossary 336 B-pairs（初 256）。收案 commits：c204026812（W1）＋Final 波。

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

- [x] G0：負向測例（漏節、壞 blob hash、未提交來源變動）皆被非零退出攔下；正向 137 頁集合對帳輸出
- [x] W0：3 筆遷移＋節 mapping 表落地；舊路徑殘留 rg 0 命中；新頁 pending
- [x] Pilot：3 頁完成＋模板定稿（含 consistency 步驟）＋負向演練紀錄
- [x] W2a/W1/W2b：137 頁全部 coverage receipt 齊；execution family 4 頁有獨立 reviewer 簽核
- [x] Final：`0 drift / 0 manual / 0 missing / 0 orphan` @ `55c0e82053`；跨頁術語抽查 10 頁（家族調和 7+2 項裁定收斂＋codex 四輪獨立檢查全 0🔴）

## 進度 checkpoint（2026-10-18 清晨，/at 03:00 resume 結算）

- **⚠️ commit 全數 PENDING**：本 resume session 依 outward rule 不執行 commit/push（前卷授權已失效）；下列所有已完成工作停留在 working tree，等待 user 逐批授權 commit。**建議 commit 切分**：①批次五收線（12 頁＋glossary B 表新詞＋term_gate 空白/換行豁免＋events-index 表格欄寬債修復＋fix 批五處）；②批次六（releases／custom_data／order_book／cache／trade-execution＋receipts/consistency）；③批次七（visualization／continuous_futures／orders-emulated／concepts-adapters／reports＋fix 批四處）。每批 commit 後跑 `link_check.py --drift --en-ref 55c0e82053` 取機械 gate 數（dirty-tree fail-closed 設計，commit 前不可跑）。
- **已收線 commits（前卷）**：G0 `6803934d5b`｜W0 `ef668b0b17`｜Pilot `5b6529245a`｜W2a 批次一 `d5ee2b8da6`｜批次二 `1c4ed111e8`｜批次三 `5ceada854b`｜批次四 `4fad4c6609`。
- **本 session 完成（全部未提交）**：
  - **批次五驗收閉環**（12 頁，checkpoint 時在飛）：12 receipts 齊；consistency 補齊三份（bt-execution-flow 97/0/0、events-index 92/0/1黃＝v1 表寬債→已修、architecture-recheck 9.4/0/0）；R5 三頁 18/18 pass（r5-orders-options.md）；fix 批五處（orders/index×3、orders/advanced passive resting、**glossary release 條目 single-source drift 反向修正**——OTO 語境回寫釋出）；term_gate.py 空白/換行括注豁免＋test 5 測例。
  - **批次六**（W2a 收尾＋W2b 前四）：releases（A7/B3/C1）、custom_data（C3 含 Feather→StreamingFeatherWriter 語義反轉）、order_book（C6 含 OrderBookDepth 改名合約）、cache（C2）、trade-execution（C5 L1/L2-L3 分支）。consistency 五份全過（96-98 分、R5 全 pass、黃燈僅 releases L146→已派修）。
  - **批次七**（W2b）：visualization（C8）、continuous_futures（C1）、orders/emulated（C5 釋出後風控語義重寫）、concepts/adapters（B4/C2 含 reduce-only 執行合約）、reports（C8 含 HEDGING 快照反轉＋統計類別唯一性反轉）。consistency：adapters 97/0/0、orders-emulated 96/0/1黃（events/order_emulated+order_released 兩鄰頁 stale 譯註→已派修）、reports 96/0/0；visualization＋continuous_futures 在飛。
  - **批次八**（W2b）：overview（C1＝EN 撤回 research-to-live 等價宣稱＋Wallet 列＋OrderBookDepth 順手改）、fill-prices-and-matching（C2＝L1 殘量三條件＋FIXED_PRECISION 兩層規則）、logging（C1＋B4 含 Python callback exceptions 新節）、value_types（C4 含 Money 貨幣精度/float 16-18 界線）。consistency 四份：overview 90/3黃→已修（hardening 誤植/三詞組越源/mosaic 路徑）、fill-prices 96/1黃→已修（顯示量詞形）、logging 97/0、value_types 97/0；R5 全 pass。
  - **批次九**（W2b 尾段）：dg/shell（A3/B2/C3）、concepts/configuration（C1＝LiveExecutionEngineConfig×3＋[0,86400] 約束）、dg/coding_standards（A4/B1/C5＝keep-thin 封閉清單＋typos 強制化＋命名規則 4-6）。consistency 三份：dg-shell 95/0、configuration 95/1黃（跨頁詞形）、dg-coding-standards 95/1黃（跨頁詞形）。
  - **Glossary 批二**（批次六/七/八/九新詞）：+7 B（annotated tag／promotion on close／non-disjoint／trade budget／rebase／admission order／send-or-reject）+1 C（matching core）；close-all、唯讀快取視圖、啟動模式、portfolio equity snapshot 裁定不入表（flooding/描述性理由）；三處譯註狀態刷新（custom_data/releases/adapters）。exact precision（fill-prices）、標註/解析器族（coding_standards）等批次八/九新詞**尚未收編**——下輪 glossary 批。
  - **term_gate 兩筆強化**：①B 詞與括注間空白/換行豁免（批次五收線）；②STRIP_WORDS＋「強化學習」（C 複合詞含 B 詞「強化」子字串碰撞——RED→GREEN TDD，測例 5→7）；corpus 終態 319 pairs 0 bare。
  - **彙總 fix 批兩輪**：前述批次五五處＋批次六/七七項（releases 施事方向、adapters live 反引號、events/order_emulated＋order_released 兩頁 stale「再風控」譯註改述——順帶修掉錯誤路由目標 ExecutionClient、overview 三項、continuous_futures 兩項、rust.md:759＋execution-flow.md:239 stale 譯註）＋fill-prices 顯示量一詞。
- **Gate 現態（`808d47f8c6` 後乾淨樹實測，2026-10-18 晨 post-build 收斂 commit）**：`76 drifted / 0 manual / 7 missing / 0 orphan`、**clean 54／137**；term_gate 319 pairs 0 bare（test 10/10）；link_check 1835 all resolve。post-build：scripts diff reviewed（0🔴0🟡5🟢，G1/G2/G4 已修、G3 記 tradeoff）；tour corpus 109/110 stale＝user 裁定 deferred（CR-15）。
- **剩餘地圖（本 session 交班）**：W2b 尚餘 11 頁（apis-and-runs 95、test_datasets 85、markdown_style 82、bar-execution 79、fill-models 75、order_fill_voided 74、concepts/index 70、benchmarking 64、synthetics 62、data-and-venues 59、dg/python 55——按此序）＋**7 新頁**（simulation-modules、behavioral_models、data/catalog 須吸收 data/index 頁尾待分流 11 節、concepts/python、callback_dispatch、python_adapters、runtime_conformance）；W1 ~70 頁；Final 全集閉合。
- **家族調和待裁決清單（跨頁 🟡，非單頁缺失）**：①層級 vs glossary C「檔位（book level）」（回測群用「層級」）；②archive 動詞兩譯（歸檔 vs 封存）；③closed position（已平倉 vs 已關閉）；④未成交（fill）委託 vs glossary 形「未成交委託（open order）」（configuration/strategies 分裂，strategies 譯註誤標 B 詞）；⑤執行客戶端（配置）vs 執行 client 配置（coding_standards vs adapters.md:601，glossary 支持前者）；⑥caller 兩譯（shell 頁內）。均記於各 consistency 報告，Final 前統一裁決。
- **派工底冊**＝`reports/docs-zh-reconciliation/wave-plan.md`；單頁模板＝`per-page-workorder.md`（模板反饋累積：blockquote/mermaid「原樣保留仍需逐字檢查」、譯註引用 glossary 釋義需改述禁照抄 B 詞中文形、殘留原文 blockquote 隨輪清除規則——下次改版模板時吸收）。
- **執行指令（2026-10-18 晨 user 更新三條）**：①主 session＝**Marshal**（编排收線，不親譯）；②工作全派 **impl-lite（flash）**；③**每批做完加 codex 檢查腿**——批次 flash 驗收（consistency/R5/fix/glossary）後、commit 前，經 bridge 派 codex（webgpt 預設、READ-ONLY）審該批 diff，findings 回主 session judge 後才 commit。既有流程面不變：每頁 consistency＋風險頁 R5＋fix 批＋glossary 批（批次六詞已收編；「標註 tag 變體」經查批次六已收——本註記更正）。
- **順手清清單（更新）**：glossary C 表「檔位（book level）」vs 回測群「層級」分歧待裁決（trade-execution receipt 提出）；「archive 動詞」跨頁兩譯（歸檔 vs 封存）、「closed position」（已平倉 vs 已關閉）家族調和項（reports consistency 提出）；paper trading A 表補條建議累積兩頁。

---

## ✅ 收案確認（2026-10-24 補記——memory-audit 弧）

上方「進度 checkpoint（2026-10-18 清晨）」段屬歷史快照：其中「⚠️ commit 全數 PENDING」已由後續 session 逐批授權 commit 解除，段落保留作時間脈絡不改寫。最終態：AC 全數 [x]；收案 commit 鏈五筆＝`808d47f8c6`（W2a 尾＋W2b 批 5-9）→ `c204026812`（W1 完成、137 頁全集對齊）→ `46e88b2462`（Final：EP closed、all green）→ `fad6e0372e`（終端修復批 15 項）→ `7a11c05eb1`（data-and-venues 措辭調和）；`ai-analysis/README.md` 進度表已標 ✅ 137/137 收案（2026-10-18）。狀態權威＝本節 AC 核取＋README——機械消費者以本節為準，勿以歷史 checkpoint 內的 PENDING 字串判定現況。
