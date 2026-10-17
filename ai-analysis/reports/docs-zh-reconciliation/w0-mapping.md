# W0 結構遷移——section mapping 表（docs-zh rc7 對帳）

> 工單：EP `ai-analysis/execution-plans/ep-docs-zh-reconciliation-rc7.md` W0 行（2026-10-17）。
> 對照基準：舊 EN = 譯文檔頭「最後對齊」commit（execution.md `77ca77bd8d`；reconciliation.md `1c9513641e`）；新 EN = pin `55c0e82053`（= fork HEAD docs/ 內容，已核對零差）。
> W0 原則：結構遷移、內容不重翻。ZH 段落原文字搬移（僅改連結前綴與銜接句）；檔頭 hash 沿用舊值（頁面呈 DRIFT 為預期狀態，hash 只在後續波次內容覆蓋＋語義驗收後才寫入——EP 已決策 2）。

## 1. 舊 EN execution.md（@77ca77bd8d）→ 新 EN execution/{index,algorithms,reconciliation}.md

| # | 舊 EN 節（execution.md） | 新 EN 位置 | ZH 內容處置 |
|---|---|---|---|
| 1 | 頁首導言＋元件清單 | execution/index.md 頁首 | 遷移（EN 新增「依問題選指南」路由表 → `TODO(W2a)` 定位） |
| 2 | Execution flow | index#Execution flow | 遷移 |
| 3 | Command outcomes | index#Command outcomes（EN 已濃縮為 stub）；詳細版 EN 已移走 → **policies.md#Command-outcomes**（擴展） | 遷移至 index：ZH 完整表格/註記內容保留原樣（不複製進 policies——policies 為全新翻譯單元）；EN 移走事實以 `TODO(W2a)` 註明，重對齊屬 W2a |
| 4 | Order denied reasons | index#Order denied reasons | 遷移（含 GENERATED 表） |
| 5 | Order management system (OMS) | index#OMS | 遷移（EN 內文擴充屬 drift，W2a） |
| 6 | └ OMS configuration | index#OMS-configuration | 遷移 |
| 7 | └ Custom position IDs and NETTING | index#Custom-position-ids-and-netting | 遷移 |
| 8 | └ Position replay across NETTING cycles | index#Position-replay-across-netting-cycles | 遷移 |
| 9 | Risk engine | index#Risk-engine | 遷移 |
| — | （新節）Account selection | index 風控引擎下 H3 | `TODO(W2a)` 待譯新節 |
| — | （新節）Whole-position conditional exits | index 風控引擎下 H3 | `TODO(W2a)` 待譯新節 |
| 10 | └ Trading state | index#Trading-state | 遷移 |
| 11 | Execution algorithms（節首導言） | index#Execution-algorithms（stub）＋ algorithms.md 頁首導言 | 遷移：首句同時作 index stub 與 algorithms 正文首段（EN 自身即兩處並存）；index stub 另加銜接連結行 |
| — | （新節）Cancel-all routing | index H2 | `TODO(W2a)` 待譯新節 |
| 12 | Own order books | index#Own-order-books | 遷移 |
| 13 | └ Safe cancellation queries | index#Safe-cancellation-queries | 遷移 |
| 14 | Overfills | index#Overfills | 遷移 |
| 15 | └ How overfills occur | index#How-overfills-occur | 遷移 |
| 16 | └ System behavior | index#System-behavior | 遷移 |
| 17 | └ Duplicate fill detection | index#Duplicate-fill-detection | 遷移 |
| 18 | 　└ Core engine path | index H4 | 遷移 |
| 19 | 　└ Reconciliation path | index H4 | 遷移（屬 overfill 內容，隨 overfills 留 index） |
| — | （新節）Declined fill notification | index 超額成交下 H3 | `TODO(W2a)` 待譯新節 |
| 20 | └ Configuration | index#Configuration | 遷移 |
| 21 | Fill corrections | index#Fill-corrections | 遷移 |
| 22 | └ How voided fills occur | index#How-voided-fills-occur | 遷移 |
| 23 | └ Venue references | index#Venue-references | 遷移 |
| 24 | Reconciliation reports | **execution/reconciliation.md#Reconciliation-reports**（H2→H3，歸入 Reconciliation model） | **併入去重遷移** |
| 25 | └ When to use each variant | reconciliation.md H4 | **併入去重遷移**（H3→H4） |
| 26 | └ Order-only fill projection | reconciliation.md#Order-only-fill-projection（H3） | **併入去重遷移** |
| 27 | └ External order creation | reconciliation.md#External-order-creation（H3） | **併入去重遷移** |
| 28 | TWAP (Time-Weighted Average Price) | **execution/algorithms.md#TWAP** | 遷移（H3→H2） |
| 29 | Writing execution algorithms | algorithms.md#Custom-execution-algorithms | 遷移（H3→H2；EN 改名，ZH 標題沿用舊譯「撰寫執行演算法」；EN 擴充衍生結果細節 → `TODO(W2a)` 註明） |
| 30 | Spawned orders | algorithms.md#Spawned-orders | 遷移（H3→H2） |
| 31 | Managing execution algorithm orders | algorithms.md#Execution-algorithm-order-queries | 遷移（H3→H2；EN 改名，ZH 標題沿用舊譯） |
| 32 | Related guides | index／algorithms／reconciliation 各自 Related guides | 遷移重排：index 保留原 6 條＋新增演算法條；algorithms 取 Execution/Orders 兩條；policies 條目 `TODO(W2a)` |

## 2. 舊 EN reconciliation.md（@1c9513641e）→ 新 EN execution/reconciliation.md

| # | 舊 EN 節（reconciliation.md） | 新 EN 位置 | ZH 內容處置 |
|---|---|---|---|
| 33 | 頁首導言 | reconciliation.md 頁首 | 遷移 |
| 34 | Reconciliation model | #Reconciliation-model | 遷移（EN 新增 `:::info` 指令與多個 H3，見下） |
| — | （新節）Component responsibilities | model 下 H3 | `TODO(W2a)` 待譯新節 |
| — | （新節）Execution-client origins | model 下 H3 | `TODO(W2a)` 待譯新節 |
| — | （新節）Snapshot freshness and fill corrections | model 下 H3 | `TODO(W2a)` 待譯新節 |
| — | （新節）Reducing external positions（含 Position selection／Ownership and events／Linked reduction checks 三個 H4） | model 下 H3 | `TODO(W2a)` 待譯新節（一註解涵蓋 1 H3＋3 H4） |
| 35 | Reconciliation configuration | #Reconciliation-configuration | 遷移 |
| — | （新節）Order ownership and tags | config 下 H3 | `TODO(W2a)`；ZH 既有的認領／標籤敘述（舊 config 節內文）保留在 config 節最近位置，EN 已拆 H3 的事實以註解標明 |
| — | （新節）Submission recovery（含 Exhaustion diagnostic／Recovery budget／Acknowledgement／Registration／Recovery limits 五個 H4） | config 下 H3 | `TODO(W2a)` 待譯新節（一註解涵蓋 1 H3＋5 H4） |
| 36 | └ Instrument availability | config 下 H3 | 遷移 |
| 37 | Reconciliation procedure | #Startup-reconciliation（**EN 改名**） | 遷移（ZH 標題沿用舊譯「對帳（reconciliation）程序」） |
| 38 | └ Mass-status history contract | Startup 下 H3 | 遷移 |
| 39 | └ Report deduplication | Startup 下 H3 | 遷移 |
| 40 | └ Order reconciliation | Startup 下 H3 | 遷移 |
| 41 | └ Fill reconciliation | Startup 下 H3 | 遷移 |
| — | （新節）Event ordering | Startup 下 H3 | `TODO(W2a)` 待譯新節 |
| 42 | └ Position reconciliation | Startup 下 H3 | 遷移 |
| — | （新節）Synthetic orders／Replayed fills／Startup position validation／Reported entry averages／Recovery prerequisites and filters | Position reconciliation 下 H4 ×5 | `TODO(W2a)` ×5 待譯新節 |
| 43 | └ Fill adjustment without an explicit report bound | Startup 下 #Fill-adjustment（**EN 改名**） | 遷移（ZH 標題沿用舊譯「無明確回報下界的成交（fill）調整」） |
| 44 | └ Bounded history safety | Startup 下 H3 | 遷移 |
| 45 | └ Failure handling | Startup 下 H3 | 遷移 |
| 46 | 　└ Commission failures | Failure handling 下 H4 | 遷移 |
| 47 | Runtime checks（原為情境下的 H3） | #Runtime-checks（**升 H2**） | 遷移升階：intro／清單＋startup-delay 段入 H2 本體；原 bold 段落**轉為 H3**（在途逾時解析→#In-flight-checks、一致性檢查→#Order-consistency-checks、重試協調→#Retry-coordination、查詢節流→#Single-order-query-throttling；段落文字原樣，僅 `**…**`→`###`） |
| — | （新節）Position checks | Runtime checks 下 H3 | `TODO(W2a)` 待譯新節 |
| 48 | Common reconciliation scenarios | #Common-reconciliation-scenarios | 遷移 |
| 49 | └ Startup reconciliation（情境表） | #Startup-scenarios（**EN 改名**） | 遷移（ZH 標題沿用「啟動對帳（reconciliation）」） |
| 50 | └ Runtime checks 內的 runtime 情境表 | #Runtime-scenarios（**EN 新 H3**） | 遷移（表格原樣；EN 新 H3 標題以 `TODO(W2a)` 註解定位） |
| 51 | Fill adjustment scenarios without an explicit bound | #Fill-adjustment-scenarios | 遷移（**H2→H3**，歸入常見情境） |
| 52 | Bounded history scenarios | #Bounded-history-scenarios | 遷移（**H2→H3**，歸入常見情境） |
| 53 | Common reconciliation issues | #Common-reconciliation-issues | 遷移（ZH 清單保留原樣；EN 已拆 7 個 H3——Missing trade reports／Position mismatches／Split NETTING ownership／Duplicate order IDs／Unresolved instruments／Precision differences／Out-of-order reports——以 `TODO(W2a)` 註解標明，W2a 重排） |
| 54 | Reconciliation invariants | #Reconciliation-invariants | 遷移 |
| 55 | Related guides | #Related-guides | 遷移 |

## 3. 去重判定記錄（EP 紅燈 R3）

- **併入四節**（#24-27，舊 execution.md「Reconciliation reports」節族）：舊 ZH reconciliation.md 對應概念僅以**條目/段落形式**散見（配置節的外部認領、委託對帳的外部委託事件 bullet、有界歷史安全性），**無同一概念的重複整節** → 併入採「execution 版為唯一完整版本、整節搬入新位置」；reconciliation 頁既有散述保留在其原節（與新 EN 各自位置一致），不刪不改。無「兩份取一」的丟棄內容。
- Execution algorithms 節首導言（#11）：EN 在 index stub 與 algorithms 頁首**重複同一段**——譯文依 EN 結構在兩處各放一份（非概念重複，係 EN 自身的導覽設計）。
- 超額成交下的「Reconciliation path」H4（#19）：屬重複成交偵測內容而非對帳回報概念，隨 overfills 留 index（新 EN 亦如此）。

## 4. order_book_depth10 → order_book_depth（型別同步改名 OrderBookDepth10 → OrderBookDepth）

| 項目 | 處置 |
|---|---|
| 檔名 | `git mv ai-analysis/docs-zh/concepts/data/order_book_depth10.md → order_book_depth.md`（對齊 EN `docs/concepts/data/order_book_depth.md`） |
| 檔頭原文連結 | rc7 修復時已指新名（`docs/concepts/data/order_book_depth.md`），本次沿用 |
| 檔頭 hash | 保留 `2b5a5534e4`（DRIFT 為預期；新 EN blob 為變動後內容） |
| 術語 | 標題／導讀／正文共 3 處 prose `OrderBookDepth10` → `OrderBookDepth` |
| 10 層語義敘述 | 保留不改（新 EN 已改為變動深度 `SmallVec<[BookOrder; 10]>`＋legacy 相容說明——內容對齊屬後續波次）；欄位表、行為節、Rust/Python 範例（`OrderBookDepth10`、`DEPTH10_LEN`）原樣保留 |
| W0 註記 | 檔頭加 W0 改名行（含歷史檔名引用，屬 drift 註記） |

## 5. policies.md

不建檔（工單指示）：全新翻譯單元，屬 W2a 高風險優先波次（EN 304 行：Policy summary／Order state／Command outcomes／Persistence before transport／Reconciliation authority）。README 以 ⬜ 行（僅 docs 連結）佔位。

## 6. 檔頭慣例（三個新頁＋depth 頁）

- index.md／algorithms.md：`最後對齊 77ca77bd8d`（承自舊 execution.md）；reconciliation.md：`最後對齊 1c9513641e`（承自舊 reconciliation.md 主體；併入節來源 `77ca77bd8d` 記於 W0 註記行）。
- 每頁 W0 註記一行（日期 2026-10-17、拆分來源、未對齊 rc7 聲明、本表連結）。
- 連結前綴隨鏡像深度 +1 調整（`../../../docs/` → `../../../../docs/`；glossary/README `../../` → `../../../`）——機械路徑修正，非內容改寫。

## 7. 統計

- 節 mapping 列數：**55**（舊 execution.md 32 列＋舊 reconciliation.md 23 列）。
- **遷移 41 列**：→ index 23（含 #11 節首導言 stub 與 #32 相關指南重排）、→ algorithms 4、→ reconciliation（舊 reconciliation.md 自身）14。#11 導言句依 EN 結構在 index stub 與 algorithms 頁首各一份（EN 自身設計，非概念重複）。
- **併入去重 4 列**（#24-27，舊 execution.md「Reconciliation reports」節族 → reconciliation.md；無丟棄內容——兩頁原本無同一概念的重複整節，見第 3 節）。
- **待譯新節定位（TODO）13 列**：index 4（Account selection／Whole-position conditional exits／Cancel-all routing／Declined fill notification）＋ reconciliation 9（Component responsibilities／Execution-client origins／Snapshot freshness／Reducing external positions 含 3 H4／Order ownership and tags／Submission recovery 含 5 H4／Event ordering／部位對帳下 5 H4 bundle／Position checks）。
- **標題級重排註記 8**：Runtime scenarios H3（表已有、標題待補）＋常見問題拆 7 個 H3。
- 檔內 `TODO(W2a)` 註解實數：index 7／algorithms 2／reconciliation 15（含重對齊提示如「命令結果——EN 已移往 policies」；`rg -c 'TODO\(W2a\)' ai-analysis/docs-zh/concepts/execution/` 可盤點）。
- 檔案操作：1 mv（depth）、3 新建（execution/{index,algorithms,reconciliation}.md）、2 刪（concepts/{execution,reconciliation}.md）、README 重排（execution 4 行新分區＋根目錄 −execution/−reconciliation＋behavioral_models/python ⬜＋backtesting simulation-modules ⬜＋data catalog ⬜＋order_book_depth 改名行＋developer_guide 3 ⬜；分區計數 29/10/14/4/21）、跨頁引用修正 2 處（spec_exec_testing.md 譯註第 1/4 點）。
- 內容保全查核（機械）：舊兩頁 prose 行（排除 heading/table/directive/code fence）經連結前綴與 bold 正規化後逐行比對新三頁， unmatched 僅 5 行＝2 條導讀（刻意改寫分流）、1 條「界限歷史安全性」連結文字統一為「有界歷史安全性」（同頁術語一致化）、2 條 bold 段首轉 H3 拆分（字句全數在檔）。

## 8. W0 後續波次介面

- 全部 TODO 以 `<!-- TODO(W2a): … -->` 註解就地定位（可 rg 盤點）：`rg -c 'TODO\(W2a\)' ai-analysis/docs-zh/concepts/execution/`。
- W2a 深度重翻候選（EP 已決策 4）：execution/reconciliation.md（新 EN ~1,012 行 vs 舊譯 ~333 行主體）與 policies.md（全新）優先。
- depth 頁內容對齊（變動深度語義、`SmallVec` 欄位、legacy 相容節、範例改寫）排 W1/W2b。

## 9. 驗證記錄（W0 收線時點，2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1659 link(s) all resolve`，`exit=0`。
- `rg -n 'order_book_depth10|concepts/execution\.md|concepts/reconciliation\.md' ai-analysis/docs-zh ai-analysis/README.md`
  → 命中 9 行，全數屬允許類：4 個新/改頁的 W0 註記與譯註（drift/provenance 歷史引用）、README 0 命中；**唯一例外**＝`docs-zh/concepts/data/index.md:861` 的 `` `order_book_depth10` `` 為 catalog API key 字面（delete_data_range 的資料型別代碼；新 EN order_book_depth.md 明載 legacy catalog 目錄名 `order_book_depth10` 仍會遷移），非文檔路徑引用，且該節屬 drifted 內容、其重對齊為後續波次——記錄不處理。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py --drift --en-ref 55c0e82053`
  → `[FAIL] working tree dirty（docs/、ai-analysis/docs-zh/、ai-analysis/README.md 有未提交變更…）`，`exit=2`（fail-closed 預期；未為過 gate 提前 commit）。
  集合對帳以同模組計算面重現（略過 dirty 前置；scan_drift 只讀 committed trees、reconcile 讀 disk ZH＋git ref EN）：
  `[OK] drift: 5 clean / 124 drifted / 0 manual`＋`8 missing / 0 orphan`＋`readme_bad=0`。
  missing 8＝policies＋7 新頁（simulation-modules、behavioral_models、data/catalog、concepts/python、callback_dispatch、python_adapters、runtime_conformance）。
  與 G0 baseline（120 drifted / 3 manual / 12 missing / 3 orphan）對帳：3 manual＝3 orphan 同三頁（舊路徑無 EN 對應），W0 搬至新路徑後轉為 DRIFT → 120+4（三 execution 頁＋depth）=124 drifted、manual 歸零、missing 12−4=8、orphan 歸零。若提交後跑真 gate，預期 `[GATE] exit 1: 124 drifted / 0 manual / 8 missing / 0 orphan`（drift 非零屬 W0 後常態，歸 W1/W2 各波消化）。
