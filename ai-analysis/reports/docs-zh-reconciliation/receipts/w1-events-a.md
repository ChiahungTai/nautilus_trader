# Receipt：W1 events 家族 A 批（6 頁）

> 工單：docs-zh W1 對帳——events 家族 A（6 頁一批）· 2026-10-18
> 對照組：`docs/concepts/events/<頁>.md` @ `b3fab0b184` → `55c0e82053`（`git diff b3fab0b184..55c0e82053`；EN ref 依 corpus 慣例＝67 頁主流「最後對齊」值，與 pilot 模板值一致）
> 語彙對照組：order_fill_voided.md（已對齊 55c0e82053 成稿）＋order_updated.md（工作期間由並行工單對齊至 55c0e82053，含契約／毛額節——「以 `FILLED` 結案」句式為本批「重新結案（re-close）」譯法依據）

## 1. 逐頁分類統計

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。
各頁檔頭均已寫入：`最後對齊 55c0e82053`＋`EN blob: <git rev-parse 55c0e82053:<en>>`。

| # | 頁 | EN drift | A | B | C | 內容變更摘要 |
|---|---|---|---|---|---|---|
| 1 | order_accepted | 4+/5- | 1 | 0 | 1 | 正文首段重譯（records＋acknowledgement 摺入主句）；欄位表 U+2011→ASCII |
| 2 | order_cancel_rejected | 3+/4- | 1 | 0 | 1 | 正文首段重譯（command→request）；欄位表 U+2011→ASCII |
| 3 | order_canceled | 18+/9- | 1 | 4 | 2 | 首段重譯（終態語義＋對帳來源句）；轉移清單擴增；re-close 段（B）；欄位表 reason 新列＋reconciliation 說明改寫；相關指南＋1 連結 |
| 4 | order_denied | 11+/8- | 0 | 2 | 2 | 首段重譯（records＋execution pipeline）；四類否決主體段（B）；reason 欄位說明改寫（標準化原因碼＋診斷後綴）；相關指南改寫＋1 新連結 |
| 5 | order_expired | 10+/1- | 1 | 1 | 0 | 到期後成交段全新翻譯（B；C 級警覺密度高，對齊 orders/index 既有同源用語）；欄位表 U+2011→ASCII |
| 6 | order_initialized | 2+/2- | 2 | 0 | 0 | 全 A（reduce_only／activation_price 兩列 U+2011→ASCII，zh 譯文無感）；僅檔頭更新 |

未涵蓋變更＝零：各頁所有 diff hunk 均已處置（分類見上；無「待分流」殘段——本批非搬移頁，w0-mapping 消歧不適用）。

## 2. C 類清單與重譯要點

### order_accepted 正文首段
- 最易錯三件事：①「It fires when」觸發條件句被摺入主句——譯為「記錄…的確認（acknowledgement）」，不可保留舊「在…時觸發」句式；② acknowledgement 對象是「已收到且有效」的整個命題，非「委託（order）已被接受」的舊語義；③ FIX `NEW` OrdStatus 逐字保留。

### order_cancel_rejected 正文首段
- 最易錯三件事：① EN 把 `CancelOrder` 指稱從 command 改為 request——照新 EN 譯「請求」，並加譯註防止與 `CancelOrder` 命令型別混淆；② 「It fires when the venue rejects a cancel request」句已刪，條件語意併入「記錄…的駁回（rejection）」；③ 駁回（rejection）＝venue 端語境，維持 glossary 二分。

### order_canceled 正文首段＋欄位表
- 最易錯三件事：① 定義改為「進入終態 `CANCELED`」——不再是「一次已確認的取消」（confirmed cancellation 舊語義已棄）；② reconciliation 欄位新增否定句「這不代表 venue 已確認」——與 policies 頁「本地終態不是 venue 確認」警示同源，否定詞不可弱化；③ 「venue 回報或本地逾時或失蹤委託（order）政策」三個對帳來源不可混譯（回報≠政策路徑）。

### order_denied 正文首段＋欄位表＋相關指南
- 最易錯三件事：① 舊譯「`ExecutionEngine` 會將它套用」改為「執行管線」（EN 由 `ExecutionEngine` 改為 execution pipeline，主語變更須跟隨）；② reason 欄位由自由描述改為「標準化原因碼＋選用診斷後綴」的契約語義；③ 相關指南 Execution 連結描述由「拒絕原因」改為「交易前管線」，且 denied 原因另立一條連結——兩條描述不可互相吞併。

## 3. B 類（新增段落）翻譯對照源

| 段落 | 對照源 |
|---|---|
| order_canceled 轉移擴增（`INITIALIZED`…`PARTIALLY_FILLED` 七狀態） | EN 逐字核對（狀態代碼清單順序不變）；外部/恢復路徑語境對應 orders/index「完整的轉換集合」段 |
| order_canceled re-close 段 | order_updated 成稿「以 `FILLED` 結案」句式 →「重新結案（re-close）」；Rust 側 `CancelAction::RecloseAfterFill`／`should_reclose_after_fill`（crates/adapters/betfair/src/execution.rs:1178、crates/model/src/orders/mod.rs:901）佐證語義 |
| order_denied 四類否決主體 | execution/index.md「風控引擎（risk engine）與執行引擎（execution engine）發出的本地拒絕（denial）」既有用語 |
| order_expired 到期後成交段 | orders/index.md（zh :143-152）同源段落逐句對齊；EN 多出 "and publishes" →「記錄並發布」 |

## 4. 新術語合併待辦（glossary 未收；禁自改，移交主 session）

1. **re-close → 重新結案（re-close）**——order_canceled 首用（EN docs 全 corpus 僅此頁）；譯法與 order_updated「結案（close）」句式同族；Rust 對應 `RecloseAfterFill`。建議 B 表收錄。
2. **diagnostic suffix → 診斷後綴**——order_denied reason 欄位；execution/index.md:333 既有同語（並行先例），本批第二用。建議 B 表或 C 表收錄。
3. **pre-trade pipeline → 交易前管線**——order_denied 相關指南；corpus 既有「交易前風控」（live.md 等）與「執行管線」（execution pipeline）兩族，本組合詞首用。建議 C 表自然化收錄。
4. 評估後不列入：**失蹤委託（order）政策**（missing-order policy）＝policies 頁既有「失蹤委託（order）」＋「政策」的鋪陳組合，非新詞對；**外部與恢復路徑**（External and recovery paths）同理（描述性）。

毛額（gross）／雙重扣減：本批 6 頁 EN drift 未出現（僅 order_updated/order_fill_voided 語境），無動作。

## 5. 每頁驗證確認

- 6 頁檔頭均已寫入 `最後對齊 55c0e82053`＋EN blob（值見 §1 對應 git rev-parse，已逐頁核對）。
- 數字／狀態代碼／API 名逐字核對：order_canceled 七狀態轉移清單、`OrderExpired` 條件句（`EXPIRED`／`FILLED`）、`reason`／`reconciliation` 欄位語義、FIX `NEW` OrdStatus——與 EN @55c0e82053 一致。
- 新增連結 2 條：order_canceled→`docs/concepts/execution/policies.md#terminal-reconciliation-provenance`（EN 頁 h3 標題存在，:256）；order_denied→`docs/concepts/execution/index.md#order-denied-reasons`（corpus 既有連結目標）。link_check 全綠（1982 links）。
- 譯註更新：order_cancel_rejected＋1（command→request）、order_canceled＋2（re-close 譯法、reason/合成路徑對照）、order_denied 改寫 1（對齊標準化代碼格式）、order_expired＋1（orders/index 同源對照）；order_initialized/order_accepted 譯註不變（語義仍成立）。

## 6. 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check（本批收尾） | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1982 link(s) all resolve` |
| term_gate（本批收尾，receipt 落盤前） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |

- 本批 0 findings（硬要求達成）：term_gate 輸出以 6 頁名 rg 過濾＝0 匹配（`.agent-tmp/w1a-term-final2.txt`）。
- baseline 對照：編輯前 term_gate 曾有 4 筆 findings（quote_tick ×2、order_updated ×2）——全屬並行工單 in-flight 狀態，非本批頁面；收尾終跑時並行工單已修畢，corpus 全綠。
- link 計數 1980（baseline）→1982（收尾）＝本批新增 2 連結，與 §5 清單一致。
- 未跑 `--drift --en-ref`（依模板：dirty tree fail-closed，commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作期間 working tree 另有 39 個 docs-zh 檔案被並行工單修改（concepts/data/ 9 頁、concepts/events/ 14 頁——含 order_updated.md 對齊至 55c0e82053、concepts/instruments/ 14 頁等），皆非本工單所動。gate 計數解讀：link_check 1982 含並行頁連結（全綠，無歸因問題）；term_gate baseline 4 筆 findings 位於並行 in-flight 檔案、收尾時已歸零，本批貢獻恆為 0。本工單變更＝本批 6 頁＋本 receipt，未 commit（依約束）。

## 8. 模板反饋（供派工者參考）

1. 工單「家族特性」稱結構為「導讀/Contract/Fields/Example/Related guides」——實查本批 6 頁 EN 均無 Contract 節（Contract 僅 order_updated/order_fill_voided 有）；「Contract 條件句」實際落點為正文與欄位表內的條件句。不影響執行，建議後續工單措辭修正。
2. 工單未明示 EN ref（只給 base `b3fab0b184`）——本批以 corpus 慣例推定 55c0e82053（67 頁主流值＋events-index/order-fill-voided receipt 先例）；若後續波次 EN ref 前進，建議工單明示以免推定歧義。
3. 多頁一批＋批次收尾跑一次 gate 可行且高效；唯並行工單同時在場時，gate 歸因須靠「編輯前 baseline＋頁名 rg 過濾」雙重確認（本批實作）。
