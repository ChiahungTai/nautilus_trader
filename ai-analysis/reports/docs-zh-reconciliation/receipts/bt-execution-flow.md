# Receipt: concepts/backtesting/execution-flow.md 對帳（W2a 尾批 B）

- ZH 頁：`ai-analysis/docs-zh/concepts/backtesting/execution-flow.md`
- EN 頁：`docs/concepts/backtesting/execution-flow.md`
- 對齊基準：`77ca77bd8d` → `55c0e82053`（EN blob `dd31267030d3d58bebb0f2bc35e9125a4b8576bf`）
- diff 規模：145+ / 50−（≈195 行，與派工 drift tier 一致）
- 分類統計（以 EN 節為單位）：C 類 2 節／B 類 2 節（皆全新大節）／A 類 3 節／無 diff 1 節
- 風險等級：中高——本頁為執行流程語義頁（結算時序＝回測-live 一致性的規則來源），C 類從寧認定

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| H2 Data and message sequencing（引言） | A | 被動→主動改寫、`actors/strategies`→`actors and strategies`，語義等值，ZH 不動 |
| H3 Main loop flow（含 mermaid＋計時器段落） | C | 整節重譯（見要點 1）；mermaid 三處變更逐字套用（圖內文字不譯＝corpus 慣例）；「三階段確保…」EN blockquote 保留＋譯文不動 |
| H3 Deferred option settlement | B | **全新節**全文翻譯（見要點 3） |
| H3 Command settling（重構為兩個 H4） | C | 整節重譯＋結算點規則表（見要點 2） |
| H3 Sandbox inbound latency（含 3 個 H4） | B | **全新大節**全文翻譯（見要點 3）；python code sample 逐字核對＝一致 |
| H3 Shutdown semantics | A | 措辭 polish（e.g.→for example、queueing→queuing、and friends→related handlers、兩處句構拆分），語義等值；僅清理既有譯文雙重括注殘留（見要點 4） |
| H2 Timer-only backtests | 無 diff | 不動 |
| H2 Deterministic trade IDs | A | 屬性條列加粗＋句構重排，語義等值；`T-{hash:016x}-{count:03d}`／FNV-1a／`(venue, raw_id, ts_init)`／36 字元上限逐字核對＝一致（見要點 5） |

ZH overlay 節（非 EN 鏡像）：導讀——補入結算點規則、選擇權遞延結算與 sandbox 入站延遲描述（主題數 3→5）；譯註——新增結算點增量說明、sandbox 單側延遲＋v2 import 聲明、新術語待辦三條，既有三條保留。

## C 類節重譯要點（每節最易錯三件事與處理）

1. **Main loop flow**：① 終止條件語義變更——「until no pending commands remain」→「until no command is eligible」：從「沒有待處理命令」改為「沒有符合資格（eligible）的命令」，eligible 呼應新結算點規則（命令可能存在但結算點不釋出），沿用舊譯「待處理」會陳述錯誤的終止條件，mermaid 圖內 note 同步改 eligible；② 第三階段新增交叉引用句「Earlier latency-delayed commands follow the instrument-scoped rules under command settling」不可漏譯，錨點連本頁新節（ZH 錨 `#命令結算`，標題存在已機械驗證）；③ 計時器段落新增否定句「A timestamp containing only portfolio snapshot timers does not release older latency-deferred commands」——否定詞＋「僅 portfolio 快照計時器」限定詞逐字保留，且 EN 由單段拆兩段（bar 聚合連結獨立成段），ZH 鏡像拆段。
2. **Command settling（重構）**：① 舊籠統敘述拆成「同週期命令」＋「因延遲而遞延的命令」兩節；新增「包括另一金融商品（instrument）的零延遲與同 tick 命令」——跨商品範圍限定詞為新增語義，漏譯會窄化規則；② 結算點表五列（市場資料／僅 portfolio 快照計時器／其他計時器／資金費率結算／關閉排空）逐 cell 對照——每列釋出範圍的差異（僅同時間戳 vs ＋該商品較舊 vs 全部到期 vs 推進至最後在途抵達）即規則本體；③ 「Market data for another instrument does not activate an older command against stale market state」雙重限定（另一商品＋過時市場狀態）譯為「不會讓較舊的命令在過時的市場狀態下生效」；模擬模組時點從「每週期一次」改為「命令迴圈完成後執行一次」。
3. **兩個 B 類新節（翻譯要點）**：選擇權遞延結算——`defer_option_settlement` 預設 `true`、直接驅動 `SimulatedExchange` 的兩個替代作法、「立即結算可能用到**較舊標的價格**」的粗體後果句逐項對譯；Sandbox 入站延遲——`latency_model` 跟隨 `fee_model` 配置模式、模型只涵蓋**入站側（inbound leg）**（venue 產生事件不受延遲）、命令時序三規則（到期前套用／零延遲段排隊例外／全數取消僅及於 venue 已收到的委託（order））、連動委託（contingency order）五規則（OTO 子單仍可啟動／late submit 對照現態／數量變更不重放）、停止時在途命令兩種處置（提交／修改／定向取消→駁回（rejected）事件；`CancelAllOrders`→靜默捨棄）——discard 與 drop 譯法分工（丟棄 vs 直接捨棄）。
4. **Shutdown semantics（A 類清理）**：EN 僅措辭 polish，語義等值；但既有譯文殘留「在途（inflight）（inflight）」雙重括注（前次 hunk 貼補痕跡），本次清理並依新 EN 拼法分化——bullet 1 `inflight`→在途（inflight）、bullet 3 `in-flight`→在途（in-flight）（glossary 拼法註記：括注跟隨原文拼法）。
5. **Deterministic trade IDs（A 類）**：屬性條列改粗體標籤；第二屬性句構重排（「`BacktestEngine.reset()` 不能鑄造碰撞 ID」＋「同樣保證適用於 sandbox 帶持久化委託（order）時的 `IdsGenerator` reset」拆兩句）語義等值；**移除舊版殘留 EN blockquote**（舊 EN 首條屬性的引文形式在新 EN 已改粗體條列，blockquote 形式不存在於 EN——非 corpus「EN 摘要句」慣例的適用對象）。

## 新術語待辦（glossary 未收，禁自改表）

| 新譯名 | EN | 出處 | 建議 |
|---|---|---|---|
| 結算點（settlement point） | settlement point | 結算點規則表 | 建議入 B 表 |
| 入站側（inbound leg）／入站（inbound） | inbound leg / inbound latency | Sandbox 入站延遲 | 建議入 B 表（與 ingress 入口（ingress）族對舉） |
| 執行通道（execution channel） | the runner's execution channel | 事件與命令時序 | 建議入 B 表 |
| 級聯（cascading） | cascading orders | 既有譯名，本次補首現括注 | 建議入 B 表 |
| 定向取消（targeted cancel） | targeted cancel | 停止時處置 | 描述性譯法，可不入表 |
| 同 tick／零延遲段 | same-tick / zero latency leg | 命令時序 | 描述性，可不入表 |

## 待分流清單

無——diff 無 EN 內容移往他頁；mermaid 刪除的 `check instrument expirations` 行，其概念移入**同頁**新節「選擇權遞延結算」與新圖 note，非跨頁搬移。

## 未涵蓋變更聲明

**零**——diff 全部 hunk 均落入上表節次；EN 節結構與 ZH 節結構一一映射（兩個 H3 新節＋其 H4 均已建）。

## 驗證證據（命令＋exit code＋節錄）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1821 link(s) all resolve
exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 4 bare B-term occurrence(s):        ← 首跑；4 筆全在本頁（在途×2、釋出×2），均已補括注
exit 1（首跑）→ 修後復跑：

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 302 strict B-pairs, 0 bare occurrences
exit 0

# 機械逐字核對（fences＋關鍵 span＋錨點）：
#   fence mermaid vs mermaid: verbatim=OK（34 行）
#   fence python vs python:   verbatim=OK（17 行）
#   missing spans in ZH: none（T-{hash:016x}-{count:03d}、(venue, raw_id, ts_init)、FNV-1a、
#     base_latency_nanos=1_000_000_000、Money.from_str("10_000 USDT")、Decimal("0.001")、
#     defer_option_settlement、InstrumentCloseType::ContractExpired、事件/命令名 30 餘個 span）
#   intra anchors used: ['命令結算'] → 標題存在，命中

# 禁跑項遵守：--drift --en-ref 未跑（dirty tree fail-closed 設計；commit 後由主 session 統一驗）
```

## 並行變更聲明

工作期間 working tree 有其他未提交變更（`concepts/actors.md`、`architecture.md`、`events/index.md`、`options.md`、`orders/*`、`positions.md`、`rust.md`、`developer_guide/design_principles.md`、`developer_guide/testing.md`，及 `term_gate.py`／`test_term_gate.py` 與多份新 receipt）——同波次其他對帳單的產物。gate 計數差異歸因：本單編輯前 baseline 已跑（link 1820／term 0 findings，皆綠）；編輯後 link +1（1820→1821）＝並行單位新增連結（本頁外部連結集合前後不變，5 條）；term_gate 302 pairs 前後一致、0 findings。本單僅觸 `execution-flow.md`＋本 receipt 兩檔。

## 模板反饋（非阻塞）

- 檔頭「最後對齊」存在兩種先例（Pilot 三頁無 EN blob 欄；execution/index 有 `EN blob:` 欄）——本頁採後者；建議模板步驟 3 明示採 `最後對齊 <ref> · EN blob: <sha>` 單一格式。
- glossary「括注跟隨原文拼法」規則（inflight／in-flight／in transit 三形）在本次 term_gate 首跑 4 筆 finding 中全部命中——凡譯「在途」不論 EN 拼法皆須括注才能過 gate；可考慮在模板術語步加一句提醒。
