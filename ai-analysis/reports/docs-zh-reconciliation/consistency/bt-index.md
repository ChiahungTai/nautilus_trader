# consistency 六維單檔檢查：backtesting/index.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/backtesting/index.md`（57 行）| **評分**: 97/100

檢查基準：全文完整讀取（非 diff）；對照 EN 原文 `docs/concepts/backtesting/index.md`（working tree 版，經 hash 驗證 = pin `55c0e82053` blob）。依 receipt `receipts/w1-bt-tail.md`（本頁 intro C／Simulation modules B；`77ca77bd8d..55c0e82053` 區間）。corpus gate 證據：`link_check` exit=0（1986 links）、`term_gate` exit=0（336 B-pairs, 0 bare），2026-10-18。

### 1. 自洽性 ✅

- 檔頭（`index.md:3`）blob 宣稱 `15a7bcaa09b69acba64256201b29367018dec454`——pin 與 working tree hash 機械驗證同值。
- intro 兩句結構（`:12-13`「…相同的核心元件。這些元件包括：」）＝EN 現行拆句（`index.md:3` "…as live trading. These components include:"）；「目前」已隨 EN 刪除（`:27`「本節描述 Rust 回測引擎及其 Python 套件根 API」無「目前」）——w1-bt-tail C 類要點落地。
- 導讀（`:8`）「八頁的建議閱讀順序＋並指向模擬模組（simulation module）頁」與正文閱讀指南表 8 列（`:35-42`）＋模擬模組節（`:44-46`）結構一致，宣稱與內容計數吻合。

### 2. 矛盾性 ✅

- 元件清單（`:13-15`：內建各引擎、`Cache`、MessageBus、`Portfolio`、Actors、Strategies、執行演算法、自訂模組）與 EN 清單（`index.md:4-6`）項目一一對應、無增刪。
- API 層級表 2 列（高階 `BacktestNode`/配置/目錄/批次 vs 低階直接控制 `BacktestEngine`）與 EN `:12-15` 逐義一致；「側邊欄可能按字母排序」的閱讀順序免責聲明（`:31`）＝EN `:21`。

### 3. 順序 ✅

- 章節順序與 EN 1:1：intro（含 API 表＋節尾句）→ Reading guide → Simulation modules → Related guides；模板節（導讀/譯註）位置同群 sibling。
- 閱讀指南 8 列順序與 EN 完全相同（apis-and-runs→data-and-venues→execution-flow→fill-prices→trade-execution→bar-execution→fill-models→accounts-and-margin），用途欄逐義對應。

### 4. 自包含 ✅

- 引用全數實存：`message_bus.md`、`actors.md`、`strategies.md`、`execution/algorithms.md`（`:15`——w1-bt-tail 連結改址項，EN `:5` 同址）、8 個 backtesting 子頁（`:35-42`）、`simulation-modules.md`（`:46`）、visualization／reports（`:51-52`）、glossary/README；link_check corpus 全綠。
- 譯註（`:56`）「Python 套件根 API」定義與正文用語（`:27`）一致——術語首現即定義。

### 5. 精準度 ✅

- intro 連結改址正確：執行演算法指向 `execution/algorithms.md`（舊 `execution.md` 已於 W0 拆分），錨形「執行演算法（execution algorithm）」＝corpus 既有詞形（execution/index 等頁同款）。
- 模擬模組節譯文（`:46`「涵蓋模組配置、生命週期、失敗處理，以及內建的 FX 展期（rollover）與 CFD swap 行為」）＝EN `:37-38` 四要素逐項對應（configuration/lifecycle/failure handling/FX rollover+CFD swap）。
- 引塊（`:17`）＝EN intro 首句逐字；表格欄位（步驟/頁面/用途、API 層級/使用時機）與 EN 表頭逐義。

### 6. Signal/Noise ✅

- 譯註兩條皆高信號：套件根 API 的 v2 import 慣例宣稱（`:56`，與本群各頁範例一致）、閱讀順序表的三段設計解讀（`:57`——API/資料→撮合→微調，步驟 4-6 交叉引用可跳讀）。
- 導讀給出群入口定位（與 live 共用元件＋雙 API 分流）與研究迴圈消費面（mosaic）——EN 無、方向忠實。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | Signal/Noise | 34 | 閱讀指南表分隔列寬度（`------`/長破折號）沿 EN 舊欄寬、與 ZH 內容寬度不匹配——純格式 cosmetics，表格渲染正常。 |

### 改善建議
1. 無必改項；表格分隔列寬度可隨日後重排順手對齊。

### 結論
六維全部通過，無 🔴／🟡。intro 重譯三要點（兩句結構、algorithms 連結改址、刪「目前」）與新節（模擬模組）落地正確；8 列閱讀表與 EN 同序同義；blob 吻合。可過 gate。
