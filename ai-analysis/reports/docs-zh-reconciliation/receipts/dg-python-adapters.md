# Receipt：developer_guide/python_adapters.md（W2b 新頁首譯）

> 工單：docs-zh 新頁翻譯——developer_guide/python_adapters · 2026-10-18
> 基準：EN@`55c0e82053`（新頁，無舊譯；EN 工作樹與 ref 零 drift——`git diff 55c0e82053 -- docs/developer_guide/python_adapters.md` 空輸出）
> 譯文：`ai-analysis/docs-zh/developer_guide/python_adapters.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: 8538540b5fc698eea35222875c1117994dfa3309`（＝`git rev-parse 55c0e82053:docs/developer_guide/python_adapters.md`）
> 頁域：樹外（out-of-tree）Python adapter 開發介面；語彙與 dg/adapters.md＋concepts/adapters.md 成稿對照（ImportableConfig／register 方法／config 鍵逐字保留）

## 1. 逐節分類→處置表（新頁＝全譯；32 個 EN 標題 1:1 覆蓋）

| EN 節（@55c0e82053） | 處置 |
|---|---|
| # Python Adapter Interface（導言＋基底類別（base class）表＋範本連結） | 全譯；`DataClient`／`MarketDataClient`／`ExecutionClient` 職責表逐欄譯 |
| ## Registration and configuration（### Define a factory / ### Register clients with the node / ### Define adapter configuration / ### Serialize configuration＋:::warning[Serialized credentials]） | 全譯；Python 範例 code block 逐字保留；`config.dict()`／`config.json()`／`config.to_importable(factory)`／`ImportableFactoryConfig(path).create()` 操作表逐欄譯 |
| ## Startup, scheduling, and shutdown（### Bind resources at startup / ### Choose a launch mode / ### Schedule background work / ### Process commands in order / ### Disconnect and drain tasks＋:::warning[Database cache backing]＋:::warning[Cancellation is not completion]） | 全譯；啟動模式表三欄逐欄譯（含訊號所有權（ownership）欄）；「每個 client 1,024 個等待中的操作」「至多請求一次取消」「單一次節點運行」逐字核對 |
| ## Read-only cache and typed output（### Inspect core state / ### Send typed output） | 全譯；讀取方法表 6 行、輸出方法表 5 行逐欄譯；`_handle_data`／`_handle_report` 型別清單逐項譯 |
| ## Data client hooks（### Subscriptions and requests / ### Historical responses / ### Instrument providers） | 全譯；hook 族譜 9 行表（後綴欄逐字）、回應類別 5 組清單逐項譯 |
| ## Execution client hooks（### Construct the client / ### Generate reconciliation reports / ### Handle order commands / ### Make synchronous decisions and receive notifications） | 全譯；建構引數表 4 行、對帳（reconciliation）hook 清單、命令 hook 分組（提交／修改／取消／查詢）逐項譯 |
| ## Migration from v1（### Remaining differences and limitations） | 全譯；13 行 V1→V2 對照表逐欄譯；7 條剩餘限制逐條譯 |
| ## Independent Rust/PyO3 packages（### Package layout and dependencies / ### Exchange wheel-owned objects / ### Delegate from Python client hooks / ### Lifecycle and cache ownership / ### Build and verify installed wheels＋:::warning[Use the installed wheel's model classes]） | 全譯；text／toml×2／rust／python／bash×2 共 8 個 code block 逐字保留（pyo3 `=0.29.2`、maturin `==1.15.0`、`>=3.13,<3.15`、`CARGO_BUILD_JOBS=4`、venv 路徑全同 EN） |
|（zh 專屬）導讀／譯註 | 導讀一篇（三面一體定位＋兩條鐵律）；譯註 4 條（詞彙對齊／錨點慣例／A 類詞宣告／新詞清單） |

統計：EN 32 標題（1 `#`／7 `##`／24 `###`）全部覆蓋，層級序列逐位相同（腳本核對 exit=0）；zh 另加導讀／正文／譯註三個 corpus 慣例節。

## 2. 全譯易錯點自檢（新頁無 C 類重譯；記錄最高風險三處的裁決）

1. **數字與 API 名逐字**：1,024（等待操作容量）、至多一次（每 task 取消）、`quote(instrument_id, index=0)`、`initialize(reload=False)`、`_generate_mass_status(lookback_mins)`、`venue=None`、`handle_revised_bars`、`Bar.is_revision`、`ts_event`、Rust 範例值（1.12345/1.12349/17000/23000/19/29）全部逐字；8 個 code fence 與 EN 逐位元組相同（腳本 `identical: True`）。
2. **B 詞逐次括注**：所有權（ownership）5 處（含表格欄「訊號所有權（ownership）」）、委託（order）／成交（fill）／金融商品（instrument）／部位（position）／對帳（reconciliation）全文逐次括注（含表格列名「委託（order）查詢」「委託（order）身分映射」）；host 家族——宿主（host）4 處、handler——處理器（handler）1 處（term_gate 首跑抓出 4 處裸譯，已全數補注後歸零）。
3. **A 類詞保留英文**：quote／trade／order book／bar 正文不出現「訂簿」（同 concepts/order_book.md 慣例）；factory／hook／client／runtime／task／payload／wheel／workspace／builder 保留；「受理」為 admission 動詞語境自然化（名詞形「受理順序（admission order）」沿 concepts/adapters.md 成稿）。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| 銷毀（disposal／dispose） | 銷毀 | dispose() 為方法名保留；動詞自然化 |
| naming specialization | 命名特化 | `MarketDataClient` 表列描述語境 |
| factory descriptor | factory 描述器 | 可 import 配置的註冊語境 |
| importable round trip | 可 import 往返 | `ImportableConfig` 序列化族 |
| time window / windowed request | 時間窗／帶時間窗的請求 | 歷史請求邊界語境 |
| shield | 遮蔽 | asyncio.shield 語境 |
| owner thread | 擁有者執行緒 | node 擁有者執行緒與事件迴圈 |
| batch endpoint | 批次端點 | venue 批次 API 語境 |
| blocking | 阻斷式 | 呼叫語境 |
| cancellation-resistant | 頑抗取消 | warning 節語境 |
| eager task factory | 保留英文 | asyncio API 概念（`asyncio.eager_task_factory` 家族） |
| typed output | 型別化輸出 | 型別化遞送（live.md）同族；名詞面自然化 |

## 4. 待分流清單

**無**。新頁首譯，無舊譯內容需搬移或保留。

## 5. 未涵蓋變更＝零聲明

EN@`55c0e82053` 全部 32 個標題、4 個 :::warning admonition、10 張表、8 個 code block、全部 API 名／config 鍵（`data_clients`／`exec_clients`／`data_factories`／`exec_factories`／`routing`／`venue`／`account_id`／`account_type`／`oms_type`／`base_currency`／`instrument_provider`／`fills`／`handle_revised_bars`／`position_reconciliation_tolerance`／`instrument_provider`）皆已譯出。唯一結構差異：EN 行內 token `` `ImportableConfig.json()` `` 譯文拆為「`ImportableConfig` 的 `json()`」（語義等價，非遺漏）；zh-only token 11 個皆為檔頭 hash、譯註引用與中文錨點。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1917 link(s) all resolve`，exit=0（含本頁 10 條相對連結：原文 header／glossary／README／concepts/adapters／dg/adapters／live／MIGRATION_V2／_template×2）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 首跑 exit=1：4 findings **全在本頁**（訊號處理器 1＋宿主 3）；補注後重跑 `[OK] term_gate: 330 strict B-pairs, 0 bare occurrences`，exit=0。**本頁 0 findings 達成**。收尾終跑（工作樹又納入並行新頁後）exit=1：1 finding 位於並行頁 `concepts/data/catalog.md`（「資料目錄」裸譯），finding 清單零筆指向本頁——歸因非本頁。
- 結構核對（腳本 `.agent-tmp/struct_check.py`，exit=0）：標題 32:32、層級序列相同；code fence 8:8 逐位元組 identical；行內 token EN 207 個中 206 個在 zh 出現（唯一差異＝上述語序重組，zh 以 `json()` 涵蓋）。
- README 計數覆核：developer_guide 其餘 declared 21＝rows 21；全表 135 ✅＋2 ⬜＝137＝EP 目標集合（腳本輸出 `.agent-tmp/readme_check.txt`；concepts/backtesting 與 Rust authoring 兩欄 MISMATCH 為腳本列名 regex 不含連字符之誤報，人工核對列數相符）。
- gate #2（v1 殘留深 import）：`rg "nautilus_trader\.(model|common)\.[a-z_]+"` 本頁 0 命中；prose 模組路徑僅 `nautilus_trader.live`／`.live.clients`／`.config`／`.model` 四個頂層路徑，與 EN 完全一致。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；提交後由主 session 統一驗。

## 7. 並行變更聲明

工作期間 working tree 另有並行 W2b 工單產物（均非本工單觸碰）：`ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md`、`concepts/behavioral_models.md`、`concepts/python.md`、`developer_guide/runtime_conformance.md`、`concepts/data/catalog.md`（新頁）與 `receipts/python-concepts.md`；README 亦被並行翻新（runtime_conformance／python 等列已翻 ✅，本工單僅翻 python_adapters 一列），另有 `concepts/data/index.md` 修改。gate 計數解讀：link_check 1917→1924 增量來自並行新頁連結；term_gate 終跑的 catalog.md 1 筆 finding 為並行頁面自留（本頁 0）。本頁隔離判定＝兩跑（本頁補注後、終跑）finding 清單均零筆指向本頁。

## 8. 跨頁備註（交主 session 裁決，本工單未動）

- `concepts/adapters.md:8` 導讀有「細節見未譯的 EN 頁 developer_guide/python_adapters.md」一語；本頁譯出後該「未譯」措辭已過時。依工單約束未改他頁，建議後續對帳輪次一併處理（該頁正文兩條連結指 EN 原文路徑，依 corpus 慣例不需改）。
