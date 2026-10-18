# Receipt: W1 data 家族對帳（10 頁一批）

- 波次：W1 data 家族（spawn 工單 2026-10-18）；模板＝per-page-workorder.md 多頁版
- 對齊區間：`2b5a5534e4..55c0e82053`（各頁檔頭原 baseline → EP EN source pin；與 pilot funding_rate_update 同區間形態）
- order_book_depth 為跨路徑搬移頁：diff 形態 `git diff 2b5a5534e4:docs/concepts/data/order_book_depth10.md 55c0e82053:docs/concepts/data/order_book_depth.md`（EN `3628bc9e9a` 改名）；已配 w0-mapping.md §4 消歧——W0 僅改檔名與 3 處 prose 型別名，內容對齊（可變深度語義）由本波次承接，完成後 hash 落地（EP 已決策 2 的「內容覆蓋後才寫 hash」條件至此滿足）。
- EN diff 統計與 wave-plan 底冊一致（bar 7/1、index_price_update 1/0、instrument_close 4/4、instrument_status 5/5、option_greeks 3/3、order_book_delta 19/19、order_book_deltas 12/11、quote_tick 7/5、trade_tick 7/7；depth 跨路徑 38/34 為 wave-plan 後新增列）。

## 逐頁分類與處置

| # | 頁 | EN diff | 分類 | 處置摘要 |
|---|---|---|---|---|
| 1 | bar.md | +7/−1 | A=1／B=1 | A：volume 欄位說明 EN 連字號正規化（tick‑volume→tick-volume，語義不變）——zh 語彙順勢對齊 data/index.md:80 成稿「成交量（或以 tick 數作為成交量代理）」（F1 裁定 volume=成交量）。B：新增 `:::warning[執行模擬的 bar 時間戳]` admonition——譯文沿用 bar-execution.md（W2b 成稿）同主題句式「對執行模擬而言，`ts_init` 必須代表 bar 區間的收盤…」，連結 `../../../../docs/concepts/backtesting/bar-execution.md#bar-timestamp-convention`（EN 錨點存在性核對：`## Bar timestamp convention`）。附帶：譯註「data 索引（尚未翻譯）」過時陳述改為實連結（data/index.md 已於 W2a 成稿）。 |
| 2 | index_price_update.md | +1/−0 | B=1 | 行為首條新增「Index prices are cached by instrument when received.」→「指數價格（index price）收到時會按金融商品（instrument）快取。」——與 pilot funding_rate_update 同款 EN 句（…cached by instrument when received）成稿句式一致，插入位置鏡像 EN 首條。 |
| 3 | instrument_close.md | +4/−4 | A=4 | EN U+2011 不斷行連字號→ASCII ×3（end-of-session 等）＋分號→句號 ×1（close price 句）——語義不變；zh 譯文單句本已涵蓋兩分句、正文無須改，blockquote EN 引句逐字更新（含分號→句號）。 |
| 4 | instrument_status.md | +5/−5 | A=5 | 連字號正規化 ×4（zh 正文無感、blockquote 逐字更新）＋code 變更 ×1：Python 範例 `from nautilus_trader.model.enums import MarketStatusAction` → `from nautilus_trader.model import MarketStatusAction`（逐字同步）；譯註 import 記述隨之更新（標注 EN @ 55c0e82053 已改頂層）。 |
| 5 | option_greeks.md | +3/−3 | A=3 | 連字號正規化 ×3（venue-provided ×2、delta-based）——zh 正文無感、blockquote 逐字更新。 |
| 6 | order_book_delta.md | +19/−19 | A=8／C=2 | A：連字號 ×5、Nautilus→NautilusTrader 全稱化 ×1、Python import 頂層化（5 行深層→`nautilus_trader.model`）。C-1「BookOrder 欄位」節（混合 A+C 就高處理，整節對照新 EN 重譯）：`side` 型別 `OrderSide`→`Option<OrderSide>`／Python `OrderSide \| None`；null/default 句 `NO_ORDER_SIDE`→`None` 語義。C-2「行為」clear delta bullet：建構指引由「Rust 提供 clear(...)；Python 使用者自行以 BookAction.CLEAR 組合」改為「Rust 用 `OrderBookDelta::clear(...)` 或 Python 用 `OrderBookDelta.clear(...)` 建構」。附帶：導讀 `OrderBookDepth10`→`OrderBookDepth`（W0 改名同步）；譯註 import 記述＋「尚未翻譯」過時陳述更新（改連 `index.md#delta-flags-and-event-boundaries`）。 |
| 7 | order_book_deltas.md | +12/−11 | A=8／B=1 | A：連字號 ×2（zh 無感）、Every→Each（zh「每筆」無感）、Python import 頂層化 ×6。B：F_LAST bullet 增補「See [Delta flags and event boundaries]」連結句——譯文沿同群 order_book_delta 成稿句式。譯註 import 記述更新。 |
| 8 | quote_tick.md | +7/−5 | A=4／C=1 | A：正文兩句合併為冒號句（語義不變，zh 重構為單句冒號＋blockquote 更新為新 EN 句）、Related guides `OrderBookDepth10`→`OrderBookDepth`＋fixed-depth→variable-depth（zh「固定深度快照」→「可變深度快照（depth snapshot）」）、連字號 ×2。C「行為」節：`extract_price(PriceType.BID \| ASK \| MID)` 舊 bullet 改寫為兩條——`extract_price(...)` 回傳 BID/ASK/MID 價格＋`extract_size(...)` 回傳對應數量＋其他價格型別視為錯誤；`MID` 結果多一位精度、上限 `FIXED_PRECISION`。附帶：導讀括位 `OrderBookDepth10`（固定十檔快照）→`OrderBookDepth`（快照型）（見 term_gate 修復註記）。 |
| 9 | trade_tick.md | +7/−7 | A=7 | 連字號 ×4（trade_id 欄位、BUYER/SELLER 句、Related guides ×2——zh 多無感）＋分號→句號（zh 單句涵蓋無須改）＋Python import 頂層化 ×1（AggressorSide）。成交量（volume 欄位）與成交（fill）譯名既有用法與 F1 裁定一致，未動。 |
| 10 | order_book_depth.md | 跨路徑 +38/−34 | C=整頁 | W0 改名後的內容對齊（可變深度語義）：標題/導讀/正文由「固定 10 買 10 賣」重寫為「買賣兩側檔位數量可變」（glossary B 詞「可變深度快照（depth snapshot）」首現括注；正文沿用 B 詞「深度快照（depth snapshot）」）。欄位表：`[BookOrder; 10]`→`SmallVec<[BookOrder; 10]>`、`[u32; 10]`→`SmallVec<[u32; 10]>`、bids/asks 說明改「依 book 順序排列的買／賣方檔位」。行為節重寫：變動長度兩側＋每筆委託（order）各對應一個筆數＋兩側長度可異；空側空序列＋inline 容量十＋按需配置；不可互換 bullet 保留。新增「**Legacy 相容性**」節（`OrderBookDepth10` 型別名已移除、`order_book_depth10` 目錄仍遷移、Arrow schema 舊名仍轉碼、C FFI 與 SBE 固定深度編碼要求每側十檔）。Rust/Python 範例逐字同步（`vec!`、`range(3)`/`range(2)`、`len(bids)`；Python import 非 Alphabetical 序照原文保留）。檔頭 hash 落地＋blob；W0 註記行「內容對齊屬後續波次」改「已於 W1 對齊」。譯註重寫（SmallVec inline 容量 vs 固定陣列語義、Legacy 相容面、不可互換沿用並更新為可變深度語境）。 |

分類統計（EN hunk 歸類）：A=44 / B=3 / C=4（節級；depth 整頁計 1 個 C 節單元＝全頁）。

## C 類重譯要點（各節最易錯三件事）

- **order_book_delta「BookOrder 欄位」**：① `side` 可空是「欄位型別本身 `Option<OrderSide>`／`OrderSide | None`」，非「可選欄位」；② null/default 句主詞改換——「邊為 `None`、價格與數量為零、order ID 為零」，不可殘留 `NO_ORDER_SIDE`（EN 已刪該常數）；③ 表格內 `OrderSide \| None` 需管線跳脫。
- **order_book_delta「行為」clear bullet**：① 語態改為兩語言對稱的「用 `clear(...)` 建構」；② Python 形為方法 `OrderBookDelta.clear(...)`；③ 舊譯的 `BookAction.CLEAR`＋null book order 細節 EN 已刪，不可保留。
- **quote_tick「行為」**：① 「Any other price type is an error」是錯誤宣示，不可弱化為「不建議／不支援」；② 「one extra digit of precision」＝多一位精度、capped at `FIXED_PRECISION`＝精度上限；③ 舊 bullet 的引數列舉 `PriceType.BID | ASK | MID` 已改為 `(...)`，舊譯形式必須移除。
- **order_book_depth 整頁**：① `SmallVec<[BookOrder; 10]>` 的 `10` 是 inline 容量而非固定長度（最易錯——與舊 `[BookOrder; 10]` 語義相反）；② 「Each side requires one count per order」＝每筆委託對應一個 count、且兩側長度可以不同；③ Legacy 節「type name is gone」＝型別名不存在，目錄名與 schema 舊名僅為讀入相容入口（遷移＋轉碼持續），不可譯成「名稱棄用但型別仍在」。

## 新術語待辦（禁自改 glossary——交主 session 裁定）

- 「轉碼（transcode）」（Arrow 檔案編碼轉換語境；本頁首現括注）——corpus 首用，候選 C 詞或 B 詞。
- 「inline 容量」（SmallVec/Rust 語境，本頁以 A 類生態詞保留 inline 原文處理）——候選自然化條目。
- 其餘零新增：「可變深度快照（depth snapshot）」「成交量」「成交（fill）」均為 glossary 既有（B 表 variable-depth snapshot／C 表 volume 詞對／B 表 fill）。

## 待分流清單

無——diff 區間內無 EN 內容移往他頁（quote_tick 的 Related guides 連結目標更名屬路徑同步，非內容搬移）。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：各頁 `git diff 2b5a5534e4..55c0e82053 -- <en>` 產生的每個 hunk 均已分類並處置（上表）；hunk 外 EN 內容零變更、對應既有譯文未動。EN 區間內的全 corpus 變更（其他頁）不屬本工單範圍。

## 檔頭更新（10 頁）

- `最後對齊` 全數 `2b5a5534e4` → `55c0e82053`，同行附加 `EN blob: <sha>`（採 custom_data.md committed 先例的單行格式）。
- blob 對照（`git rev-parse 55c0e82053:docs/concepts/data/<頁>.md`）：bar `c2715c6e…`、index_price_update `33de094e…`、instrument_close `1abb8cd1…`、instrument_status `5078558d…`、option_greeks `bb539752…`、order_book_delta `76369ee7…`、order_book_deltas `d1bc6681…`、order_book_depth `bd756ea6…`、quote_tick `65d47ce2…`、trade_tick `9652500f…`（全碼已寫入各頁檔頭）。
- depth 頁 W0 註記行同步改寫（「內容對齊屬後續波次」→「已於 W1 對齊 55c0e82053」），保留 w0-mapping.md provenance 連結。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1979 link(s) all resolve` |
| term_gate（corpus 全量） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |

- 首輪 term_gate `exit=1`：2 筆 findings 皆在本批 quote_tick.md 導讀（括位互補語「（可變深度快照）」構成 B 詞裸用）——修正為「（快照型）」（沿 order_book_delta 導讀同形）後重跑全綠；兩輪輸出存 `.agent-tmp/w1-data-term-gate{,2}.txt`。
- 首輪即綠：link_check（1979 links；pilot 時點 1659 → 增量來自其後 W2a/W2b 已提交頁與本批新連結）。
- 🔴 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。
- 殘留機械檢查：`rg 'OrderBookDepth10|NO_ORDER_SIDE|DEPTH10_LEN|order_book_depth10\.md|固定十檔|恰好 10|十檔'` 於 10 頁——命中僅 depth 頁 4 行（W0 provenance 註記、Legacy 相容節譯文、譯註歷史對照），`NO_ORDER_SIDE`／`DEPTH10_LEN`／`固定十檔` 命中＝0。

## 併行變更聲明

工作期間 working tree 另有兩批併行 W1 worker 的未提交變更（非本工單產物、無檔案重疊）：`concepts/events/` 12 頁＋`concepts/instruments/` 16 頁＋receipts `w1-events-c.md`／`w1-instruments-b.md`（untracked）。上述 gate 計數（1979 links／330 pairs）為含併行變更的合併 working tree 狀態下量測——全綠，無歸因爭議；本批自身的 10 頁 diff 統計＝97 insertions／84 deletions。

## 模板反饋

- 多頁一批共用 receipt 可行；A 類大宗（U+2011 連字號正規化 ×~20）實務上零譯文影響，只在 blockquote EN 引句逐字同步——建議模板「A 機械」子類細分「zh 無感（僅 blockquote/code 同步）」與「zh 需同步」兩種，收據統計更誠實。
- 括位互補語（導讀 `[X](link)（描述）`）放 B 詞會被 term_gate 打為裸用（本次 quote_tick 實證）——已收录于本 receipt；建議後續工單派工注記提醒（描述位避免放 B 詞，或加內層括注）。
