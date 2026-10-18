# Receipt：backtesting/data-and-venues.md（W2b）

- 目標頁：`ai-analysis/docs-zh/concepts/backtesting/data-and-venues.md`（EN：`docs/concepts/backtesting/data-and-venues.md`）
- 對齊範圍：`77ca77bd8d` → `55c0e82053`（EN blob `358c28d4b2716ad7374524fc79867065ece8bfbb`）
- diff 形態：同路徑 git diff，5 個 hunk（非搬移頁，無跨路徑假象）

## 逐節分類→處置表

| EN 位置 | 分類 | 內容 | 處置 |
| --- | --- | --- | --- |
| Data 節開頭段（:9-11） | A | re-wrap＋逗號→句號（"bars, but even"→"bars. But even"），語義不變 | 譯文不變（原譯語義已涵蓋） |
| Choosing data 段（:41-43） | A | "easier to obtain"→"easier to get"＋re-wrap，語義不變 | 譯文不變（「更容易取得」仍準確） |
| Venues 節（:53-59 開頭句） | C | "you must specify … from the following options"→祈使 "specify …"，語氣與限定詞刪除 | 整節重譯（見下） |
| Venues 節（:61-69 忽略段落） | C | 單段→三點列示（忽略 book/價格更新／時鐘前進／strategy 照收）；分號→句號 | 整節重譯 |
| Venues 節（:78 表格列） | C | `OrderBookDepth10`→`OrderBookDepth`（API 改名，commit 3628bc9e9a） | 表列名同步改 |
| Venues 節（:80-81 note） | C | `:::note` 提示塊→普通段落＋**cannot generate higher granularity data** 粗體；刪 "specified" | 整節重譯 |
| Venues 節（:83, 89 warning） | C | 兩個 `:::warning` 加標題（L2 and L3 book data／L1 ignores order book deltas） | 沿 corpus 先例譯中文標題 |

🔴 節級就高認定：Venues 節內混合 A（分號→句號）＋C（API 改名、note→段落、must 刪除），
整節按 C 對照新 EN 全節重譯，禁 hunk 貼補。

## C 類重譯要點（Venues 節最易錯三件事）

1. **API 改名漏改**：表格列 `OrderBookDepth10`→`OrderBookDepth` 與 W0 改名及 order_book.md、
   strategies.md 現行譯文對齊；漏改會使本頁成為 corpus 内最後一個舊名頁（他頁 `OrderBookDepth10`
   殘留屬各自頁工單，見「新術語待辦」後註記）。
2. **否定粗體範圍**：note→正文段落後否定升級為粗體，粗體涵蓋 "cannot generate higher granularity
   data"（譯「**無法從…生成更高粒度的資料**」），"(L2 or L3)" 括注留在粗體外；同句 "specified"
   已刪，譯文須同步去掉「指定的」。
3. **語氣與結構**：開頭句 must＋from the following options 已刪（譯文改祈使、去「必須從以下選項」）；
   「不適用資料」段拆三點列示，「忽略」須限定在 book 與價格更新（否則與譯註第一條「不是資料被
   整體丟棄」矛盾）；warning 標題沿 corpus `:::warning[中文標題]` 先例（architecture.md、live.md 等）。

## F1「成交量」複查（spawn 指定）

`rg "成交（fill）量" ai-analysis/docs-zh/` → 無匹配（exit 1）；本頁 :49 已作「固定區間內聚合的
價格與成交量」，與 glossary:488（volume＝成交量，codex F1 裁定 2026-10-18）一致——無需修改。

## 新術語待辦

零。本頁無 glossary 未收新詞（`book_type` 為 config 鍵依機械規則保留；`OrderBookDepth` 為型別名）。
註：corpus 他頁仍有 `OrderBookDepth10` 殘留（data/index.md:851、order_book_depth.md 程式碼範例、
quote_tick/order_book_delta.md 導讀連結文字），屬各頁對帳工單範圍，本工單不動。

## 待分流清單

無——EN 內容無移往他頁者。

## 未涵蓋變更

零——`git diff 77ca77bd8d..55c0e82053 -- <en>` 全部 hunk 均已列入處置表。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：
  `[OK] link_check: 1835 link(s) all resolve`
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 0：
  `[OK] term_gate: 324 strict B-pairs, 0 bare occurrences`（corpus 全綠 ⇒ 本頁 0 findings 硬要求達成）
- 殘留檢查：`rg -n "OrderBookDepth10" <本頁>` → 無匹配（exit 1）

## 並行變更聲明

工作期間 `git status --porcelain` 僅見本頁 M（＋本 receipt 新建）；無其他檔案被改，gate 計數
（1835 links／324 B-pairs）無並行變更干擾。

## 模板反饋

無——F1「若仍在則順手修」條件式運作正常（corpus 全域 rg 一次確認），流程無阻礙。
