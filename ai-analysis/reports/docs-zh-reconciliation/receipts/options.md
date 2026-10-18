# options.md 對帳 receipt（W2a 尾批 A）

- 目標頁：`ai-analysis/docs-zh/concepts/options.md`（EN `docs/concepts/options.md`）
- 對齊基準：`a369dfd5b2` → `55c0e82053`（EN blob `cd0ea0659367284af37b98ca2dfb43994650bfd1`）
- drift：160+/86−（與工單標註一致）；工單已知訊號（:116 一帶「遠期價格（forward price）」×2）已隨整節重譯消除

## 逐節分類→處置表

| # | 節／hunk | 分類 | 處置 |
| --- | --- | --- | --- |
| 1 | 正文首段（「first-class support」刪除、列舉改寫） | C | 整段重譯 |
| 2 | 金融商品（instrument）型別表＋metadata bullets（non-breaking hyphen、斷行、標點） | A | 保留（語義不變） |
| 3 | 「選擇權識別碼／系列參考」（全新節） | B | 新譯 |
| 4 | 「選擇權識別碼／計算契約 ID」（全新節：CME Globex、OSI、:::info） | B | 新譯 |
| 5 | 「選擇權篩選型別」（全新節：OptionSideFilter、StrikeSearchProfile） | B | 新譯 |
| 6 | ClientId import（`model.identifiers` → `model` 頂層） | A | 套用（含譯註同步移除） |
| 7 | 選擇權鏈訂閱 intro（斷行重排、冒號→句號） | A | 保留 |
| 8 | 履約價（strike）範圍篩選（dynamic ranges＋reference price＋後備行為改 bullets） | C | 整節重譯（含 :116 已知訊號） |
| 9 | 快照 vs. 原始模式（新增「拒絕 `snapshot_interval_ms=0`」句） | B | 補譯 |
| 10 | 回測 `BacktestDataConfig`（`data_type=NautilusDataType.*`） | A | 套用 |
| 11 | BBO join 段（斷行、分號→句號） | A | 保留 |
| 12 | mermaid `ATM -- "reference price" --> AGG` | A | 套用 |
| 13 | DataEngine 元件（重構為三 bullet＋reference price） | C | 整節重譯 |
| 14 | OptionChainManager 元件（模式說明移為 bullets、啟動句前移） | C | 整節重譯 |
| 15 | OptionChainAggregator（bold keep-latest、分段） | A | 套用格式 |
| 16 | AtmTracker（刪「該到期日的 venue 端遠期價格」括號註解、改 reference price） | C | 重譯 |
| 17 | 啟動程序與再平衡（範圍擴及 `Delta`；deferred 路徑整組改寫） | C | 整節重譯 |
| 18 | OptionGreeks 表（rho 措辭「with zero as the default」、連字號） | A | 保留（語義等價） |
| 19 | adapter 支援表（新增 Derive／Interactive Brokers；OKX 選擇權鏈 `-`→`Yes`；刪 currently） | C | 整節重譯 |
| 20 | 相關指南 | — | EN 無變更 |

統計：A=8｜B=4｜C=7｜無變更=1（共 19 個處置單位）。

## C 類重譯要點

1. **正文首段**：①「first-class support」已自 EN 刪除，殘留「第一級支援」即錯；② 四項能力列舉（型別／greeks 串流／鏈彙總／本地 BS 計算器）逐項對應不可增刪；③ 主詞承接（It provides = Nautilus）。
2. **履約價範圍篩選**：①「ATM-based variants」→「dynamic strike ranges」，範圍語義擴及 `Delta`，不可沿用「以 ATM 為基準的變體」；② 兩處 forward price → venue reference price（`OptionGreeks.underlying_price` 內）與 HTTP 參考價格（為系列取得），殘留「遠期價格」即錯；③ 後備行為由連續段落改三 bullet，時序條件（ATM 已知之前／之後／切換前）不可譯成因果。
3. **DataEngine**：① 三 bullet 職責（訂閱／計時器觸發／清理）不可互換；②「requests a series reference price」為單數請求（舊譯複數「遠期價格」語境已不存在）；③ 清理（teardown）括注沿用 corpus 慣例。
4. **OptionChainManager**：① EN 將啟動程序句前移、模式說明降為 bullets，順序依 EN；② `publish_slice()` 的兩種觸發（計時器回呼 vs 每筆更新立即）不可互換；③「第一個 ATM 價格」是啟動條件非時間副詞。
5. **AtmTracker**：① 舊括號註解「該到期日的 venue 端遠期價格」已刪，保留即錯；②「HTTP reference price for the option series」是為該系列取得，非泛稱 HTTP 回應；③「reactively」響應式推導語義不變。
6. **啟動程序與再平衡**：① deferred 觸發條件整組改寫——無相符客戶端／無快取選擇權商品／客戶端回報無參考價格／請求失敗／30 秒逾時（舊譯「回應中找不到相符遠期價格」單一條件已不存在）；②「cached sample option」樣本 greeks 訂閱是新增的啟動來源，結尾「成為活躍集合一部分或被釋放」是新語義；③ EN deferred 清單第三項標號誤植「1.」（markdown 渲染自動重編號），譯文逕用 1／2／3，渲染等價——已記譯註。
7. **adapter 表**：① Derive、Interactive Brokers 兩新列；② OKX 選擇權鏈由不支援改支援（`-`→`Yes`），逐格核對；③「currently」已刪，譯文不可保留「目前」。

## 跨頁語彙對照（工單要求）

- **reference price 收斂**：EN 全頁「forward price」→「reference price」。本頁 EN 用語為通用 short form，譯文採 corpus 既有自然化「參考價格」（data/index.md、data/mark_price_update.md、developer_guide/spec_data_testing.md 先例），不加括注；「選擇權鏈參考價格（option-chain reference price）」完整詞對（glossary B）保留給 EN 使用完整詞的場合（event_sourcing 頁成稿）。舊詞全頁清零（見驗證節）。
- **rho／係數語彙**：與 greeks.md 對照一致——rho 兩頁皆保留英文（greeks.md `rho` 欄、「venue 回報」句式同構），全 corpus 未使用「係數」譯法；本頁 delta／gamma 欄位描述（「對每單位標的的變化率」）與 greeks.md 語彙相容。

## 新術語待辦

| 詞 | 處理 | 建議 |
| --- | --- | --- |
| 根代碼（root） | 首現括注（symbology 語境） | 建議收錄 glossary |
| 價外翼（wing） | 首現括注（`OptionSideFilter` 語境） | 建議收錄 glossary |
| 網格原點（grid origin） | 首現括注（`StrikeSearchProfile` 語境） | 低頻，可暫不收 |
| 參考價格 | 自然化，不括注 | 非 corpus 新詞（data/ 群先例），無待辦 |
| 遠期價格（forward price） | 本頁停用 | corpus 正文已 0 使用（僅兩頁譯註記述收斂事實）；建議 glossary 裁決詞條去留 |

## 待分流清單

無（EN 無內容移往他頁）。

## 未涵蓋變更

零（19 個 hunk 單位全數處置；`git diff a369dfd5b2..55c0e82053` 逐 hunk 對帳完畢）。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1817 link(s) all resolve`
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 1：10 findings 全位於 `developer_guide/design_principles.md`（並行工單對象，非本頁）；輸出中 `options.md` 0 hit——本頁 0 findings（硬要求達成）
- 殘留檢查：`rg "forward price|遠期價格|forward_price|ForwardPrice" ai-analysis/docs-zh/concepts/options.md` → 僅譯註 1 行（記述收斂事實，合規括注形式「遠期價格（forward price）」）；正文 0 hit
- code block 逐字比對：9/9 個 python code blocks 與 EN 完全一致（script 比對 IDENTICAL）
- 數字核對：`2026-03-20`、30 秒逾時、2026-06-29、`0.25/0.05`、`0.10`、`5/5`、`1000ms`、費率 `0.0003/0.0003/0.0002/0.0005` 全數與 EN 逐字一致

## 並行變更聲明

工作期間 working tree 同時存在其他工單的未提交變更：`concepts/actors.md`、`concepts/positions.md`、`concepts/rust.md`、`developer_guide/design_principles.md`（141 行變更）與 `receipts/rust-concepts.md`（新檔）。term_gate 的 10 個 findings 全部位於 `design_principles.md`，歸因該並行工單（本工單僅修改 `options.md` 與本 receipt）；link_check 於此狀態下仍全綠。
