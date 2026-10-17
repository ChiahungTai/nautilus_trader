# Receipt：concepts/greeks.md 對帳（W2a 批次四）

- ZH：`ai-analysis/docs-zh/concepts/greeks.md`
- EN：`docs/concepts/greeks.md`
- 對帳基準：`a369dfd5b2` → `55c0e82053`（drift 189+/115−；EN blob `e659e35d87` → `03ceceb11d70fc13e63510cbef77ef6f8bdba8ee`）
- 完成後檔頭已寫入：最後對齊 `55c0e82053` ＋ EN blob `03ceceb11d70fc13e63510cbef77ef6f8bdba8ee`
- ZH 變更量：+83/−39

## 逐節分類→處置表

| 節／區域 | 分類 | 處置 |
| --- | --- | --- |
| 導讀（ZH 專有） | —— | 增述 `YieldCurve` 自訂資料與 Arrow 錄製（ZH 結構維護） |
| intro 兩路徑列表與合併段 | A | EN 僅 U+2011 連字符標準化（Venue‑provided→Venue-provided 等），語義不變，ZH 無對應字符，不動 |
| OptionGreeks 表 | A | rho 列 EN 措辭 "defaults to zero"→"with zero as the default"（同義改寫），ZH「預設為零」仍精確；其餘連字符 no-op。**與 spec_data_testing TC-D62 注意事項對照一致**（venue 不提供 rho 時可能為零：Bybit、OKX） |
| 持久化與重放 | A | EN 句構重排＋段落切分（"They also feed option-chain aggregation." 獨立成段）；ZH 鏡像段落切分，內容不變 |
| 核心 schema 與自訂資料 | A | "every"→"all" 同義；ZH「所有」已對應 |
| 底層 Rust 型別 | A | 連字符 no-op |
| **Black-Scholes 函式整節** | C | 整節重譯：code 註解補 `result.rho`、refine 註解改 full-solver fallback；`refine_vol_and_greeks()` 語義重寫（一步 Halley＋精化邊界與 0.01% 模型價格驗證，否則完整求解）；**新增** ValueError/驗證段（IV 拒絕無有限正解權利金、`imply_vol()` 純量解不重定價、0.01% 重定價要求、快速核心（fast kernel）精度不足改精確實作）；`BlackScholesGreeksResult` 補 `rho`；慣例**新增** Rho 0.01 縮放 bullet；**新增** `db_dr` 段（`db_dr=0.0` 固定 carry／`db_dr=1.0` 當 carry=`r - q` 且 `q` 固定，含 `r == q`；尾參保位置呼叫相容） |
| **金融商品（instrument）greeks 小節** | C | 整節重譯：步驟 1 改「查找＋拒絕已到期選擇權或不支援的選擇權價差（spread）」、新增步驟 2「全新或受衝擊評價需要標的時解析標的」、步驟 5 改「從有效市場權利金求解 IV＋經檢核 greeks」（原 `imply_vol_and_greeks` 反推句消失）；None/例外段改 `ValueError` 明細（缺定義/到期/價差/無效衝擊輸入或結果/IV 求解失敗）＋回傳快取前檢查到期；**新增** carry 推導段（`r - q`／固定零；受衝擊快取評價保留數值輸入、carry 利率敏感度取自本次股利率或股利曲線）；非選擇權段不變 |
| 衝擊情境小節 | A | EN 未變 |
| **波動率更新小節** | C | 重譯：`update_vol=True` 由「單次迭代精化器」改「快取波動率作精化種子＋上述驗證與完整求解器後備」 |
| beta 加權／時間加權 vega | A | EN 未變 |
| **投資組合（portfolio）greeks 篩選清單** | C | `greeks_filter` bullet 重譯：縮放順序改「先契約乘數（multiplier）、再帶符號數量」；新增情境不變句（`multiplier`/`quantity`）與「直接使用這些值：`to_portfolio_greeks()` 或 Python 純量乘法會再次套用乘數」；**新增** 失敗/非有限彙總拋 `ValueError`、不回傳部分結果段 |
| **GreeksData 整節** | C | 重譯：intro 改「快取與發布僅在驗證成功後用未受衝擊評價；快取評價略過（含衝擊）」、主題字串改 `data.GreeksData.underlying={underlying}.instrument_id={instrument_id}`（逐字核）；表格重排（`instrument_id` 起頭、`ts_event`/`ts_init` 移至末尾）、`rho` 列「本地計算器設為零」→「每一個百分點利率的 Rho」、`price` 列「；」→「，或」；表後兩段重寫（`to_portfolio_greeks()` 一次套用乘數含 rho／`scalar * greeks_data` 轉換縮放回傳 `PortfolioGreeks`；`portfolio_greeks()` 先乘數後數量、Rust `quantity * &greeks_data.to_portfolio_greeks()` vs `quantity * &greeks_data` 語義對比） |
| **PortfolioGreeks 整節** | C | 重譯：intro「`portfolio_greeks()` 的彙總結果」→「轉換與彙總的結果」；**刪除**「Python 不暴露 `Add`」舊語義，改「Rust 與 Python 皆支援相加（保留左運算元時間戳）＋純量在左乘法（Rust `scalar * &portfolio_greeks`／Python `scalar * portfolio_greeks`）、僅支援純量在左」；表格重排（`pnl`/`price` 起頭、`ts_event`/`ts_init` 末尾）、`pnl`/`price` 補乘數縮放、`rho` 列同 GreeksData |
| **收益率曲線整節** | C | 整節重譯：舊「Python 不暴露 `YieldCurveData`」段整個消失（型別改為 `YieldCurve` 且暴露為自訂資料）；新語義＝期限（tenor）結構、一點平坦/三點以上插值、`curve_name` 查找鍵（利率=計價貨幣代碼如 `USD`／股利率=標的 ID）、後備 `flat_interest_rate`/`flat_dividend_yield`；`CustomData` 包裝寫 catalog/重放/發布＋資料引擎不快取曲線→`cache.add_yield_curve()` 前置；Python code sample（`DataType("YieldCurve", {"curve_name": "USD"})`／`subscribe_data`／`on_data` 逐字核）；建構子簽名 `YieldCurve(curve_name, tenors, interest_rates, ts_event, ts_init)` 與 `ValueError` 條件（長度不一/兩點或零點/非有限/tenors 未以足以插值的步長嚴格遞增）；`cache.add_yield_curve()` 同步拒絕（含 catalog/JSON 解碼）；Python import 時註冊、Rust `nautilus_serialization::ensure_custom_data_registered::<YieldCurve>()` |
| **錄製計算值（Recording calculated values）** | B | 新增整節翻譯：`NautilusRecordType` 選擇器（selector）下原生 Arrow 錄製、Rust 串流寫入器直接收 record、訂閱寫入器捕捉 typed `GreeksData` 發布；Python `StreamingFeatherWriter.write()`＋`pyobjects_to_arrow_record_batch_bytes()`＋`ParquetDataCatalog.write_record_arrow_bytes()`；`query_record_arrow_bytes()`/`query_record_arrow_stream()` 讀取、不參與 `OptionGreeks` 重放、不填計算器快取；錨點連結 `[收益率曲線](#收益率曲線)` 指本頁 ZH 標題（corpus 先例：live.md/execution/index.md 中文錨點） |
| 兩路徑對照表 | C | 「回測支援」Via→From（經→來自）；「數值」本地欄 rho 語義變更：`itm_prob 與 vol；rho 為零`→`rho、itm_prob 與 vol`（rho 已列入本地計算值） |
| greek 定義節與表 | A | EN 僅 retains→keeps 與連字符；`dV/dS`、`d²V/dS²`、`dV/dVol`、`dV/dt`、`dV/dr`、`P(ϕS_T > ϕK)`、`ϕ = 1`/`ϕ = -1` 逐字核無誤 |
| 範例／相關指南 | A | 連字符 no-op；ZH 相對路徑連結不變 |
| 譯註（ZH 專有） | —— | bullet 1/2 改述 glossary 已登錄狀態（衝擊情境 B 表每次括注；收益率曲線/持有成本自然化詞表；`YieldCurveData` 舊名消失）；**新增** 期限（tenor）新詞 bullet |

分類統計（以節／hunk 群組計）：A 機械 8 組（intro 列表、OptionGreeks 表、持久化段落切分、核心 schema、底層 Rust 型別、衝擊情境、beta/時間加權、greek 定義、範例/指南——多數為 EN U+2011 標準化 no-op）｜B 新增段落 1 節（錄製計算值整節）｜C 語義重譯 8 節（Black-Scholes 函式、金融商品 greeks、波動率更新、篩選清單、GreeksData、PortfolioGreeks、收益率曲線、兩路徑對照表）。

## C 類重譯要點（每節最易錯三件事）

- **Black-Scholes 函式**：① `refine_vol_and_greeks()` 接受結果的兩個並存條件（波動率在精化邊界內**且**模型價格偏差 ≤0.01%），「否則完整求解」是 fallback 勿譯成拋錯 ② 慣例新增 Rho 0.01 縮放——與 Vega 0.01、Theta 1/365.25 同表逐字核對，係數錯一位即語義錯 ③ `db_dr` 的兩個值語義相反方向：`0.0`＝利率變動時 carry 固定；`1.0`＝carry=`r - q` 且 `q` 固定（含 `r == q`），且它是「最尾可選參數」以保位置呼叫相容——三件事都漏不得。
- **金融商品（instrument）greeks**：① 步驟 1 的「拒絕」發生在「使用快取的 greeks **之前**」（before using cached Greeks），時序勿倒 ② 例外列表是五項枚舉（缺定義/到期/價差/無效衝擊輸入或結果/IV 求解失敗）皆拋 `ValueError`，與「缺價格回 `None`」是兩條路徑，勿合併 ③ carry 段的「受衝擊快取評價」保留「快取的數值輸入」但 carry 利率敏感度取自「本次呼叫」的股利率/股利曲線——保留與重取的對象不同。
- **波動率更新**：① 舊譯「單次迭代的精化器」已死——現在是「快取波動率作精化**種子**」＋「上述的驗證與完整求解器**後備**」，兩個名詞都指向 Black-Scholes 節的新機制 ② 無快取 greeks 時才做完整求解，條件句勿鬆動。
- **篩選清單（greeks_filter）**：① 縮放是兩段式「先乘數、後帶符號數量」，順序是本節核心 ② 「Instrument context…stays unchanged」指 `multiplier`/`quantity` **欄位值**不變（非數值未縮放）③ 「Use these values directly」的冒號是警告語義：`to_portfolio_greeks()`／純量乘法會**再次**套用乘數——勿譯成建議呼叫。
- **GreeksData**：① 主題字串是逐字契約：`data.GreeksData.underlying={underlying}.instrument_id={instrument_id}`（舊 `instrument_id={symbol}` 已死）② 表格欄序變更（`ts_*` 移尾）須整表重排，勿只改 rho 列 ③ rho 列由「本地計算器設為零」改「每一個百分點利率的 Rho」——這是本頁最大的語義翻轉，與對照表、PortfolioGreeks 表三處同步。
- **PortfolioGreeks**：① 舊譯「Python 型別不暴露 `Add`」是已死語義——現在 Python 也支援相加且保留**左**運算元時間戳 ② 「scalar-**left** multiplication only」的「僅在左」限制（`scalar * obj` 可以、`obj * scalar` 不行）勿漏 ③ `quantity * &greeks_data` 與 `quantity * &greeks_data.to_portfolio_greeks()` 是兩種不同縮放（僅數量 vs 乘數+數量），回傳型別也不同。
- **收益率曲線**：① `YieldCurveData` 已從 corpus 消失——任何殘留舊名即錯 ② `ValueError` 條件是四項枚舉（長度不一/僅兩點或零點/非有限/未以足以插值的步長嚴格遞增），「兩個點」是拒絕條件（1 點可=平坦、3 點起插值）③ 曲線的查找鍵不對稱：利率用**計價貨幣代碼**、股利率用**標的 instrument ID**——兩者互換即錯。
- **兩路徑對照表**：① 本地「數值」欄必須補 rho 且**刪除**「rho 為零」尾巴——舊語義與新 rho 計算直接矛盾 ② 「Via recorded」→「From recorded」僅措辭，勿過度改寫。

## 新術語待辦（glossary 未收，首現已括注；待裁決）

- 期限（tenor）—— 收益率曲線的年化期限軸（本頁首現括注；`tenors` 參數名依機械規則保留）
- 快速核心（fast kernel）—— Black-Scholes 定價的快速核心實作（與「精確實作」相對）
- 精化種子（refinement seed）—— `update_vol=True` 以快取波動率作起點（種子（seed）已列 glossary 自然化詞表，複合詞未列）
- 權利金（premium）—— 已列 glossary 自然化詞表（line 370），本頁首用於 Black-Scholes 節，無需新辦
- 選擇權價差（spread）—— 價差（option spread 家族）已列自然化詞表；本頁複合首現括注一次

## 待分流清單

無（EN 內容無移往他頁；`YieldCurveData` 段與「rho 為零」「Python 不暴露 `Add`」等舊語義均為 EN 原地改寫消失，非搬移）。

## 未涵蓋變更＝零聲明

EN diff（`a369dfd5b2`..`55c0e82053`，189+/115−）逐 hunk 分類如上表，無未處置 hunk；EN 於 `55c0e82053` 的 blob 與 working tree 一致（`git diff 55c0e82053 -- docs/concepts/greeks.md`＝0 行）。

## 驗證輸出節錄

- baseline（編輯前，working tree 尚乾淨）：`uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 1，1 筆＝`developer_guide/environment_setup.md: 「閘門」（gate）`（他頁預存，非本頁）；`link_check.py` → exit 0，1793 links。
- 本頁首輪自查：term_gate 抓出本頁 1 筆（ValueError 段「隱含波動率」漏括注，B 詞每次括注）→ 補 `（implied volatility）` 後歸零。
- 最終：`link_check.py` → **exit 0**，`[OK] link_check: 1794 link(s) all resolve`；`term_gate.py` → **exit 0**，`[OK] term_gate: 291 strict B-pairs, 0 bare occurrences`（本頁 0 findings 達成）。
- 依工單禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為；commit 後由主 session 統一驗）。
- 符號與係數逐字核：Vega 0.01／Theta 1/365.25／Rho 0.01／重定價 0.01%×2／`expiry_in_days / 365.25`／`db_dr` 0.0 與 1.0／`r - q`／`r == q`／beta 1.15／`flat_interest_rate=0.0425`／`spot_shock=10.0`／`vol_shock=0.02`／`vega_time_weight_base=30`；rho 語義與 spec_data_testing TC-D62 注意事項（:953「venue 不提供 `rho` 時，`rho` 可能為零（Bybit、OKX）」）對照一致。

## 並行變更聲明

工作期間（同一 W2a 批次四）其他 worker 修改了 `concepts/event_sourcing.md`、`concepts/message_bus.md`、`concepts/portfolio.md`、`developer_guide/environment_setup.md` 並新增 `receipts/dg-environment-setup.md`、`receipts/portfolio.md`（git status 所見）。gate 計數差異歸因：baseline term_gate 的 environment_setup「閘門」1 筆在最終 run 歸零＝並行 worker 修復，非本頁貢獻；link_check 1793→1794（+1）＝並行頁面新增連結（本頁新錨點連結 `[收益率曲線](#收益率曲線)` 為純錨點，不計入 link_check 的 LINK_RE 統計）。本工單僅動 `concepts/greeks.md` 與本 receipt。
