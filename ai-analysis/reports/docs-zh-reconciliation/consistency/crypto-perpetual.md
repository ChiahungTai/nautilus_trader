# consistency 六維單檔檢查：concepts/instruments/crypto_perpetual.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/crypto_perpetual.md` | **評分**: 89/100

檢查基準：全文完整讀取（161 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/crypto_perpetual.md`（148 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+12/−16，與 wave-plan 底冊一致）逐 hunk 核對——費率兩列與範例費率行刪除、BitMEX bullet 刪除、`*Note:*`→`**Note**:`、adapters 導語改寫全數在 diff 中確認；W1 instruments-A 批 receipt 家族共通變更表逐項複核；欄位表 24 列逐 cell 程式比對；code block 逐位元組 diff；殘留掃描（U+2011/fee/BitMEX）rg 機械執行；instruments 家族 17 頁對帳頁費率殘留＋v2 費率譯註覆蓋掃描；跨頁對照 currency_pair.md（lot_size 型別差異）與 instruments/index.md。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `a8dd80c1e5e5d24f9ba199fc53bfc62e8c5c592a`：`git hash-object docs/concepts/instruments/crypto_perpetual.md` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔乾淨零 drift。
- code block：2/2（rust×1、python×1）與 EN **逐位元組相同**（程式 diff identical=True）——含 Python 範例 8 行 v2 頂層 `nautilus_trader.model` import 逐序同 EN（import 頂層化家族模式落地）。
- 殘留掃描：`maker_fee`/`taker_fee` 0 命中（欄位表＋兩範例）；BitMEX 0 命中（EN 本輪自 adapters 清單刪除 BitMEX bullet，ZH 鏡像）；U+2011/NBSP/零寬 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 16 條）；`term_gate.py` 330 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt 家族共通變更複核）

| # | 家族模式 | 判定 | 獨立證據 |
|---|---|---|---|
| F1a | 欄位表刪 `maker_fee`/`taker_fee` | PASS | EN diff 確認兩列刪除；ZH 24 列欄位表與 EN 24 列 1:1（instrument_id…info），費率列零殘留 |
| F1b | 範例刪費率行（Rust `.maker_fee()`/`.taker_fee()`＋Python kwargs） | PASS | code block 逐位元組同 EN＝費率行不存在；`dec!` import 保留（margin 仍使用，與 receipt「其餘 6 頁 margin 仍用 dec!」宣稱一致） |
| F2 | `*Note:*`→`**Note**:` | PASS | ZH 46 行「**註**：Python 建構子使用 `instrument_id`。Rust 將同一值儲存為 `id`。」——粗體導語＋句號分句鏡像 EN 新形 |
| F3 | adapters 導語改寫 | PASS | ZH 141 行「**建立或消費 `CryptoPerpetual` 金融商品（instrument）的 adapter 包括**：」——粗體導語、刪「代表性」、冒號在粗體外，與 currency_pair.md:125 同形（家族統一） |
| BitMEX | adapters 清單 BitMEX 移除 | PASS | EN diff `- [BitMEX](...) for inverse and linear perpetual contracts.`；ZH 143-149 行 7 bullet＝EN 7 bullet（Binance/Bybit/dYdX/Hyperliquid/Kraken/OKX/Tardis）逐字對應 |

### 1. 自洽性 ✅（表格欄寬與譯註覆蓋除外）

- 貨幣三詞組家族形貫徹：「計價貨幣（quote currency）」（24、55 行）、「基準貨幣（base currency）」（56、57、59 行）、「成本貨幣（cost currency）」（59 行）——與 glossary.md:207 詞對家族同構，頁內零混用。
- 結算風格三 bullet 的副詞位置精確鏡像 EN 的刻意不對稱：線性「**通常**設定 `is_inverse=False`，以計價貨幣結算」／反向「設定 `is_inverse=True`，**通常**以基準貨幣結算」＝EN "typically sets…"/"sets…typically settles"。
- 導讀（9 行）「資金費率（funding rate）不在金融商品（instrument）欄位上，而是以 `FundingRateUpdate` 資料形式抵達」與 :::note（62 行）語義一致、無變體。
- 表格欄寬：2 單格溢出（見問題清單 🟡-1）；row 24/44 padding 不齊（cosmetic）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：③ bullet「quanto：以異於基準貨幣與計價貨幣的第三貨幣結算」vs 成本貨幣行「quanto 合約為結算貨幣」——前者講結算風格（結算幣≠base/quote）、後者講成本幣歸屬（＝結算幣），兩層語義與 EN 49/51 行分工一致，非矛盾。
- 跨頁 lot_size 型別：本頁 `Quantity`（預設 `1`）vs currency_pair.md `Option<Quantity>`（`None`）——EN 兩頁即如此（crypto_perpetual EN:26 vs currency_pair EN:24），譯文各忠實其源、無抄鄰頁（登記 🟢 正向確認）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（11）、Fields→欄位（17）、Behavior→行為（48）、Example→範例（65）、Adapters→Adapters（139）、Related guides→相關指南（151）。
- :::note 位於 Behavior 節尾＝EN（53-56 行）；`**結算風格**`/`**成本貨幣（cost currency）**` 導語位置＝EN。
- ZH 增設節位置與 instruments 家族模板一致：導讀（7）、譯註（157，倒數第二 H2）；Adapters 7 bullet＋相關指南 3 條 1:1。

### 4. 自包含 ✅

- 16 條連結程式全驗（corpus link_check 1986/1986）：無錨點連結；導讀 cross-link `crypto_future.md`／`perpetual_contract.md`、Adapters 7 條 integrations EN 路徑、相關指南 3 條（data/options/execution）全部存在。
- 檔頭 glossary/README 相對路徑解析；對外 URL 0 條；code block 自包含（建構子範例，無跨檔依賴）。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 24/24 列：欄位名、Rust/Python 型別（`Option<Quantity>`/`Quantity \| None` 等 None 語義形）、必填/預設與 EN 逐列對應；`tick_scheme` 列兩側俱在。
- 實例列舉 `ETHUSDT-PERP.BINANCE`、`BTCUSD.BYBIT`、`BTC-USD-SWAP.OKX` 逐字；範例數值（`0.01`/`0.001`/`10000.000`/`10.00 USDT`/`15000.00`/`1.00`/`1.0`/`0.35`）經 code block 逐位元組比對自動覆核。
- 譯註宣稱核實：①「無到期即無 `activation_ns`/`expiration_ns`、資金費用走資料流」＝行為 bullet 2＋:::note 支撐；③「本頁範例為 v2 頂層 import，無 v1 殘留」＝code diff 屬實。②margin_init=1.0 保守值評註屬增值詮釋（EN 無此句），不與 EN 衝突。

### 6. Signal/Noise ✅

- High Signal 充分：結算風格三分（線性/反向/quanto）與成本貨幣歸屬規則、資金費用不在欄位而在資料流、`is_inverse` 的 sizing/costing 語義——皆為建模決策所需。
- Low Noise：表格機械保留、code 逐字鏡像；導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 25、34 | 欄位表 2 單格溢出（程式量測）：25 行 col0 `` `settlement_currency` `` 顯示寬 21>19（分隔線 19）；34 行 col4「取整的每手數量（lot size）或整股單位（board size）。」52>42。另 24/44 行儲存格尾部 padding 與鄰列不齊（cosmetic 殘差）。 |
| 🟡 | 自洽（家族模式覆蓋） | 157-161（譯註節） | instruments 家族 v2 費率變更譯註覆蓋不均：instruments-B 批 8 頁（currency_pair/equity/futures_contract/futures_spread/option_contract/option_spread/perpetual_contract/index）譯註均補「`maker_fee`/`taker_fee` 已移除：費率屬手續費模型（fee model）…詳見 instruments 總覽頁」說明行，instruments-A 批 9 頁（含本頁）譯註無此說明（rg 掃描 0 命中）。同一 corpus 內家族讀者體驗不一致——A 批先跑、B 批後立慣例，屬批次級家族債，非語義錯誤。 |
| 🟢 | 精準（承襲 EN） | 53 | 「**結算風格**：幣別組合決定結算風格。」——EN "the currency set determines the settlement style" 的 "set" 譯「組合」；亦可解讀為「幣別集合」。語義可辨，非缺陷，登記供家族裁決。 |

### 改善建議

1. （🟡 應修，可交格式工單）欄位表重排：col0 加寬至 ≥21（settlement_currency 定欄寬）、col4 加寬至 ≥52（lot_size 說明格定欄寬）並統一 24/44 行 padding——機械可做、不涉文字變更。
2. （🟡 應補，家族工單）比照 B 批慣例為 A 批 9 頁補一行 v2 費率變更譯註（指向 instruments 總覽頁「限制、保證金與費用」節），一次補齊家族覆蓋。
3. （🟢 登記）"currency set" 譯形登記 corpus 層調和項。

### 結論

六維全數通過（內容面精準）；無 🔴、2 🟡（表格欄寬；A/B 批費率譯註覆蓋不均——家族債）、1 🟢。對齊宣稱三方機械驗證成立；code block 2/2 逐位元組相同（含 v2 頂層 import）；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）。R5 家族五項全 PASS——費率列/行刪除、Note 格式、adapters 導語、BitMEX 清除、頂層 import 全部落地且與 B 批頁同形。可過 gate；家族債登記主 session 派工。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
