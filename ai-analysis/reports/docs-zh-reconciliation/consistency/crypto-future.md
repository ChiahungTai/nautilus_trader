# consistency 六維單檔檢查：concepts/instruments/crypto_future.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/crypto_future.md` | **評分**: 91/100

檢查基準：全文完整讀取（156 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/crypto_future.md`（141 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+9/−8，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt crypto_future 列（A=3／C=1——行為重構為「結算風格」bold 塊）獨立複核，含 C 類重譯要點三件事逐項驗證；欄位表 26 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行；跨頁對照 crypto_perpetual（結算貨幣用詞分工）。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `0e666f74b794ab5adfca87c8cfa9db3740b9437d`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（26/26 列）；費率列零殘留（僅譯註 155 行 v2 說明——預期保留）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中（Adapters BitMEX bullet 於 zh 原譯時即未譯入＝EN 現狀，receipt 點名項）。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 11 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt crypto_future 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 行為重構：「價格可為零或負，反向期貨除外」＋線性/反向/quanto 三 bullet 重組為「**結算風格**」bold 塊 | PASS | ZH 53「價格可為零或負，**反向期貨除外**。」＝EN 44-45 "except for inverse futures" 例外子句在場；ZH 56-60 塊結構＝bold 引言＋三 bullet（非普通 bullet 連排）；**typically 位置不對稱照 EN 抄**：線性「**通常**設定 `is_inverse=False`，以計價貨幣（quote currency）結算」（typically 修飾 sets）／反向「設定 `is_inverse=True`，**通常**以標的貨幣結算」（typically 修飾 settles）＝EN 50-51 刻意不對稱——C 類三要點全落地 |
| A | 家族共通項（費率、Note 格式、adapters 導語） | PASS | 費率零殘留；48 行 `**註**：`；139 行「**建立或消費 `CryptoFuture` 金融商品（instrument）的 adapter 包括**：」粗體導語形 |
| 附帶 | BitMEX bullet zh 原譯未譯入（現況＝EN 新狀態，無動作） | PASS | Adapters 4 bullet（Bybit/Deribit/OKX/Tardis）＝EN 129-133 逐字對應，無 BitMEX |

### 1. 自洽性 ✅（表格欄寬除外）

- 「結算風格」bold 塊用語（56 行）與導讀（9 行）「幣別組合決定它是線性（linear）、反向（inverse）或 quanto 合約」呼應；三詞組（線性/反向/quanto）頁內統一。
- 譯註 1 幣別組合口訣（U 本位/幣本位/quanto＋`is_inverse` 只標反向）與行為 bullet 互證無衝突。
- 表格欄寬：1 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：行為「價格可為零或負，反向期貨除外」vs crypto_futures_spread「反向**價差**除外」——不同型別的例外對象（期貨 vs 價差），EN 兩頁即如此，非抄寫錯誤。
- 跨頁結算貨幣用詞：本頁反向「以**標的貨幣**結算」vs crypto_perpetual「以**基準貨幣（base currency）**結算」——EN underlying vs base 用詞分工（receipt C 要點 ① 點名「禁跨頁複製」），譯文各忠實其源。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（50）、Example→範例（62）、Adapters（137）、Related guides→相關指南（146）。
- 「結算風格」塊位於行為清單後＝EN 48-52 版序；ZH 增設節位置與家族模板一致：導讀（7）、譯註（151，倒數第二 H2）；相關指南 2 條 1:1（148-149 行）。

### 4. 自包含 ✅

- 11 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_perpetual/futures_contract、Adapters 4 條 integrations 路徑、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 26/26 列與 EN 逐列對應（`underlying`/`settlement_currency`/`is_inverse`/`multiplier` `1`、margin 預設 `0`）。
- 行為＝EN 43-52 全 six 單元（資產/商品類別、零或負價格＋例外、`CryptoPerpetual` 指引、結算風格塊三 bullet）。
- 實例列舉「有日期的 BTC 或 ETH 期貨」＝EN 7；範例數值經 code 逐位元組比對覆核（`BTCUSDT-240329.BINANCE`/`0.01`/`0.000001`/`9000`/`10.00 USDT`）。
- 譯註 1/2 屬實（U/幣本位對照、`-240329` YYMMDD 交割命名與 `-PERP` 對比）。

### 6. Signal/Noise ✅

- High Signal 充分：結算風格三分＋`is_inverse` 語義、反向期貨的負價格例外、幣別組合口訣（譯註 1 增值層）、日期後綴命名慣例（譯註 2）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 34 | 欄位表 1 單格溢出（程式量測）：col4「取整的每手數量（lot size）或整股單位（board size）。」顯示寬 52>44——與 crypto-perpetual 報告 🟡-1 同款 cell（該頁已修，本頁殘留）；同款殘留亦在 crypto_futures_spread/crypto_option/crypto_option_spread/perpetual_contract。 |
| 🟢 | 精準（承襲 EN） | 56 | 「幣別**組合**決定結算風格」——EN "the currency set determines" 的 "set" 譯「組合」；與 crypto-perpetual 報告 🟢 同款登記（corpus 層調和項：組合 vs 集合）。 |

### 改善建議

1. （🟡 應修，可交格式工單）col4 加寬至 ≥52（lot_size 說明格定欄寬）——五頁同款 cell 同批處理。
2. （🟢 登記）"currency set" 譯形併入 corpus 層調和項（crypto-perpetual 報告已登記）。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬——cosmetic 家族殘留）、1 🟢（詞形調和項）。對齊宣稱三方機械驗證成立；欄位表序列 26/26 一致；code block 2/2 逐位元組相同；C 類結算風格塊（例外子句＋typically 不對稱＋塊結構）三要點全 PASS；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
