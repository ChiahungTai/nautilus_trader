# 文檔品質檢查報告 — greeks.md

**檔案**: `ai-analysis/docs-zh/concepts/greeks.md`（392 行，working tree 未 commit 版本，W2a 批次四剛完成對帳）
**基準**: EN `docs/concepts/greeks.md`（439 行，blob `03ceceb11d70fc13e63510cbef77ef6f8bdba8ee`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2a 對帳後複驗
**整體評分**: **93/100**

## 機械驗證證據

| 檢查 | 命令 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object docs/concepts/greeks.md` | `03ceceb11d70fc13e63510cbef77ef6f8bdba8ee` ＝ 檔頭記錄 blob → **對齊新鮮**；`git diff 55c0e82053 -- docs/concepts/greeks.md`＝0 行 |
| 對齊 commit | `git log -1 55c0e82053` | 存在（Release Rust crates 0.66.0 and Python package 2.0.0rc7） |
| 標題對位 | `rg '^#{2,4} '` 兩檔比對 | EN 6 個 `##`＋10 個 `###`＋6 個 `####` 全 1:1 同序同級；ZH 僅增 導讀/正文/譯註（corpus 包裹層），無跳級 |
| 死語義殘留 | `rg 'YieldCurveData\|rho 為零\|設為零\|Python 不暴露\|單次迭代\|經錄製\|instrument_id=\{symbol\}'` | 語義殘留 **0**；僅 3 個合法命中（L38 venue 預設為零＝EN 原文、L176 非選擇權為零＝EN 原文、L388 譯註宣稱舊名消失） |
| rho 0.01 慣例 | 讀 `crates/model/src/data/greeks.rs` | L49 `RHO_PERCENT_FACTOR: f64 = 0.01`；L219/264/323 `rho: -t * price * RHO_PERCENT_FACTOR` → 與 ZH L130「Rho 以 0.01 縮放」**逐字相符** |
| Vega/Theta 係數 | 讀同檔 | L48 `VEGA_PERCENT_FACTOR = 0.01`、L46 `THETA_DAILY_FACTOR = 1.0 / 365.25` → 與 ZH L128/L129 相符 |
| 主題字串 | `rg` 於 crates | `crates/common/src/greeks.rs:1423` `data.GreeksData.underlying={underlying}.instrument_id={instrument_id}` 與 ZH L263 **逐字相符** |
| Arrow record 變體 | 讀 `crates/model/src/data/mod.rs` | `pub enum NautilusRecordType`（L856）含 `GreeksData`（L887）與 `PortfolioGreeks`（L888）變體 → L337 宣稱成立 |
| 錄製節 API | `rg` 於 python/ | `StreamingFeatherWriter`（persistence/\_\_init\_\_.pyi:524，`write(data: Any)`）、`pyobjects_to_arrow_record_batch_bytes`（serialization/\_\_init\_\_.pyi:58）、`write_record_arrow_bytes`／`query_record_arrow_bytes`／`query_record_arrow_stream`（persistence/\_\_init\_\_.pyi:360/367/377）全存在且逐字相符 |
| YieldCurve 建構子 | 讀 model/\_\_init\_\_.pyi:7575-7581 | `YieldCurve(curve_name, tenors, interest_rates, ts_event, ts_init)` 簽名與 ZH L333 **逐字相符**；`add_yield_curve` Py（common pyi:298）＋Rust（cache/mod.rs:2533）雙存在 |
| 定價函式 | 讀 model/\_\_init\_\_.pyi | `black_scholes_greeks`/`imply_vol`/`imply_vol_and_greeks`/`refine_vol_and_greeks`（8359/8364/8367/8386）、`GreeksCalculator`（common pyi）、`subscribe_option_greeks`（common pyi:853）、`StrikeRange::Delta { target: f64, tolerance: f64 }`（option_chain.rs:156）全存在 |
| 引用路徑存在性 | 逐一 `[ -e ]` | EN 原文、options/custom_data/data//actors/strategies、3 個 examples/live 範例、2 個 crate 源碼路徑、glossary、README（`../../README.md`→`ai-analysis/README.md`）全部 OK |
| 目錄索引 | `rg` 於 ai-analysis/README.md | L47 已索引 greeks（docs＋譯文＋✅） |
| glossary 宣稱 | `rg` 於 glossary.md | 衝擊情境 L231（B 節 L47 起）✓；收益率曲線/持有成本 L372（C 節 L340 起）✓；種子/權利金/價差 L370 ✓；「期限（tenor）」**確未登錄**（譯註宣稱屬實）；隱含波動率 13/13 次全括注、0 裸用 |
| EN 引文塊同步 | 三條 blockquote 逐字比對 | L19-20 ✓、L170 ✓ 與當前 EN 同步；**L79 ✗**（見 🟡-2） |

## 檢查結果

### 1. 自洽性 ⚠️

術語全頁統一：衝擊情境（正文 4/4 括注）、收益率曲線、持有成本（cost of carry）、隱含波動率（13/13）、履約價（strike）、未平倉量（open interest）、投資組合（portfolio）、金融商品（instrument）、後備、暖機。「五個標準 greeks」（L77）與「全部五個 greek 值（含 `rho`）」（L290/L298）計數一致；Rust 主題發布（L263）與訂閱寫入器捕捉發布（L337）互相印證；兩路徑敘事（L12-22）與對照表九列一致；譯註 6 條宣稱經機械核驗全部屬實（含 L392「範例皆頂層 import」——頁內 3 個 import 全為 `nautilus_trader.<module>`）。

**（工單重點 4）係數全頁無矛盾**：Vega 0.01（L128 慣例 ↔ L283 表「每一個百分點波動率的 Vega」）、Theta 1/365.25（L129 ↔ L284「每日 theta」↔ L272 `expiry_in_days / 365.25` ↔ L187 `time_to_expiry_shock=1 / 365.25`）、Rho 0.01（L130 ↔ L285/L308 兩表）、0.01% 重定價門檻兩處（L120 refine／L122 IV 函式）——四組係數與源碼常數及 EN 逐字相符，無跨節漂移。`db_dr=0.0`（carry 固定）與 `db_dr=1.0`（carry=`r - q` 且 `q` 固定）方向相反語義保留（L133）；`r - q` 三處（L133/L174/L277）一致。

唯一落差：L178 標題「衝擊情境」未括注（見 🟡-1）。

### 2. 矛盾性 ✅

**（工單重點 1）rho 語義翻轉三處＋慣例全鏈一致**：

| 環節 | 位置 | 宣稱 |
| --- | --- | --- |
| BS 慣例 | L130 | Rho 以 0.01 縮放（對 1 個百分點利率變動的敏感度）＝ 源碼 `RHO_PERCENT_FACTOR` |
| GreeksData 表 | L285 | 每一個百分點利率的 Rho（＝EN L311） |
| PortfolioGreeks 表 | L308 | 每一個百分點利率的投資組合（portfolio）rho（＝EN L343） |
| 對照表本地欄 | L354 | rho、itm_prob 與 vol（rho 已列入，**無「rho 為零」尾巴**＝EN L409） |
| 轉換語義 | L290 | `to_portfolio_greeks()` 乘數套用「全部五個 greek 值（含 `rho`）」 |

舊語義（本地計算器 rho 恆零）殘留掃描 0 命中；僅存的兩個「零」皆 EN 原文語義且互不矛盾——L38 venue 路徑「venue 回報的 rho；預設為零」（＝EN L31，venue 不提供時的預設）與 L176 非選擇權金融商品「gamma、vega、theta 與 rho 為零」（＝EN L195）。venue 預設零與本地 0.01 縮放計算是兩條路徑各自語義，不構成矛盾。

**（工單重點 2）Via→From 對應**：L353 回測支援 venue 欄「**來自**錄製的 `OptionGreeks` 資料」＝EN L408 "From recorded `OptionGreeks` data"；「經錄製」舊措辭 0 殘留。對照表九列（計算/延遲/venue/衝擊/彙總/beta/回測/數值/型別）與正文兩路徑敘事逐格對應無衝突。

`ValueError` 五項枚舉（L172）與「缺價格回 `None`」兩條路徑分立；`quantity * &greeks_data`（僅數量，回 `GreeksData`）vs `quantity * &greeks_data.to_portfolio_greeks()`（乘數＋數量）對比（L292）無歧義；先乘數後數量順序（L254-257 篩選、L292 彙總）兩處一致。無矛盾。

### 3. 順序（對照 EN）✅

章節結構與 EN 完全同序同級（機械比對）：intro 兩路徑→Venue-provided（OptionGreeks→持久化與重放→核心 schema→底層 Rust 型別→Black-Scholes 函式）→Local calculator（GreeksCalculator 六個 `####`→GreeksData→PortfolioGreeks→收益率曲線→錄製計算值）→兩路徑選擇→greek 定義→範例→相關指南。ZH 的 導讀/正文/譯註 為 corpus 包裹層，非偏差。無跳級、無編號斷裂。新節「錄製計算值」落位與 EN L383 完全一致（收益率曲線之後、對照表之前）。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等（fresh）；對齊 commit 存在。全部 repo 相對連結存在（含 `../../README.md`→`ai-analysis/README.md` 實體且 L47 索引本頁）；頁內錨點 `[收益率曲線](#收益率曲線)` 指向 L312 同名標題，成立。譯註自帶決策理由（B 表括注範圍、自然化詞表、tenor 新詞待裁決、ATM/vanna 保留理由、機械保留的型別名），讀者無需額外資訊可理解。

### 5. 內容精準度 ✅

- **（工單重點 3）錄製計算值新節 Arrow/API 全項機械命中**：`NautilusRecordType` 選擇器（enum 含 `GreeksData`/`PortfolioGreeks` 變體）、`StreamingFeatherWriter.write()`、`pyobjects_to_arrow_record_batch_bytes()`、`ParquetDataCatalog.write_record_arrow_bytes()`、`query_record_arrow_bytes()`/`query_record_arrow_stream()` 五個符號逐一與 python/ stub 相符；「不參與 `OptionGreeks` 市場資料重放、不填計算器快取」＝EN L394-395 逐字。
- 主題字串、`YieldCurve` 建構子五參簽名、`StrikeRange` delta(target, tolerance)、四個定價函式、`add_yield_curve`、`ensure_custom_data_registered::<YieldCurve>()`（crates/serialization/src/lib.rs:108）全與源碼相符。
- greek 定義表數學符號 `dV/dS`、`d²V/dS²`、`dV/dVol`、`dV/dt`、`dV/dr`、`P(ϕS_T > ϕK)`、`ϕ = 1`/`ϕ = -1` 與 EN 逐字相符。
- EN 引文塊三條中兩條（L19-20/L170）與當前 EN 逐字同步；L79 不同步（見 🟡-2）。

### 6. Signal/Noise Ratio ✅

High signal 充分：雙路徑決策表（九準則）、係數慣例（0.01/1/365.25 及其源碼對應）、失敗語義（`ValueError` 枚舉 vs `None` 暖機）、縮放順序（先乘數後數量）與純量僅在左限制、Rust/Python 介面差異（主題發布旗標、`Add` 支援）、`db_dr` 相容性設計。程式碼範例鏡像 EN（翻譯任務以 EN 為源，非 instruction 檔 S-N 標準）。譯註 6 條皆為決策記錄非流水。ZH 自增噪訊最低。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 自洽（B 詞標題括注） | L178 | 標題「#### 衝擊情境」缺（shock scenario）括注——glossary B 規則明文「含標題與表格」（glossary.md L4）；corpus 先例全部括注（dst.md:87「掛鐘（wall-clock）時間」、dst.md:658「接縫（seam）測試」），且本頁自身 L148/L229 標題也括注；term_gate 機械豁免標題行（term_gate.py:72）故未攔。譯註 L387 宣稱「正文每次出現皆括注」以正文範圍自限，規避了標題缺口 |
| 🟡 | 精準（EN 引文塊同步） | L79 | 引文塊 "> No single schema covers **every** Greeks use case." 為舊版 EN；當前 EN L80 已改 "**all** Greeks use cases"（receipt 分類 A 記錄 every→all，正文「所有」已對應，但保留的 EN 引文塊未同步）。語義等價、零資訊損失，但違反 corpus「合約語句引文塊與當前 EN 逐字同步」慣例（dst.md 報告同構檢查項） |
| 🟢 | 精準（EN 側缺陷鏡像） | L359 | 「本地 Black-Scholes 函式如上所述縮放 vega 與 theta」——慣例清單（L128-130）實含三項縮放（Vega/Theta/**Rho**），EN L414 同樣只列 vega and theta。ZH 忠實鏡像 EN 的欠列；非 ZH 缺陷，可回報 upstream 或加譯註一句 |
| 🟢 | 自洽（導讀計數） | L8 | 導讀「五個 greek 的正式定義」——定義表實為 6 列（5 greeks＋ITM prob）；「五個標準 greeks」框架（L77）可辯護（itm_prob 非 greek），但導讀與表列數有 1 之差 |
| 🟢 | S-N（新術語集中提示） | L389 | 「期限（tenor）」等 4 個新術語待辦僅藏於譯註單行；已如實宣稱未登錄，待 glossary 裁決即可，非本頁動作 |

## 改善建議

1. （🟡）L178 改「#### 衝擊情境（shock scenario）」——單字修改，同時滿足 glossary B 規則與本頁 L148/L229 標題先例。
2. （🟡）L79 引文塊同步為 "> No single schema covers all Greeks use cases."——與當前 EN L80 逐字對齊。
3. （🟢，可選）L359 補譯註或改譯「縮放 vega、theta 與 rho」以對齊 L128-130 慣例清單——但此為偏離 EN 的加改，建議改以譯註形式記錄 EN 側欠列，保持譯文忠實。
4. （🟢，可選）導讀 L8「五個 greek 的正式定義」後補「（另含價內機率）」或改「greek 定義表」。
5. （🟢）期限（tenor）等新術語照譯註所載排入 glossary 裁決流程。

## 複核聲明

本次為 READ-ONLY 檢查（僅寫入本報告）；未修改目標文檔、未 commit。EN blob 驗證為當前值，若上游 `docs/concepts/greeks.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋文檔可靜態核對的宣稱（路徑存在性、符號/簽名/常數、清單成員、順序、殘留掃描）；Arrow 錄製與計算器的執行期行為未實跑（屬 /doc-health 或測試套件範疇）。工單四項重點（rho 三處翻轉＋0.01 慣例、Via→From、錄製節 Arrow/API、係數無矛盾）全部通過。
