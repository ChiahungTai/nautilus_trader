# consistency 六維單檔檢查：execution/algorithms.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/execution/algorithms.md` | **評分**: 95/100

檢查基準：全文完整讀取（128 行，非 diff）；對照 EN 原文 `docs/concepts/execution/algorithms.md`（142 行）；重點置於 W2a 重譯的「自訂執行演算法」節數量語義四段（未成交還原／遲到成交再扣除／換算捨入／作廢回補）與未動節（TWAP／衍生委託 ID／查詢／導讀／譯註）的銜接——四段逐句對照 EN，並以 Rust 原始碼 docstring（`crates/trading/src/algorithm/mod.rs`）交叉驗證；API／參數名逐項對照 Python stubs 與 crates；連結與錨點逐條解析；節名 rename 歷史以 `git log -S` 追溯。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- `55c0e82053` 存在（`Release Rust crates 0.66.0 and Python package 2.0.0rc7`，2026-10-15）。
- EN blob 宣稱 `57ce2908…` 與實算一致：`git hash-object docs/concepts/execution/algorithms.md` = `57ce2908503f28292892b064f3d0f43389d3be25`，且等於 `git rev-parse 55c0e82053:docs/concepts/execution/algorithms.md`——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確（EN 檔工作樹乾淨，僅 ZH 檔為本次 W2a 變更）。
- 譯註所指 receipts 檔 `ai-analysis/reports/docs-zh-reconciliation/receipts/execution-algorithms.md` 存在。

### 1. 自洽性 ✅

- 術語全篇零變體：`主委託（primary order）`（16 處）／`衍生委託（spawned order）`（18 處）／`委託（order）`／`成交（fill）`／`金融商品（instrument）`／`報價數量（quote quantity）`／`基準數量（base quantity）`／`作廢（void）`／`訊息匯流排（message bus）`／`執行演算法（execution algorithm）`括注形態全篇一致。
- 結局三分嚴格維持：本地「拒絕（denied）」、venue 端「駁回（rejected）」、提交前「拒送（refused）」——正文 82 行五結局列舉與譯註 120 行的 refused 定義互證一致，且 refusal 語義經原始碼驗證（見第 5 節）。
- W2a 新舊節銜接無縫：重譯節（42-91 行）與未動節（TWAP 17-40、ID 模式 93-105、查詢 107-114）無術語衝突；導讀 9 行的四項摘要（未成交數量還原、遲到的成交再扣除、換算捨入、作廢回補）與正文四段（82／83／87／89 行）一一對應、順序一致（85 行 handoff 段為四段間的獨立陳述，不參與列舉）。
- 譯註 118 行主張屬實：兩個 code sample 均為 `nautilus_trader.model`／`nautilus_trader.config`／`nautilus_trader.trading` 頂層 import，無 v1 殘留形態。

### 2. 矛盾性 ✅

- 數量語義四段逐句對照 EN 無矛盾，並與原始碼互證：
  - **未成交還原**（82 行）：五結局（denied/rejected/canceled/expired/refused）後「未成交比例以主委託數量單位還原」＋venue quote→base 換算同適用——與 `crates/trading/src/algorithm/mod.rs:450`（spawn API docstring 五結局列舉）、449-453 行（reduce_primary 還原規則）一致。
  - **遲到成交**（83 行）：primary 仍可本地變動時重新扣除已還原數量；已重用部分自較晚 spawn 自身的還原淨額沖抵——與 mod.rs:452-453（"Late fills re-deduct restored quantity until primary submission is handed off"）一致。
  - **換算捨入**（87 行）：累計成交計算剩餘、無條件捨去至主委託精度、總扣除量與 fill 事件筆數無關——EN 100-102 行逐句對齊。
  - **作廢回補**（89 行）：primary 仍本地時返還額外未成交數量、優先沖抵先前無法扣除的遲到成交——與 mod.rs:722-723（"Uncompensated late-fill debt on the primary is discharged before quantity is returned"）方向一致。
- handoff 邊界（85 行「移交提交後數量已承諾」）與遲到成交段的「仍可本地變動」前提構成明確的先後制約，無循環或互斥陳述。
- TWAP 節內部自洽：參數表（35-36 行）與驗證句（38 行，「horizon_secs 至少須為 interval_secs」）語義相容；拒絕時機（40 行「提交前」）與五結局列舉的 before-submission 同框不衝突。
- 導讀／正文／譯註三方交叉：導讀宣稱的頁面內容（TWAP 配置、自訂撰寫、ID 模式、扣回規則、Cache 查詢）在正文全數兌現；譯註 120 行 refused 定義與正文用詞零衝突。

### 3. 順序 ✅

- 章節層級與 EN 骨架 1:1：EN 全部 5 個標題（TWAP → Custom execution algorithms → Spawned orders → Execution algorithm order queries → Related guides）在譯文中全數存在、順序一致（17／42／93／107／123 行）；無跳級，正文節全為 `##`。
- corpus 模板節（導讀 7 → 正文 11 前置於 EN 內容、譯註 116 → 相關指南 123）位置與 sibling `policies.md`（導讀 6／正文 10）一致；「譯註→相關指南」順序在 corpus 兩式並存（execution-index.md 報告已建檔），非違反單一慣例。

### 4. 自包含 ✅

- 9 個 markdown 連結（7 個唯一目標）全數存在：`docs/concepts/execution/algorithms.md`（檔頭原文）、`ai-analysis/glossary.md`、`ai-analysis/README.md`、`docs/concepts/execution/index.md`、`reconciliation.md`、`events/order_fill_voided.md`、`policies.md`、`docs/concepts/orders/`（目錄含 index.md，與 EN `../orders/` 同為目錄連結形態）。
- 2 個錨點實測解析：`index.md#execution-flow`（`## Execution flow`，EN index 28 行）、`index.md#order-denied-reasons`（`## Order denied reasons`，EN index 396 行）。
- 相對前綴深度符合 corpus 成文慣例：鏡像頁連原文 `../../../../docs/...`、連 glossary/README `../../../`。
- 譯註 121 行 receipts 路徑（code span，非連結）存在。

### 5. 精準度 ✅（含 1 個 🟡）

逐項對照原始碼驗證，全部吻合：

- Code samples 與 EN 逐字相同（TWAP 註冊、`MyExecutionAlgorithm`）；import 路徑有效：`ExecAlgorithmId`（`python/nautilus_trader/model/__init__.pyi:1804`）、`ExecutionAlgorithmConfig`（`config/__init__.pyi:197`）、`ExecutionAlgorithm`（`trading/__init__.pyi:329`）。
- 方法簽名：`on_order`／`on_order_list`／`spawn_market`／`spawn_limit`／`spawn_market_to_limit`／`deny_order`（`trading/__init__.pyi:391-428`）；`reduce_primary: bool = True` 預設（pyi:400、414）——文檔「預設會從主委託數量扣除」與預設值一致。
- `exec_algorithm_params` 型別 `Mapping[str, str]`（`model/__init__.pyi:2544` `typing.Mapping[str, str] | None`）；`add_native_exec_algorithm`（`backtest/__init__.pyi`＋`crates/backtest/src/python/engine.rs`）；`horizon_secs`／`interval_secs`（`crates/trading/src/algorithm/twap.rs`）；`orders_for_exec_algorithm`／`orders_for_exec_spawn`（`common/__init__.pyi`＋`crates/common/src/cache/api.rs`）；`exec_spawn_id`（`crates/model/src/orders/*`）；`leaves_qty`（model stub）。ID 模式 `{exec_spawn_id}-E{spawn_sequence}` 與 EN 逐字相同。
- 譯註 120 行 refused 主張機械驗證屬實：`crates/trading/src/algorithm/mod.rs:513-514`——「`submit_order` refuses the returned order when `emulation_trigger` is `Some`」；五結局列舉（450／518／595 行）與正文 82 行完全同構。
- `:::` directive 2 組（warning 76-78、note 103-105）開閉成對；code fence 3 對（python×2、text×1）。deny 範例字串 `VALIDATION_FAILED: horizon_secs not found in exec_algorithm_params` 與 EN 逐字相同。
- 🟡-1：譯註 119 行「rc7 前舊名為 Writing execution algorithms／Managing execution algorithm orders」版本歸屬差一版：rename 發生於 `27dacca2c9`（2026-09-05，`Restructure execution documentation`，`git log -S` 追溯），該 commit 已含於 `v2.0.0rc6` tag（2026-10-05）——即 rc6 起 EN 已用新節名，舊名最後出現於 rc6 之前。正確表述應為「`27dacca2c9` 重構（rc6 前）舊名」。ZH↔EN 節名映射本身正確，僅版本邊界失準。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位（TWAP／自訂／ID 模式／扣回四規則／查詢）並預告互補頁分工；refused 譯註（120 行）為讀者防混淆價值最高的條目且經原始碼背書；W2a 出處譯註（121 行）保留追溯鏈。
- Low Noise 控制良好：表格逐欄譯且鍵名保留原文；code block 原樣不譯（corpus 慣例）；括注密度屬 glossary 括注慣例的機械化形態，與 sibling 一致（113-114 行單一 bullet 內 `主委託（primary order）` 三次為密度上限，仍在慣例內）。
- 譯註 4 條全部承載資訊（import 慣例、節名映射、refused 區分、W2a 出處），無裝飾性註記；無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 精準度 | 119 | 譯註「rc7 前舊名為 Writing execution algorithms／Managing execution algorithm orders」版本歸屬失準：rename commit `27dacca2c9`（2026-09-05）已含於 `v2.0.0rc6`，舊名最後存在於 rc6 之前、非 rc7 之前。ZH↔EN 節名映射與正文皆正確，僅譯註版本邊界誤導讀者對 docs 版本的對照——非正文誤導，不阻 gate。 |
| 🟢 | 自洽 | 9, 83, 89 | 「遲到的成交（fill）」（9 行、83 行粗體標目）與「遲到成交（fill）」（83 行句內、89 行）兩形並存，語義相同；下次觸及時統一形態即可。 |
| 🟢 | 精準度 | 87 | 「總扣除量不取決於成交（fill）事件以幾筆回報已成交數量」語序生硬（EN："does not depend on how many fill events report the filled quantity"）；語義正確，建議改寫為「不取決於已成交數量由幾筆成交（fill）事件回報」。 |
| 🟢 | 精準度 | 89 | 「額外釋出（release）的未成交數量」較 EN "the additional unfilled quantity" 多出「釋出（release）」詮釋性括注——方向正確（作廢修正釋出數量）、不誤導，屬可接受的譯注性增補；可留。 |
| 🟢 | 精準度 | 126 | 「執行政策（execution policy）」單數括注 vs EN 頁題 "Execution policies" 複數——execution-index.md 報告 🟢-7 已建檔之 corpus 共通形態（並明指 algorithms 頁同款情形），路徑與錨點正確。 |
| 🟢 | 自洽 | 61 | 「快取與 Portfolio 存取」中 `Portfolio` 保留原文大寫（元件名）而 cache 譯出——EN 同位為 "cache and portfolio access"；元件名保留屬慣例，可留。 |

### 改善建議

1. （🟡 應修）119 行譯註版本表述改為：「（`27dacca2c9` 重構、rc6 前舊名為 Writing execution algorithms／Managing execution algorithm orders）」——一句改寫，成本最低。
2. （🟢 可選）統一「遲到的成交／遲到成交」為單一形態（建議「遲到成交（fill）」，與 89 行一致）。
3. （🟢 可選）87 行語序按問題清單建議改寫，消除「以幾筆回報」的拗口讀感。

### 結論

六維全部通過，無 🔴 問題；1 個 🟡（譯註版本歸屬差一版）屬 metadata 失準，非正文語義誤導。W2a 重譯的數量語義四段與 EN 逐句對齊，並經 `crates/trading/src/algorithm/mod.rs` docstring（447-453、513-514、722-723 行）交叉驗證屬實；refused 譯註主張機械驗證成立；對齊宣稱（commit `55c0e82053`／blob `57ce2908`）與工作樹零 drift；9 個連結與 2 個錨點全數解析；API／參數名（含 `reduce_primary` 預設、`exec_algorithm_params` 型別）逐項與 stubs／crates 吻合。可過 gate，建議先修 🟡-1。
