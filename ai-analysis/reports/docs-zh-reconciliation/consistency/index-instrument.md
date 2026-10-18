# consistency 六維單檔檢查：concepts/instruments/index_instrument.md

## 文檔品質檢查報告

**檔案**: `ai-analysis/docs-zh/concepts/instruments/index_instrument.md` | **評分**: 92/100

檢查基準：全文完整讀取（102 行，非 diff）；對照 EN 原文 `docs/concepts/instruments/index_instrument.md`（91 行）；EN drift 形態以 `git diff b3fab0b184..55c0e82053`（+6/−2 numstat＝+7/−4 hunk 行，與 receipt 記錄一致）逐 hunk 核對；W1 instruments-B 批 receipt index_instrument 列（A1／C2——bullet→`:::warning` 升格）獨立複核，含 C 類重譯要點三件事逐項驗證；欄位表 11 列程式比對；code block 逐位元組 diff；殘留掃描 rg 機械執行。檢查日期：2026-10-18。READ-ONLY 檢查：僅寫入本報告，未動任何頁面/glossary/README。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `780541c71aba718683893d841a19ad779ce49dad`：`git hash-object` 實算完全一致；`git ls-tree 55c0e82053` 同路徑 blob 同值——三方一致；EN 檔 `55c0e82053..HEAD` 零後續 drift。
- 欄位表欄位名序列與 EN **完全一致**（11/11 列，instrument_id…info；本頁無 maker/taker 費率欄——receipt F1 註記「index_instrument 無此欄」屬實）。
- code block：2/2 與 EN **逐位元組相同**（程式 diff identical=True）。
- 殘留掃描：U+2011/NBSP/零寬/費率詞全 0 命中。
- corpus gate 獨立重跑：`link_check.py` 1986 links all resolve（exit=0，涵蓋本頁 8 條）；`term_gate.py` 336 strict B-pairs、0 bare（exit=0，本頁 0 findings）。

### R5 獨立對照（instruments-B 批 receipt index_instrument 列複核）

| # | receipt 宣稱 | 判定 | 獨立證據 |
|---|---|---|---|
| C | 刪行為點「參考用、不應提交委託」→ 新增 `:::warning`（語義強化＋新指引） | PASS | 舊 bullet 已刪（行為清單 36-38 僅 3 條＝EN 28-30，無重複陳述殘留）；ZH 40-42 warning「`IndexInstrument` 是參考用的金融商品（instrument），**不是可交易合約。請勿對它提交委託（order）**；請改交易對應的期貨或選擇權金融商品（instrument）。」＝EN 33-36 "is not a tradable contract. Do not submit orders against it. Trade the corresponding futures or option instrument instead."——C 類三要點全落地：①舊 bullet 刪除無殘留；②新指引句（改交易對應期貨/選擇權）在場＝v2 新增出路未漏；③否定強度升格（should not → 禁止句式「請勿」）對應 |
| F2 | Note 格式同步 | PASS | 32 行 `**註**：`（本頁詞形為「Python 由 `symbol`…組成」變體——與 EN 25-26 本頁專屬 Note 對應） |
| 附帶 | 譯註補 v2 升格說明 | PASS | 譯註 1（100 行）末句「v2 將『參考用、不可提交委託（order）』從行為清單升格為 warning 區塊，並補上『改交易對應期貨或選擇權』的指引」——與 EN diff 事實相符 |

### 1. 自洽性 ✅

- 「參考指數」（8、12、14 行）＝EN reference index 譯名統一；「不可直接交易」（8、12 行）與 warning（41 行）同語。
- 導讀「沒有限制、保證金、費用與到期日」與行為 37 行「沒有限制、保證金、費用、合約乘數、到期日或結算貨幣」——列舉粒度不同（導讀簡、行為全＝EN 29 全列），無矛盾。
- 譯註 2（`size_precision`/`size_increment` 介面形狀要求、慣例 0/1）與欄位表 24-26 行、範例數值互證。

### 2. 矛盾性 ✅

- 頁內無矛盾。需甄別處：欄位表保留數量欄 vs 「指數無數量概念」（譯註 2）——zh 增值層澄清統一介面形狀，EN 表亦保留，非矛盾。
- 跨頁：與 futures_contract/option_contract 互引（以指數為標的的可交易衍生性商品）與兩頁相關指南回指對稱。

### 3. 順序 ✅

- EN 全部 H2 內容節 1:1 且順序一致：intro→正文（12，含實例句 14）、Fields→欄位（16）、Behavior→行為＋warning（34-42）、Example→範例（44）、Adapters（89）、Related guides→相關指南（93）。
- warning 位於行為清單後、範例前＝EN 33-36 版序；ZH 增設節位置與家族模板一致：導讀（6）、譯註（98，倒數第二 H2）；相關指南 2 條 1:1（95-96 行）。

### 4. 自包含 ✅

- 8 條站內連結程式全驗（corpus link_check 1986/1986）：導讀 cross-link futures_contract/option_contract、Adapters integrations/interactive_brokers.md、相關指南 2 條全部存在；對外 URL 0 條。

### 5. 精準度 ✅

- 欄位表 11/11 列與 EN 逐列對應（`currency`「報價值的參考貨幣」＝EN "reference currency for quoted values"）。
- 行為 3 bullet＋warning＝EN 28-30＋33-36 全覆蓋。
- 實例列舉 `SPX.XCBO`/`VIX.XCBO` 逐字＝EN 7；範例數值經 code 逐位元組比對覆核（`SPX`/`USD`/`2`/`0`/`"0.01"`/`"1"`）。
- 譯註 1（IB SPX 即時序列訂閱、`SyntheticInstrument` 成分用途）屬實——消費場景描述與 EN「store and route prices」語義相容。

### 6. Signal/Noise ✅

- High Signal 充分：不可交易警告＋替代出路（warning）、數量欄的介面形狀語義（譯註 2）、資料面消費場景（譯註 1）。
- Low Noise：導讀/譯註無重複堆疊。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準（增值層） | 100 | 譯註 1 消費場景（IB `SPX` 序列、SyntheticInstrument 成分）為 zh 自有增值層——EN 無對應句，內容與 corpus 事實相容，登記供主 session 知悉（非缺陷）。 |

### 改善建議

1. （🟢 免動）無需修復項。

### 結論

六維全數通過；無 🔴、無 🟡、1 🟢。對齊宣稱三方機械驗證成立；欄位表序列 11/11 一致；code block 2/2 逐位元組相同；C 類 bullet→warning 升格三要點（舊 bullet 刪除／新指引在場／否定強度升格）全 PASS；殘留掃描全零；corpus 雙 gate 全綠（本頁 0 findings）。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面、glossary、README 或其他檔案；發現的 🔴/🟡 修復由主 session 另行派工。*
