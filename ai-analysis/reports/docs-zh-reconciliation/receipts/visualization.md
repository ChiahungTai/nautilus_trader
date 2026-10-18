# Receipt：docs-zh/concepts/visualization.md

- 對齊基準：`986369abda` → `55c0e82053`（EN blob `0119b179abcd31781d8bef974121de559da5c419`）
- 工單：per-page-workorder 單頁模式；頁域＝回測結果視覺化（tearsheet／主題／配置／自訂圖表）
- 完成日：2026-10-18
- EN diff 量測：`git diff 986369abda..55c0e82053 -- docs/concepts/visualization.md`＝289 行輸出、18 個 hunk；全部 hunk 皆已於下表分類處置

## 逐節分類→處置表

| EN 節/區塊 | 分類 | 處置 |
| --- | --- | --- |
| Overview（三部分列表 1./2./3.→bullet；「All visualization outputs are self-contained HTML」→「Tearsheets are written as **self-contained HTML files**」＋新增靜態圖片副檔名經 Kaleido 匯出句；`uv pip install` 加 `--pre`） | C（節級就高：A 格式＋C 語義混雜） | 整節重譯；`--pre` 逐字套用；Kaleido 匯出句隨節翻譯 |
| Backtest result input（`result‑only` 等非斷行連字號正規化；retain→keep；ValueError 段加 `:::warning` 包裹） | A | 譯文語義不變不動；價值段補 `:::warning`／`:::` 包裹 |
| Currency filtering（code：`model.currencies import USD`→`model import Currency`＋`Currency.from_str("USD")`；「報酬型圖表只有各帳戶共用單一幣別才從帳戶報告重建」→「需要單一幣別；衍生自 portfolio 權益快照、後備至帳戶報告；混合幣別未過濾即無法建立」；`stored return series stays unchanged` 加粗） | C（條件／否定詞／資料來源改寫） | 整節重譯；code 逐字套用 |
| Available charts 尾段（「所有圖表註冊於登錄表並經 charts 配置」→「登錄表包含所有圖表；charts 中的圖表物件配置它們」） | C（定義改述；表格本身無 diff） | 尾段對照新 EN 重譯；九列圖表表不動 |
| Equity curve（`as-is; ensure`→`as-is. Ensure` 句拆） | A | 譯文同步分號→句號 |
| Monthly and yearly returns（兩段句拆／rewrap：冒號→句號、so→Thus、otherwise→Otherwise；語義不變） | A | 譯文同步句拆；刪除頁面既有的殘留原文 blockquote（見「殘留清理」） |
| Themes 表格（`Low‑light` 連字號正規化） | A | 譯文（低光環境）不動 |
| Custom themes 尾段（「自動提供合理預設確保回溯相容」→「從 background/grid 推導 table_* 預設；這些預設保持相容性」） | C（預設值敘述；backward compatibility→compatibility） | 段落重譯 |
| Configuration parameters 表格（`Built‑ins`／`Auto‑generated` 連字號） | A | 譯文（內建圖表／自動產生）不動 |
| Configuration parameters 尾段（「依圖表數量自動計算」→「圖表數量決定」；4x2／`[0.50, 0.22, 0.16, 0.12]`／8 不變） | C（預設值／版面計算敘述改寫） | 段落重譯；數字逐字核對不變 |
| Registering a custom chart（import×2：`analysis.tearsheet`→`analysis`、`analysis.themes`→`analysis`） | A | code 逐字套用 |
| Tearsheet integration（`cell, so its signature`→`cell. Thus, its signature` 句拆） | A | 譯文（因此）語義不變；刪除殘留原文 blockquote（見「殘留清理」） |
| Offline analysis（import：`analysis.tearsheet`→`analysis`） | A | code 逐字套用 |
| Custom statistics integration（首句改述；「live `BacktestEngine` 用法」→「`BacktestEngine` input」＋新增 `Portfolio.register_statistic()` 統計無需額外接線即達 tearsheet＋`[Custom statistics](portfolio.md#custom-statistics)` 連結；離線句獨立成段） | C（API／跨節相依敘述；新語義隨節吸收） | 整節重譯；連結改指 `../../../docs/concepts/portfolio.md#custom-statistics`（corpus 慣例：內部連結指 EN 原文路徑） |
| API levels 導言（「兩個 API 層級」→「兩個 API 層級，plus standalone chart functions」） | C（API 面宣告；就高） | 導言重譯：「外加獨立圖表函式」 |
| Price bars with fills（code：`model.data`→`model`；尾段「綠色上三角／紅色下三角」→「上三角／下三角，顏色取自主題的 positive 與 negative 顏色」；`e.g.`→`for example`） | C（節級就高：A code＋C 色彩規則） | code 逐字套用；尾段重譯 |
| 譯註（ZH 自有；深層 import 觀察已過時） | 維護 | 第一條改寫：import 均為頂層套件路徑，並註記深層 import 已隨上游移除；第二、三條語義仍準確不動 |
| 導讀（ZH 自有） | 維護 | 補「（另可透過 Kaleido 匯出靜態圖片）」 |

統計：C 語義重譯 8 節/段（總覽、幣別過濾、可用圖表尾段、自訂主題尾段、配置參數尾段、自訂統計整合、API 層級導言、價格 bar 尾段）｜A 機械 9 區塊（回測結果輸入、權益曲線、月報酬與年報酬、主題表格、配置參數表格、註冊自訂圖表 code、整合進 tearsheet、離線分析 code、價格 bar code）｜B 純新增段落 0（Kaleido 靜態匯出句與 `register_statistic` 段皆為既有段落內新增內容，隨所屬 C 節整節重譯吸收）。zh 檔頭「最後對齊」改 `55c0e82053`＋新增 EN blob 行（portfolio.md 格式先例）。

## C 類重譯要點（每節最易錯三件事）

1. **總覽**：①主詞已從「所有視覺化輸出」改為「tearsheet」——靜態圖片匯出句是 tearsheet 的輸出行為宣稱，不可回譯成泛指所有輸出；②粗體落點在 **self-contained HTML files**，譯文須保留強調；③安裝命令新增 `--pre`（pre-release），逐字貼上禁漏。
2. **幣別過濾**：①報酬型圖表資料來源語義反轉——舊「只有各帳戶共用單一幣別才從帳戶報告重建」→ 新「衍生自 portfolio 權益快照、後備（fallback）至帳戶報告」的優先序，直接貼舊譯會把來源與條件都譯錯；②「cannot be built for mixed-currency accounts **without a filter**」是條件否定——未過濾才無法建立，不是混合幣別一律無法建立；③code 從 `USD` 物件改為 `Currency.from_str("USD")`，註解也改了（刪 "Currency object,"），須整行逐字核對。
3. **可用圖表尾段**：①新句是「登錄表包含所有圖表」的存在宣稱＋「charts 中的圖表物件配置它們」的主動改述，非舊句「所有圖表都註冊於登錄表」的被動註冊敘述；②登錄表（registry）為 B 詞，重寫後仍須每次括注；③九列圖表表 EN 無 diff，不可順手改動。
4. **自訂主題尾段**：①「derives ... from」是推導關係，非舊「automatically provides sensible defaults based on」的供給關係；②「backward compatibility」已弱化為「compatibility」，譯「回溯相容」即超出原文宣稱；③時間參照從「table-specific colors were introduced」改為「existed」——「出現前」而非「引入前」。
5. **配置參數尾段**：①「chart count **determines**」是決定關係，非「自動計算」的過程描述；②數字組（8、4x2、`[0.50, 0.22, 0.16, 0.12]`）語義不變但須逐字核對未被改寫；③末句主詞改為「These heights」，強調該高度配置的後果。
6. **自訂統計整合**：①新增的因果鏈「值來自 `engine.get_result()`，**因此** `Portfolio.register_statistic()` 註冊的統計無需額外接線即可達 tearsheet」——漏譯 "so ... without any extra wiring" 會讓自訂統計整合看似需要手動接線；②"live" 限定詞已刪（`BacktestEngine` 用法不再限 live）；③連結 `[Custom statistics](portfolio.md#custom-statistics)` 須改指 EN 原文絕對相對路徑（corpus 慣例），錨點 `#custom-statistics` 對應 EN `### Custom statistics`（已驗存在於 `55c0e82053`）。
7. **API 層級導言**：①「plus standalone chart functions」是 API 面的第三項宣稱，與既有「### 獨立圖表函式」小節呼應，漏譯會讓導言與小節結構不符；②譯名沿用既有小節標題「獨立圖表函式」，勿另創。
8. **價格 bar 尾段**：①色彩規則從固定「綠色上三角／紅色下三角」改為「主題的 positive 與 negative 顏色」——三角形方向與顏色來源是兩件事，方向不變、來源改主題；②`positive`／`negative` 是 `register_theme` 的 colors 字典鍵，保留英文形；③`e.g.`→`for example` 對譯「例如」不變。

## 新術語待辦（glossary 未收，禁自改——待 glossary session 收錄）

- 無強制新術語（本輪 C 節重譯未引入反覆出現的未收錄域詞）。
- advisory 候選：portfolio equity snapshot → 投資組合（portfolio）權益快照（本頁與 portfolio.md 已各現一次；若再現於第三頁建議收錄）。

## 殘留清理（本輪一併處置，非 EN diff 內容）

- 刪除「月報酬與年報酬」節尾與「整合進 tearsheet」節尾兩處既有的殘留原文 blockquote——皆為前輪對齊留下的 EN 原句重複（相鄰譯文已在），且其對應 EN 句本輪恰好變動（分號→句號）；照原文逐字核對原則下保留 stale 引文反而製造 drift，故移除。
- 譯註第一條原引用的 order_book_delta「data 群」連結隨混用 import 觀察失效一併移除。

## 待分流清單

無。`git grep 55c0e82053 -- docs/` 查證 removed 語句（"reconstructed from account reports"、"green up-triangles"）未移往任何他頁——皆為同頁就地改寫，無整段搬移。

## 未涵蓋變更＝零聲明

EN diff（`986369abda..55c0e82053`，18 hunk）之所有 hunk 皆已於上表分類並處置；無未處理 hunk、無僅部分翻譯之新增內容。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0：`[OK] link_check: 1823 link(s) all resolve`（corpus 全綠；無未配對 fence 警告）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 0：`[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`（corpus 全綠；本頁 0 findings，硬要求達成，無他頁歸因需記錄）
- 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）

## 併行變更聲明

工作期間 `git status` 顯示 53 個 dirty 檔案（actors／architecture／cache／positions／rust 等 docs-zh 頁與 glossary.md、term_gate.py 等，其他 worker 進行中）。本工單僅修改 `ai-analysis/docs-zh/concepts/visualization.md` 與本 receipt；兩檔於開工前皆乾淨。上列 gate 計數為實跑當時 corpus 狀態（含併行 worker 進行中編輯），計數以當時輸出為準。
