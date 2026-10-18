# Receipt：concepts/events/index.md（W2a 尾批 B）

> 工單：docs-zh 對帳——單頁（W2a 尾批 B）· 2026-10-17
> 對照組：`docs/concepts/events/index.md` @ `b3fab0b184` → `55c0e82053`（`git diff b3fab0b184..55c0e82053`，83 insertions／85 deletions，≈168 行 tier）
> 譯文：`ai-analysis/docs-zh/concepts/events/index.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 9d1f866157e608b32020556a4f697e583166197d`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro（NautilusTrader models…） | — | EN 無 diff，沿用 |
| 2 | Event categories（表） | — | EN 無 diff，沿用 |
| 3 | Handler dispatch 本體 | A＋B | 特定/彙總 handler 加粗（A）；新增「strategy 僅在運行期間傳遞事件；啟動前/停止後抵達的事件不派發」段（B；否定＋條件 C 級警覺）；自原 #16 移入 data actor 段（頁內搬移，譯文照搬原文 URL） |
| 4 | Handler dispatch > Order events 清單 | — | EN 無 diff，沿用 |
| 5 | Handler dispatch > Position events 清單 | — | EN 無 diff，沿用 |
| 6 | Handler dispatch > Time events | C（輕） | 條件句重構為兩 bullet 整節重譯；新 EN 僅首句 `callback` 帶 code 格式，bullet 改 prose → 譯「回呼（callback）」 |
| 7 | Order events（intro＋轉移表） | C（就高） | intro 分號→句號（A）；`OrderFillVoided` 格從「Revise known fill; otherwise assert terminal」改「Correct known fill or assert terminal for unknown fill」（C：條件對象改變）→ 整表逐格複核＋欄寬重排，其餘 16 格語義不變沿用 |
| 8 | Common Python order event fields | A＋B | Every→Each、U+2011→ASCII（A，zh 無感）；新增 `causation_id` 列（B；譯文對齊 order_fill_voided.md 既有「導致此修正的來源事件或回報」句式）；刪「Override `on_order_event`」:::tip（上游直接刪除，見 §4） |
| 9 | Position events intro＋表 | A | reflow＋remains→stays 同義；zh 沿用（「維持開倉」） |
| 10 | PositionAdjusted 段 | C | 包入 `:::warning[PositionAdjusted never reaches a position handler]`（標題譯出，對齊 corpus admonition 慣例）＋語義擴充：「ExecutionEngine 會發布它，但 `on_position_event` 與任何特定處理器（handler）都不會收到」重譯 |
| 11 | From fill to position（intro＋mermaid 圖） | C | intro 改同位語並刪 "key"——譯文隨之刪「關鍵」；移除 zh 殘留 EN 引文 blockquote（新舊 EN 皆無此引文）；mermaid 圖 EN 無 diff |
| 12 | From fill to position > 步驟清單 | C | 五步標籤改名（Fill arrival／Order state／Position ID／Position lifecycle／Position flip）＋步驟 4 導語改「以下列三種方式之一」＋步驟 5 算例改寫（a sell of 15 against a long 10）——整段重譯，禁沿用舊句構 |
| 13 | Position event fields | A | 分號→句號（zh 同步拆兩句）；`realized_pnl` 列 U+2011→ASCII 無感；表其餘 EN 無 diff |
| 14 | Tracing orders to positions（code block） | — | EN 無 diff，沿用 |
| 15 | Account events | A | reflow＋via→through（zh「透過」無感），沿用 |
| 16 | Event handling（整節） | 刪除＋頁內搬移 | 節刪除：data actor 段移入 #3（照搬譯文）；「Strategy 透過特定回呼…或彙總的 `on_order_event()` 回呼接收委託（order）事件」總覽句為上游直接刪除（見 §4），譯文隨之移除 |
| 17 | Related guides | A | EN `execution.md`→`execution/`；zh 已指 `execution/index.md` 全路徑，無需改 |
| 18 | （zh 專屬）導讀／譯註 | — | 導讀補「僅在 strategy 運行期間派發＋data actor 不接收」、刪「事件處理」字樣；譯註更新：glossary 已登錄術語清單（fill correction／base-quote-cost currency／peak quantity／flip case）、上游搬移與刪除記錄、`callback` code/prose 分界 |

統計：A 5 節元件（#7 intro、#9、#13、#15、#17）＋#3/#8 的 A 元件；B 2 處（#3 運行期間段、#8 `causation_id`）；C 5 節（#6、#7 表、#10、#11、#12）；整節刪除＋頁內搬移 1 節（#16）。EN 全域 U+2011 連字符清理（client‑assigned／type‑specific／base‑currency／order‑only／Current‑cycle）不影響 zh（zh 原用 ASCII 括注形式）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#6 Time events**：① 兩 bullet 是互斥分支——「同名回呼存在→使用它」與「否則→`on_time_event`」，不可合併成條件附屬句（舊譯句構即附屬）；② 新 EN 只有首句的 `callback` 帶 code 格式，"If you omit the callback" 與 bullet 均為 prose——照舊全部保留英文 callback 會違反本頁譯註的 code/prose 分界；③ "delivered to" 譯「交付」而非「派發」，與本頁 dispatch（派發）用語保持區分。
- **#7 Order events 轉移表**：① `OrderFillVoided` 新語義把斷言終態的對象限定為**未知成交（fill）**（for unknown fill）——漏譯限定會把「否則斷言終態」的舊概括留在譯文；② 狀態名（`Initialized`、`PendingUpdate` 等）為 `OrderStatus` enum 值省略拼法，機械保留原文；"previous status" 維持既有譯名「先前狀態」；③ 表最長格換格後欄寬全部重排（CJK 顯示寬度對齊），避免單格溢出分隔線。
- **#10 PositionAdjusted**：① warning 標題的 "never" 是全否定——`on_position_event` 與**任何**特定處理器（handler）都收不到，譯「永遠不會送達」；② 新增語義「`ExecutionEngine` 會發布它」——事件**有**發布、只是不送達 handler，兩層不可混淆（舊譯「Strategy 不會透過…收到」缺發布層）；③ 「base-currency commissions」依 corpus 慣例譯「基準貨幣（base / quote / cost currency）手續費」（glossary 三詞組條目），不可只譯 base currency 字面。
- **#11/#12 因果鏈**：① 新 EN 刪 "key"——「關鍵環節」的「關鍵」須隨之刪除；② zh 原有「> This is the key link…」EN 引文 blockquote 在新舊 EN 皆不存在（上輪殘留），隨整節重譯移除；③ 步驟 5 算例語序反轉（舊 "long 10 filled sell 15" → 新 "a sell of 15 against a long 10"），譯為「多頭 10 部位（position）遭遇一筆 15 的賣出」，沿用舊譯「成交（fill）賣出 15」句構即錯。

## 3. 新術語待辦（glossary 未收；本頁首現已括注，禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| position flip（新標籤形態） | 部位（position）翻轉（position flip） | glossary 已收 flip case→翻轉情境；建議該條目補「position flip」同義形（上游本輪把步驟標籤從 Flip case 改為 Position flip） |
| causation_id | 導致此事件的來源事件或回報（若已知） | 欄位名機械保留原文，無需入表；譯文已對齊 order_fill_voided.md 同欄位句式 |

## 4. 待分流清單

**無**。EN 刪除內容兩處，均以 `git grep` 於 `55c0e82053` 全 docs/ 樹驗證非移往他頁：

- 「Override `on_order_event`…combine both approaches」tip：`git grep -n "combine both approaches" 55c0e82053 -- docs/` 零命中——上游直接刪除，譯文隨 #8 移除。
- #16 節首總覽句（specific callbacks such as `on_order_filled()`…）：與 tip 同批刪除；同節 data actor 段落為**頁內搬移**（移入 Handler dispatch），譯文原句照搬，非跨頁、不入待分流。

## 5. 未涵蓋變更

**零**。83+/85− diff 的每個 hunk 均已逐節處置（重譯／新譯／沿用不變義／刪除隨刪）；無略過、無「只改 hash」段。`causation_id` 列、「僅運行期間派發」段、warning admonition、步驟清單重構全數落地。

## 6. 驗證節錄（2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1820 link(s) all resolve`，exit=0（corpus 全綠；本頁未新增連結目標——actors.md 連結為頁內搬移，三個被他頁回連的錨點 `#common-python-order-event-fields`／`#position-event-fields`／`#from-fill-to-position-the-causal-chain` 對應標題皆保留）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings；本頁 0 findings 硬要求達成）。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有並行工單變更（非本工單所動）：`actors.md`、`architecture.md`、`options.md`、`orders/advanced.md`、`positions.md`、`rust.md`、`design_principles.md` 七檔修改＋五份 receipts。工作期間並行變更持續落地，收尾時另增：`concepts/backtesting/execution-flow.md`、`concepts/orders/index.md`、`developer_guide/testing.md` 修改、`ai-analysis/scripts/term_gate.py` 與 `test_term_gate.py` 修改、多份 receipts/consistency 報告。本工單僅改 `ai-analysis/docs-zh/concepts/events/index.md`（62 insertions／58 deletions）＋本 receipt。

gate 計數解讀：link_check 1820 links 較 positions receipt 末跑（1816）多 4——歸因＝並行頁（bt-execution-flow／dg-testing／orders-index）落地新增連結，本頁淨新增連結為零（僅頁內搬移）。term_gate 302 B-pairs 與 positions receipt 末跑一致，exit=0；惟 `term_gate.py` 腳本本體於工作期間被並行修改，本 receipt 數值以跑 gate 當時磁碟版本為準。

## 8. 模板反饋

無新反饋。positions receipt §8 建議的「刪句去處以 `git grep <片段> <ref> -- docs/` 一次判定」在本頁同樣一次解決（tip＋總覽句兩處零命中、data actor 段確認頁內搬移），做法已趨穩定。
