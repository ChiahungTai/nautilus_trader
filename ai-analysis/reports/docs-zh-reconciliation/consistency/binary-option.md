# consistency 六維單檔檢查：concepts/instruments/binary_option.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/binary_option.md` | **評分**: 94/100

檢查基準：全文完整讀取（152 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/binary_option.md`（138 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+7/−12，與 wave-plan 底冊一致）逐 hunk 核對；W1 instruments-A 批 receipt binary_option 列（A=5／B=1／C=1——event_id 欄位列＋行為兩 bullet）獨立複核，含 C 類重譯要點三件事逐項驗證；欄位表 25 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `aedb10714d04c48b40cfb11cc03a278417d9f315`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（25/25 列）；新增 `event_id` 列在場（31 行，`Option<Ustr>`/`None`/「venue 範圍的上層事件識別碼。」）＝EN 12 "Venue-scoped parent event identifier."；費率列零殘留。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）——`rust_decimal_macros` import 已移除（fee 為殘留唯一使用處三頁之一，receipt F1 條落地）。
- 殘留掃描：U+2011/NBSP/零寬/BitMEX/`from decimal import Decimal` 全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 11 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-A 批 receipt binary_option 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| B | 欄位表新增 `event_id` 列 | PASS | 31 行＝EN 12 逐 cell 對應（型別 `Option<Ustr>`/`str \| None`、預設 `None`、說明鏡像） |
| C | 行為新增兩 bullet（含否定詞） | PASS | ZH 55-56＝EN 55-57：「`event_id` 標識該金融商品（instrument）所屬市場的事件，**範圍以其 venue 為限**。」＋「共用同一 `event_id` 的金融商品（instrument）屬於同一事件；這**不蘊含**共享擔保品、互斥的結果或相同的結算規則。」——C 類三要點全落地：①三連否定對象齊全（共享擔保品／互斥的結果／相同的結算規則）；②"scoped to its venue" 譯為範圍限定（「範圍以其 venue 為限」）非歸屬宣稱；③`event_id` 欄位名保留原文 |
| F1/F2 | 家族共通項（費率刪除、Note 格式） | PASS | 費率列/行零殘留；57 行 `**註**：` 新形 |
| F4a | Adapters 導語改寫 | PASS | ZH 135「**建立或消費 `BinaryOption` 金融商品（instrument）的 adapter 包括**：」＋3 bullet（Hyperliquid/OKX/Polymarket）逐字對應 EN 127-133 |

### 1. 自洽性 ✅

- 「二元結果金融商品（instrument）」（9、13 行）、「二元選擇權」（H1、9 行）用語分工：H1/譯名用「二元選擇權」、語義描述用「二元結果」＝EN Binary Option/binary outcome 分工。
- 導讀「結算到固定報償（價格收在 0 或 1）」與行為「許多 venue 以 0 到 1 之間的價格報二元結果」＋譯註 2「結算時勝方為 1、敗方為 0」三處同語。
- `event_id`/`outcome`/`description` 三欄位在欄位表（31-33 行）與行為 bullet（54-56 行）的語義呼應一致。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：行為「絕不採用反向計價，乘數與每手數量（lot size）為一」vs 欄位表無 `is_inverse`/`multiplier` 欄——EN 同構（行為宣稱恆定性質、欄位不暴露），非缺失。
- 跨頁：與 betting_instrument（同屬 `Alternative`）的導讀互引語義對稱（兩頁各自導讀點名對方）。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（13，含實例句 15）、Fields→欄位（17）、Behavior→行為（49）、Example→範例（58）、Adapters（133）、Related guides→相關指南（141）。
- 行為兩新 bullet 位於清單尾＝EN 55-57 版序；ZH 增設節位置與家族模板一致：導讀（7）、譯註（146，倒數第二 H2）；相關指南 2 條 1:1（143-144 行）。

### 4. 自包含 ✅

- 11 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link betting_instrument/option_contract、Adapters 3 條 integrations 路徑、譯註 3 `index.md#precision` 錨點（存在於 EN 目標頁標題集）、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 25/25 列與 EN 逐列對應（含 `activation_ns`/`expiration_ns`、margin 預設 `0`）。
- 行為 6 bullet＝EN 53-57：`BinaryOption` 類別、絕不反向＋乘數與 lot size 為一、0-1 價格區間由 venue 定義、outcome/description 人類可讀上下文、event_id 兩 bullet。
- 範例數值經 code 逐位元組比對覆核（Polymarket 長雜湊 raw_symbol、`0.001`/`0.01`、`min_quantity=5`、`"Yes"` outcome）；譯註 1/2/3 屬實（token ID 構成、機率檔位語義、`price_increment.precision` 回填＝index 精度節慣用寫法）。

### 6. Signal/Noise ✅

- High Signal 充分：event_id 的三連否定（同事件≠共享擔保品/互斥結果/同結算規則——防誤建模的關鍵語義）、價格=機率語義、精度回填慣例（譯註 3 附錨點）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（表格欄寬） | 24、43 | `currency`/`info` 說明格尾部 padding 與鄰列不齊（cosmetic 殘差，量測未溢出分隔線）——與 crypto-perpetual 報告登記的 padding 類同款。 |

### 改善建議

1. （🟢 可選，格式工單順帶）統一 24/43 行 cell padding。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 25/25 一致（event_id 新列落地）；code block 2/2 逐位元組相同（含 import 清理）；C 類三連否定與 venue 範圍限定逐項驗證 PASS；費率/BitMEX 殘留全零；corpus 雙 gate 全綠（本頁 0 findings）；R5 四項全 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
