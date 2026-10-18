# consistency 六維單檔檢查：concepts/instruments/cfd.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/cfd.md` | **評分**: 93/100

檢查基準：全文完整讀取（128 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/cfd.md`（114 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+5/−11，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt cfd 列（A=4／B=1／C=1——選型句整句重寫）獨立複核，含 C 類重譯要點三件事逐項驗證；欄位表 22 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `b1ecb0ed5691671fc2f7bce730835900f3822d54`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（22/22 列）；費率列零殘留（僅譯註 127 行 v2 說明——預期保留）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——`rust_decimal_macros::dec` 與 `from decimal import Decimal` 依 EN 保留（margin_init/margin_maint `dec!(0.03)`/`Decimal("0.03")` 仍用，receipt F1 條「其餘 6 頁 import 依 EN 保留」成立）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt cfd 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 行為選型句整句重寫（條件＋型別選擇語義） | PASS | ZH 51「venue 就同一標的同時提供現貨與 CFD 金融商品（instrument）時，僅對 CFD 使用 `Cfd`；標的市場請使用對應的現貨型別。」＝EN 43-44 "If a venue offers cash and CFD instruments on the same underlying, use `Cfd` only for the CFD. Use the matching cash type for the underlying market."——C 類三要點全落地：①兩個指令結構（僅 CFD 用 `Cfd`／標的市場用現貨型別）非 hunk 貼補；②"cash instruments" 譯「現貨金融商品（instrument）」語義（行為句中省形為「現貨型別」，cash=現貨對應導讀 9 行「現貨型別」用語）；③"on the same underlying"＝同一標的（非「同一市場」） |
| B | Adapters 改敘述句（單 adapter） | PASS | ZH 115「[Interactive Brokers](…) adapter 會為 CFD 合約建立或消費 `Cfd` 金融商品（instrument）。」——bullet 摺入句中＝A 批建立譯形 |
| F1/F2 | 家族共通項 | PASS | 費率列/行零殘留；44 行 `**註**：` 新形 |

### 1. 自洽性 ✅

- 「差價合約（CFD）」H1/導讀/譯註 1 全頁統一；`Cfd` 型別名保留原文。
- 導讀（9 行）「venue 同時提供現貨與 CFD 時應選用的型別」預告與行為（51 行）選型指引、譯註 2（IB 現貨 `EUR/USD.IDEALPRO` vs CFD `EURUSD.OANDA` 例）三層一致。
- 「追蹤標的資產但不移轉標的本身」（9、13 行）兩處同語＝EN "tracks an underlying asset without transferring ownership"。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：正文「費用由 venue 定義」vs 譯註 4「費率屬手續費模型（fee model）與 venue 成交（fill）」——正文沿 EN 原文列舉（quote currency…fees 由 venue 定義）、譯註記 v2 欄位移除去向，兩層不衝突（定義權 vs 欄位歸屬）。
- 跨頁：與 currency_pair/commodity 相關指南互引（兩個現貨型別頁）語義對稱。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（46）、Example→範例（53）、Adapters（113）、Related guides→相關指南（117）。
- 選型句為行為末條＝EN 43-44 版序；ZH 增設節位置與家族模板一致：導讀（7）、譯註（122，倒數第二 H2）；相關指南 2 條 1:1（119-120 行）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link currency_pair/commodity、Adapters integrations/interactive_brokers.md、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 22/22 列與 EN 逐列對應（`base_currency` `Option<Currency>`/`None`、margin 預設 `0`）。
- 行為 4 bullet＝EN 39-44（`Cfd` 類別、絕不反向＋乘數一、無啟用/到期/strike/選擇權種類、選型指引）。
- 範例數值經 code 逐位元組比對覆核（`AUDUSD.OANDA`/`AUD/USD`/`5`/`0.00001`/`1000`/`0.03`）；譯註 3「OANDA 並非 NT 內建 adapter、文件示意」屬實（integrations 清單無 OANDA——Adapters 僅列 IB）。

### 6. Signal/Noise ✅

- High Signal 充分：選型指引（現貨 vs CFD 落點）＋譯註 2 的 IB 代號實例、差價合約不持有標的的本質（譯註 1）、範例 venue 示意警語（譯註 3）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 30、40 | `lot_size`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，未溢出分隔線）。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 30/40 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 22/22 一致；code block 2/2 逐位元組相同（margin 用途 import 依 EN 保留正確）；C 類選型句雙指令結構逐項驗證 PASS；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 三項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
