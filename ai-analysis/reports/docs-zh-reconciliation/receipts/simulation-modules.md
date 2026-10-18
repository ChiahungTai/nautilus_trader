# Receipt：simulation-modules.md 新頁翻譯（W2b）

- 頁面：`ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md`（新頁，非對帳 drift）
- EN：`docs/concepts/backtesting/simulation-modules.md`（ref `55c0e82053`，blob `5b1cb15a59bb1aa63554d5bdf8d38de12e738181`；EN 全文 84 行）
- 波次：wave-plan「新頁（W2a／W2b 待譯，非 drift）」
- 完成日：2026-10-18

## 節覆蓋表（全譯頁——逐節皆新譯，無 A/B/C 對帳分類）

| # | EN 節 | EN 行 | 覆蓋 | 譯點 |
|---|---|---|---|---|
| 1 | 標題＋開頭段（enum／shared-handle 形式＋邊界表） | 1-11 | ✅ | 配置邊界表逐欄譯、型別名保留；`shared-handle`＝「共用 handle」（handle 沿 A 詞保留）；behavioral_models 連結改指原文 `docs/` 路徑（behavioral_models 頁 W2b 尚未譯） |
| 2 | `:::warning[Shared module state]` | 12-17 | ✅ | admonition 標題中譯「共用模組狀態」（corpus 慣例）；三態對比（handle／enum 值／Python 橋接器）逐句核對；`**distinct Python objects**` 粗體保留 |
| 3 | Lifecycle（三步編號清單） | 19-30 | ✅ | 命令結算（settle）語彙對齊 execution-flow；「same read-only exchange snapshot」＝各模組對**同一份**唯讀快照；「第一個失敗即停＋該時間戳起**零**調整」兩否定語義逐字；`acknowledge` exactly once＝恰好一次（exactly-once）、空批次亦然 |
| 4 | Failure handling（兩 bullet） | 31-38 | ✅ | 生命週期失敗（錯誤狀態直到全部重置）vs 診斷失敗（不改錯誤狀態）；acknowledgement 英式拼法、括注跟隨原文拼法（glossary 拼法註記） |
| 5 | Python modules（快照五項＋橋接段） | 39-52 | ✅ | owned snapshot＝「具有所有權（ownership）的快照」（B 詞括注）；五 bullet：venue／基準貨幣（base currency）／金融商品（instrument）／order book（A 詞）／未平倉的部位（position） |
| 6 | Linked native types（段＋四欄表＋尾段） | 53-66 | ✅ | 抽取器（extractor）逐次括注（含表頭）；表格四欄逐欄譯；「同名不相關類別不選中」「不建立跨 `cdylib` 的 runtime ABI」兩否定句逐字核對；EN 首句小寫 `linked` 開頭＝上游 typo，譯文按語義譯 |
| 7 | Built-in modules（FX rollover／CFD swap） | 67-84 | ✅ | CFD swap 保留 swap（沿 crypto_perpetual「永續交換合約（perpetual swap）」先例）；「per-instrument signed daily Decimal fractions of settlement notional」＝按金融商品（instrument）、以結算名目金額（notional）計的帶符號每日 `Decimal` 分數；三缺失輸入（撮合引擎（matching engine）／結算價格／匯率）推遲**整批**；末句 perpetual funding 排除聲明 |

統計：EN 84 行＝7 節全數覆蓋，0 略節；`:::` directive 語法保留（機械驗證 `:::warning`×1、`:::`×2 成對）；兩表逐欄譯、17 個唯一 API/型別名逐字存在於譯文（機械核對，見驗證節）。

## 新術語待辦（禁自改 glossary，僅登記）

- **模擬模組（simulation module）**：沿用 execution-flow 頁既有用法（「模擬模組在命令迴圈完成後執行一次」）；本頁 H1 與正文一致。建議 glossary C 表收錄。
- **FX 展期（rollover）／三倍展期（triple-roll）**：FX 語境譯「展期」（execution-flow「FX 展期利息」先例），有別於期貨 roll＝「轉倉」（continuous_futures 成稿）——同詞族兩分流，建議 glossary 註記。
- **語言橋接（language bridge）／Python 橋接器（bridge 名詞）**：描述性譯法；behavioral_models 頁（W2b 待譯）將密集使用詞族，建議屆時定稿收錄。
- **CFD swap（保留 swap）**：隔夜融資語境不另譯（「掉期」「換匯」皆易歧義）；沿 crypto_perpetual 保留 swap 先例。
- **記帳日期（booking date）**：描述性直譯，無衝突；不入表亦可。

## 待分流清單

無（EN 無內容移往他頁；本頁為新頁無既有譯文）。

## 未涵蓋變更

零聲明：EN 全文（`git show 55c0e82053:docs/concepts/backtesting/simulation-modules.md`，84 行）已全譯；新頁檔頭直接寫入最後對齊 `55c0e82053`＋EN blob `5b1cb15a59bb1aa63554d5bdf8d38de12e738181`。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → exit 0：`[OK] link_check: 1904 link(s) all resolve`（終態；含並行 worker 同期新增頁）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首輪 exit 1（本頁 1 處表頭裸用「抽取器」）；補注 `原生抽取器（extractor）行為` 後，corpus 全綠 exit 0：
  `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences`
  → 終態再跑 exit 1：4 findings **全部**位於 `developer_guide/python_adapters.md`（並行 worker
  in-flight 頁，非本頁）；本頁自補注後未再變更。
- 本頁範圍複驗（重用 term_gate 解析邏輯、僅檢本頁）：exit 0：
  `[OK] scoped term_gate (simulation-modules.md): 330 strict B-pairs checked, 0 bare occurrences`
- API 名逐字機械核對（EN 全部 inline backtick span 存在於譯文）：exit 0——17 個唯一 span、27 次出現
  全數命中（`SimulationModuleHandle`×3、`process`×3、`SimulationModuleAny`×2、`BacktestVenueConfig`×2、
  `SimulatedExchange`×2、`BacktestEngine.add_venue`×2、`acknowledge`×2、`pre_process`×2、其餘×1：
  `BacktestEngine.run`、`Decimal`、`Money`、`Rc<dyn SimulationModule>`、`SimulatedVenueConfig`、
  `SimulationModule`、`SimulationModuleContext`、`cdylib`、`reset`）。
- 未跑 `--drift --en-ref`（dirty tree fail-closed，依模板 🔴 約束；commit 後由主 session 統一驗）。

## 併行變更聲明

工作開始時 working tree 乾淨；工作期間並行 worker 新增 `docs-zh/concepts/python.md`、
`docs-zh/developer_guide/python_adapters.md`、`docs-zh/developer_guide/runtime_conformance.md`、
`receipts/python-concepts.md` 並修改 README 的 python 列（`git status`／`git diff` 歸因：本工單僅動
新頁＋README 的 simulation-modules 列＋本 receipt）。上列 gate 計數差異（link_check 1867→1904、
term_gate 末期 exit 1）皆源自該等 in-flight 頁，非本頁；本頁 0 findings 有範圍複驗直接證據。

## 模板反饋

- 新頁工單（非 drift 對帳）流程可行；「節覆蓋表」取代「逐節分類→處置表」語義清楚。
- 表頭含 B 詞時（本例「原生抽取器行為」）term_gate 不豁免表格標題行——工單模板可加提醒：表頭欄名
  含 B 詞亦須括注（本頁首輪即被抓 1 處）。
