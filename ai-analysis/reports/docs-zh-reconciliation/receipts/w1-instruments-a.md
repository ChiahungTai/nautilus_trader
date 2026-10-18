# Receipt: W1 instruments 家族 A 批（9 頁）對帳

- 批次頁：`betting_instrument`、`binary_option`、`cfd`、`commodity`、`crypto_future`、`crypto_futures_spread`、`crypto_option`、`crypto_option_spread`、`crypto_perpetual`（皆 `ai-analysis/docs-zh/concepts/instruments/`）
- 對齊區間：`b3fab0b184..55c0e82053`（9 頁檔頭 baseline 一致——家族特性）
- EN blob @ `55c0e82053`（逐頁，檔頭已記錄）：

| 頁 | EN blob |
|---|---|
| betting_instrument | `06a67b1fb458d00903afdf1714d30d136dec5f36` |
| binary_option | `aedb10714d04c48b40cfb11cc03a278417d9f315` |
| cfd | `b1ecb0ed5691671fc2f7bce730835900f3822d54` |
| commodity | `6648fcc7b66e65b5ba44e25e2f33815ed887d830` |
| crypto_future | `0e666f74b794ab5adfca87c8cfa9db3740b9437d` |
| crypto_futures_spread | `e8efc2da4c1727708fd3df6001d253937a0803c7` |
| crypto_option | `aff25872c1a42d18a071dca318766afe72da5c43` |
| crypto_option_spread | `162520000ab620e77bdb2d992ab1da2afc620fa6` |
| crypto_perpetual | `a8dd80c1e5e5d24f9ba199fc53bfc62e8c5c592a` |

- 日期：2026-10-18

## 家族共通變更（9 頁同構）

| 變更 | 分類 | 處置 |
|---|---|---|
| 欄位表刪 `maker_fee`／`taker_fee` 兩列 | A | 逐頁機械刪除（EN 全家族移除——v2 費率改由手續費模型（fee model）歸屬） |
| 範例程式碼刪 fee 行（Rust builder／Python 建構子） | A | 機械刪除；Python 範例 trailing 費率行移除後不留空行 |
| 範例 import 清理 | A | 僅 `binary_option`／`crypto_futures_spread`／`crypto_option_spread` 三頁移除（`use rust_decimal_macros::dec;` 與 `from decimal import Decimal`——fee 為殘留唯一使用處）；其餘 6 頁 margin 仍用 dec!／Decimal，import 依 EN 保留 |
| `*Note: ...*` → `**Note**: ...`（句號分句） | A | zh 對應 `*註：…；…。*` → `**註**：…。……。`（分號改句號鏡像 EN） |
| Adapters 節 intro 改寫（多 adapter 頁） | A | `**Adapters that create or consume X instruments include**:` → 「**建立或消費 `X` 金融商品（instrument）的 adapter 包括**：」，bullets 不動。corpus 首例（本批建立譯形） |
| Adapters 節改敘述句（單 adapter 頁：betting／cfd／commodity） | B | 「`[Adapter](…) adapter 會為〈市場〉建立或消費 `X` 金融商品（instrument）。」bullet 摺入句中。corpus 首例（本批建立譯形） |

## 逐頁變更與分類統計

| 頁 | EN drift（+/-） | 頁特定變更 | A | B | C |
|---|---|---|---|---|---|
| betting_instrument | +3/−8 | （僅共通項） | 3 | 1 | 0 |
| binary_option | +7/−12 | 欄位表新增 `event_id` 列（B）；行為新增兩 bullet（C——含否定詞，從寧就高） | 5 | 1 | 1 |
| cfd | +5/−11 | 行為選型句整句重寫（C——條件＋型別選擇語義） | 4 | 1 | 1 |
| commodity | +5/−8 | 行為首條句點切分（逗號→句號，語義不變，A） | 3 | 1 | 0 |
| crypto_future | +9/−8 | 行為重構（C）：新「價格可為零或負，反向期貨除外」＋線性/反向/quanto 三 bullet 重組為「**結算風格**」bold 塊；Adapters BitMEX bullet 於 zh 原譯時即未譯入（現況＝EN 新狀態，無動作） | 3 | 0 | 1 |
| crypto_futures_spread | +4/−11 | 行為新 bullet（C——負值規則＋except 條件，從寧） | 5 | 0 | 1 |
| crypto_option | +3/−9 | 欄位表 `min_quantity` 預設 `1` → `None`（C——預設值） | 5 | 0 | 1 |
| crypto_option_spread | +4/−11 | 行為新 bullet（C——負值規則，無 except 子句） | 5 | 0 | 1 |
| crypto_perpetual | +12/−16 | 正文例 `XBTUSD.BITMEX` → `BTCUSD.BYBIT`（A）；行為重構（C）：結算風格 bold 塊＋成本貨幣（cost currency）bullet 升 bold 行；Adapters BitMEX bullet 同 crypto_future 已無 | 6 | 0 | 1 |

## C 類重譯要點（每節最易錯三件事）

- **binary_option `event_id` 行為兩 bullet**：①"That does not imply" 三連否定對象（共享擔保品／互斥的結果／相同的結算規則）缺一即錯；②"scoped to its venue" 是範圍限定（以其 venue 為限）非歸屬宣稱；③`event_id` 欄位名依機械規則保留原文。
- **cfd 選型句**：①新句為兩個指令（僅 CFD 用 `Cfd`／標的市場用對應現貨型別），舊譯「使用來源市場的型別」語義已不涵蓋，禁 hunk 貼補；②"cash instruments" 譯「現貨金融商品（instrument）」維持 B 詞括注；③"on the same underlying"＝同一標的（非「同一市場」）。
- **crypto_future 結算風格塊**：①"except for inverse futures" 例外子句不可掉；②typically 位置不對稱（線性＝typically **sets**、反向＝typically **settles**）需照 EN 抄；③塊結構為 bold 引言＋三 bullet，非普通 bullet 連排。
- **crypto_futures_spread／crypto_option_spread 負價格 bullet**：①futures 版有 "except for inverse spreads"、option 版沒有——兩頁禁止互相複製；②"non-positive prices"＝非正價格（含零），非「負價格」；③`RiskEngine` 型別名保留不譯。
- **crypto_option `min_quantity` 預設**：①僅改預設欄位 `1`→`None`；②說明欄文字不動；③表格其餘列（含同名 `max_quantity`）不動。
- **crypto_perpetual 行為重構**：①與 crypto_future 版的結算貨幣用詞不同（future=標的貨幣、perpetual=基準貨幣（base currency）——EN underlying vs base），禁跨頁複製；②成本貨幣（cost currency）內文照舊譯、僅 bullet 升級為 bold 行＋冒號；③正文例三個代號逐字核對（`ETHUSDT-PERP.BINANCE`／`BTCUSD.BYBIT`／`BTC-USD-SWAP.OKX`）。

## 家族指定檢查

### InstrumentClass 語彙對照（vs `instruments/index.md`）

9/9 一致：頁內用 EN Rust variant 名（`SportsBetting`／`BinaryOption`／`Cfd`／`Spot`／`Future`／`FuturesSpread`／`Option`／`OptionSpread`／`Swap`），index 型別表用 enum 成員值（`SPORTS_BETTING`／`BINARY_OPTION`／`CFD`／`SPOT`／`FUTURE`／`FUTURES_SPREAD`／`OPTION`／`OPTION_SPREAD`／`SWAP`），對應關係與 index.md:314「型別表的 `InstrumentClass` 欄為 enum 成員值」註記相符——corpus 既有雙形慣例，無漂移。

### BitMEX 引用隨 EN 刪除

- 唯一殘留＝crypto_perpetual 正文例 `XBTUSD.BITMEX`，已隨 EN 替換為 `BTCUSD.BYBIT`。
- crypto_future／crypto_perpetual Adapters 的 BitMEX bullet 在 zh 原譯時即未譯入（現況＝EN@`55c0e82053` 狀態）。
- 收尾機械檢查：`rg -i bitmex` 9 頁 0 命中。

## 新術語待辦

- 「結算風格（settlement style）」候選 C 詞：crypto_future／crypto_perpetual 兩頁 EN 新增 bold 塊用語，glossary 未收；本批自然化譯「結算風格」不括注，待 glossary session 評估收錄。
- 無新 B 詞引入（新增行僅用既有 B 詞：金融商品（instrument）／委託（order）／計價貨幣（quote currency）／基準貨幣（base currency）／成本貨幣（cost currency），皆已逐次括注）。

## 待分流清單

無——EN 區間內無內容移往他頁。

## 未涵蓋變更聲明

**未涵蓋變更＝零**（9 頁各自）：`git diff b3fab0b184..55c0e82053` 全部 hunk 皆已套入；diff 之外既譯內容未動（導讀／譯註屬 zh 自有層，不在 EN 鏡像範圍）。殘留機械檢查：9 頁 `rg` `maker_fee|taker_fee`、`-i bitmex`、`*註：`（舊格式）、`代表性 adapter 包括`（舊 intro）皆 0 命中；`from decimal import Decimal`／`rust_decimal_macros` 僅存於 EN 仍使用的 4 頁（betting Rust／cfd／crypto_option／crypto_perpetual）。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1979 link(s) all resolve` |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 0 | `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences` |

附註：兩 gate 為 corpus 全量、於 dirty working tree 上跑（見並行變更聲明）——計數（1979 links／330 pairs）含並行批次變更；本批 9 頁 0 findings（term_gate 全量 0 bare 即每頁 0）。對照 pilot receipt 時期 corpus 曾有 execution 兩頁 22 findings 預存紅燈，現已為其他波次清零。`--drift --en-ref` 依模板約定未跑（dirty tree fail-closed，commit 後由主 session 統一驗）。

## 並行變更聲明

本 session 開工時 `git status --porcelain` 乾淨；工作期間其他 session 寫入（非本批範圍、未觸碰）：

- `concepts/data/` 10 頁（bar、index_price_update、instrument_close、instrument_status、option_greeks、order_book_delta、order_book_deltas、order_book_depth、quote_tick、trade_tick）
- `concepts/events/` 16 頁（account_state、order_accepted、order_cancel_rejected、order_canceled、order_filled、order_initialized、order_modify_rejected、order_pending_cancel、order_pending_update、order_rejected、order_submitted、order_triggered、order_updated、position_changed、position_closed、position_opened）
- `concepts/instruments/` 家族 B 8 頁（currency_pair、equity、futures_contract、futures_spread、index_instrument、option_contract、option_spread、perpetual_contract）
- 新 receipts：`w1-events-c.md`、`w1-instruments-b.md`

gate 計數差異先歸因再解讀：如上，兩 gate 全綠，無紅燈歸因問題。

## 殘留

- Working tree 變更＝本批 9 目標頁＋本 receipt；未 commit（依約束）。暫存輸出 `.agent-tmp/w1a-en-diffs.txt`、`w1a-link-check.txt`、`w1a-term-gate.txt`（session 証據檔）。

## 模板反饋（多頁版）

- 家族同構批「共通項表＋逐頁差異表」比分頁重複記共通項省篇幅，建議多頁模板納入此結構。
- 欄位表 Markdown 對齊空格數各頁不一（如 `margin_maint` 後 4 或 5 空格），Edit 錨點需逐頁 `rg` 確認——本批因此 2 次重試，非實質風險。
