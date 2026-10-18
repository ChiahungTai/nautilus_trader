# consistency 六維單檔檢查：concepts/instruments/crypto_futures_spread.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/crypto_futures_spread.md` | **評分**: 91/100

檢查基準：全文完整讀取（149 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/crypto_futures_spread.md`（136 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+4/−11，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt crypto_futures_spread 列（A=5／C=1——負值規則＋except 條件 bullet）獨立複核，含 C 類重譯要點（與 crypto_option_spread 禁互相複製）逐項驗證；欄位表 27 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `e8efc2da4c1727708fd3df6001d253937a0803c7`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（27/27 列，含 `strategy_type`）；費率列零殘留（僅譯註 148 行 v2 說明）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——`rust_decimal_macros` import 已移除（fee 為殘留唯一使用處三頁之一）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 9 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt crypto_futures_spread 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 行為新 bullet（負值規則＋except 條件，從寧） | PASS | ZH 56「價差價格可為零或負，且 `RiskEngine` 對此金融商品（instrument）類別接受非正價格**——反向價差除外**。」＝EN 49-50 "…non-positive prices for this instrument class, **except for inverse spreads**."——C 類三要點落地：①except 子句在場（futures 版有、option 版無——兩頁未互相複製，見下）；②"non-positive prices"＝非正價格（含零，非「負價格」）；③`RiskEngine` 型別名保留不譯 |
| F1/F2/F4a | 家族共通項 | PASS | 費率列/行零殘留＋import 清理落地；49 行 `**註**：`；134 行粗體導語形＋2 bullet（Deribit combo／OKX spread markets）＝EN 125-130 |

### 1. 自洽性 ✅（表格欄寬除外）

- 「價差策略」（9 行）／「策略」（13、55 行）用語層次＝EN spread strategy/strategy；「組合（combo）」在 Adapters bullet（136 行）與譯註 1（「多腿產品統稱 combo」）統一。
- 線性/反向/quanto 三詞組（55 行）與導讀（9 行）互證；譯註 2「USD 報價、BTC 結算看似反向但 `is_inverse=False`——venue 特有慣例」與行為「依幣別組合，策略可為線性、反向或 quanto」的裁決線（以 venue 定義為準）一致。
- 表格欄寬：1 單格溢出（見 🟡）。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：譯註 2 範例 `is_inverse=False` 而 settlement=BTC——譯註明示這是 Deribit venue 慣例、非詞彙場矛盾，屬澄清。
- 跨頁：except 子句「反向價差除外」在 crypto_option_spread.md:56 **不存在**——兩鄠除外條款差異各忠實其 EN（receipt C 要點 ①「兩頁禁止互相複製」驗證 PASS）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（51）、Example→範例（59）、Adapters（132）、Related guides→相關指南（139）。
- 負價格 bullet 位於幣別組合 bullet 後、`info` 腿細節 bullet 前＝EN 49-51 版序；ZH 增設節位置與家族模板一致：導讀（7）、譯註（144，倒數第二 H2）；相關指南 2 條 1:1（141-142 行）。

### 4. 自包含 ✅

- 9 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link crypto_future/futures_spread、Adapters 2 條 integrations 路徑、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅（表格欄寬除外）

- 欄位表 27/27 列與 EN 逐列對應（`strategy_type`「venue 策略型別，例如日曆價差」＝EN "venue strategy type, such as a calendar spread"）。
- 行為 5 bullet＝EN 46-51（類別、單一可交易金融商品、線性/反向/quanto、負價格＋except、`info` 腿細節）。
- 實例列舉「掛牌的加密期貨日曆價差」＝EN 7；範例數值經 code 逐位元組比對覆核（`BTC-FS-19MAY26_PERP.DERIBIT`/`"FS"`/`"0.5"`/`10`）。
- 譯註 1/2 屬實（Deribit FS=期貨價差、2026-05-19 到期−永續日曆價差構成；USD/BTC 組合的 venue 慣例）。

### 6. Signal/Noise ✅

- High Signal 充分：負價格許可＋反向價差例外（`RiskEngine` 類別級規則）、venue 專屬腿細節存 `info` 的慣例、Deribit combo 語義（譯註 1）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自洽（表格欄寬） | 35 | 欄位表 col4 lot_size 說明格溢出（52>44，程式量測）——crypto-future 報告 🟡 同款，五頁家族殘留。 |

### 改善建議

1. （🟡 應修，格式工單）col4 加寬至 ≥52——與 crypto-future/crypto-option/crypto-option-spread/perpetual-contract 同批。

### 結論

六維全數通過（內容面精準乾淨）；無 🔴、1 🟡（表格欄寬）、0 🟢。對齊宣稱三方機械驗證成立；欄位表序列 27/27 一致；code block 2/2 逐位元組相同（import 清理落地）；C 類負值 bullet 三要點（except 在場／非正價格用語／`RiskEngine` 不譯）PASS 且與 crypto_option_spread 無互抄；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 兩項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
