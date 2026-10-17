# consistency 六維單檔檢查：concepts/strategies.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/strategies.md` | **評分**: 97/100

檢查基準：全文完整讀取（1001 行，非 diff）；對照 EN 原文 `docs/concepts/strategies.md`（1035 行）；工單四項重點逐一機械驗證（keyword-only 新模式跨節一致、cancel_all_orders 語義反轉與 ModifyOrder 路由無舊語義殘留、Calendar timers 新節 code sample 正確性、code sample 26/26 全等複核）；技術宣稱（API 簽名、config 欄位預設值、tag 驗證）逐項對照 Python stub 與 Rust 原始碼；連結與錨點逐條解析。檢查日期：2026-10-17。

### 0. 對齊宣稱機械驗證（前置）

- 對齊 commit `55c0e82053` 存在（`Release Rust crates 0.66.0 and Python package 2.0.0rc7`）。
- EN blob 宣稱 `f51fa399a7…` 與實算一致：`git hash-object docs/concepts/strategies.md` = `f51fa399a7054b828500ee7bcfed4abc0c38feea`，且 `git cat-file blob 55c0e82053:docs/concepts/strategies.md | git hash-object --stdin` 同值——工作樹 EN 與對齊 commit 零 drift，freshness 宣稱準確。
- **code sample 26/26 全等複核（工單重點 4）**：機械抽取兩檔全部 fenced code blocks（ZH 26／EN 26），逐塊比對語言標籤＋內容，diff 差異 0/26——含 4 個 handler 簽名清單、配置範例、calendar timer 範例全部逐字相同。
- 譯註 989「本頁 Python 範例皆為 `nautilus_trader.<module>` 頂層 import」由 26/26 全等直接成立（EN 範例全為頂層 import）。

### 1. 自洽性 ✅

- **keyword-only 新模式節（773-785）↔ Order ID tag 節（956-984）跨節一致（工單重點 1）**：基底欄位清單（`strategy_id`、`order_id_tag`、`oms_type` 等）由 `__new__` 讀取並驗證（773-775）↔ tag 節「`StrategyConfig(order_id_tag="A-B")` 拋 `ValueError`；子類別以該關鍵字建構時亦然」（970-971）——子類別經 `**_kwargs` 通透（779）即可觸發基底驗證，兩節閉合無矛盾；「不繼承 `StrategyConfig` 的配置 class 把 tag 帶到註冊階段拋 `RuntimeError`」（971）與新模式節「基底 class 沒有 `__init__`」的機制描述相容。
- 配置範例（843-848）以 `strategy_id=StrategyId("MyStrategy-001")` 建構——`strategy_id` 為基底欄位經 `**_kwargs` 進入 `__new__`，與新模式節描述自洽。
- 舊模式零殘留：`_CUSTOM_FIELDS`／`__new__` pop 轉發在正文 0 次出現；唯一出現處為譯註 992 的變更記錄（「已自原文移除」），且經 git 查證屬實——`git log -S "_CUSTOM_FIELDS"` 顯示 `bed07c6c3e Simplify Python config subclass definitions` 移除。`OrderBookDepth10` 僅在譯註 992 作為更名記錄出現，handler 清單（121-146）已全用 `OrderBookDepth`。
- glossary 術語全篇統一：`委託（order）`／`部位（position）`／`處理器（handler）`／`金融商品（instrument）`／`市場退出（market exit）`／`回呼（callback）`／`執行演算法（execution algorithm）`；斜體狀態形容詞「*關閉*（closed）／*未成交（fill）*（open）」全篇同形（591、593、644、647、666、935），譯註 990 明文宣示。
- denied／rejected 二分維持：market exit 拒絕＝「自動拒絕（denied）」（720）；GTD 取消被 venue 駁回＝「駁回（rejected）」（935、942）——與 corpus 慣例（glossary「NT 的刻意區分」）一致。
- 「認領」譯詞沿用宣稱屬實：`rg -c 認領` 於 `ai-analysis/docs-zh/concepts/execution/reconciliation.md` 命中 21 次。

### 2. 矛盾性 ✅

- **`cancel_all_orders` 語義反轉＋ModifyOrder 路由無舊語義殘留（工單重點 2）**：`rg` 掃「永遠不會／不會路由／不會被路由／never be routed／never routed」全部 0 命中。
- cancel 三路路由（597-603）與 EN 615-621 新語義逐條對齊：`cancel_all_orders(...)`「預設取消每筆匹配委託、每筆遵循與 `cancel_order(...)` 相同的路由、個別失敗續試其餘、最後彙總拋 `RuntimeError`」＝EN 618-621；`CancelAllOrders` 單一命令的舊語義僅保留在 `strategy_only=False` 廣域路徑 warning（637），與 EN 655 相符——非殘留而是新語義的刻意對比。
- ModifyOrder 三層路由（655-660）＝EN 677-682：emulated → `OrderEmulator`；帶 `exec_algorithm_id` 且本地活躍 → `ExecutionAlgorithm`（662-664 info box 說明其拒絕 active local 主委託——與路由規則不矛盾：命令確實送達、由演算法對特定對象拒絕）；否則 → `RiskEngine`。
- cancel（fallback `ExecutionEngine`）與 modify（fallback `RiskEngine`）末端分流差異忠實映射 EN（617 vs 682），非譯文引入的矛盾。
- handler 派發敘述鏈一致：「最特定到最通用」（70）↔ order／position 事件兩處「1. 特定處理器 2. `on_*_event(...)`」（153-157、206-209）↔「`on_order_event()` 彙總」（226）。
- market exit 流程 1-5 步（698-704）編號連續；EN 原文 725 行第 4 步誤植為「1.」，譯文修正為 4 並於譯註 993 記錄——偏差處理正確。

### 3. 順序 ✅

- 章節與 EN 1:1 且順序一致：Strategy implementation（Handlers → Stateful actions → Data handling → Order management → Position management → Handler example → Clock and timers（Current timestamps → Time alerts → Timers → **Calendar timers**）→ Cache access（Fetching data → Fetching execution objects）→ Portfolio access（Account and positional information → Reports and analysis）→ Trading commands（Submitting → Canceling → Modifying → **Market exit** → Closing positions））→ Strategy configuration（**Claiming external orders** → Managed GTD expiry → Multiple strategies（**Order ID tag**））→ Related guides。EN 全部標題在譯文均存在、無跳級（`####` 均巢於 `###` 之下）。
- Calendar timers 新節位於 Timers 之後、Cache access 之前＝EN 345 位置；粗體標記的三個新/重寫小節（calendar timer、market exit、external orders）全部在位。
- corpus 模板節（導讀／正文／譯註）位置與 sibling 一致；譯註→相關指南順序同 actors.md 式。

### 4. 自包含 ✅

- 全部本地連結目標存在（機械解析：missing = none）：actors.md／architecture.md／live.md／write_rust_strategy.md／execution/{index,algorithms,reconciliation}.md／orders/emulated.md／portfolio.md／backtesting/／events/／orders/（相關指南）／configure_live_trading.md；檔頭 `../../glossary.md`→`ai-analysis/glossary.md`、`../../README.md` 存在。
- 7 個帶錨點連結逐一對照標題實測解析：`execution/index.md#cancel-all-routing`（315 行 `## Cancel-all routing`）、`actors.md#callback-handlers`（431）、`actors.md#timers-and-alerts`（105）、`portfolio.md#portfolio-statistics`（289）、`execution/reconciliation.md#external-order-creation`（255）、`architecture.md#environment-contexts`（148）、`live.md#backtest-and-live-differences`（13）——全為實標題。
- 站內絕對連結改寫為完整 `https://nautilustrader.io/docs/...` URL（39、272、401、508、513、985 共 6 條 API 參考連結），譯註 988 明文宣示且理由屬實（EN 37 等處為 `/docs/python-api-latest/...` 前綴）。
- 譯註 991「見翻譯報告」所指 `ai-analysis/reports/docs-zh-reconciliation/receipts/strategies.md` 存在（惟無明確連結，見 🟢-2）。
- `:::` admonition 開閉成對（tip/note/info/warning 全文 9 組）。

### 5. 精準度 ✅

逐項對照原始碼驗證，全部吻合：

- **Calendar timers 新節 code sample 正確（工單重點 3）**：sample kwargs `name`／`interval="1d"`／`start_time`／`allow_past=False`／`fire_immediately=True` 全部為 `set_timer_zoned` 有效參數——stub `python/nautilus_trader/common/__init__.pyi:673`（`name: str, interval: str, start_time: datetime, stop_time=None, callback=None, allow_past=None, fire_immediately=None`）；`interval: str` 型別直接佐證「span 字串」敘述；sample 與 EN 351-365 逐字相同（26/26 全等內）。
- `cancel_all_orders(...)` 廣域路徑宣稱：`python/nautilus_trader/trading/__init__.pyi:583-590`（`instrument_id, order_side=None, client_id=None, strategy_only: bool = True, params=None`）——`strategy_only=False` 與「可選方向篩選」（`order_side`）均為實參數。
- `StrategyConfig` 欄位與預設值：`python/nautilus_trader/trading/__init__.pyi:1000-1013`——`manage_stop=False`、`market_exit_interval_ms=100`、`market_exit_max_attempts=100`、`market_exit_time_in_force=GTC`、`market_exit_reduce_only=True`，與譯文 752-756 五項全等；基底欄位 `strategy_id`／`order_id_tag`／`oms_type`／`external_order_instrument_ids` 與 773-774、876 宣稱一致。
- `order_id_tag` 連字號驗證：`crates/trading/src/strategy/config.rs:154-158`（`check_order_id_tag`，doc comment 52-53 明言 "cannot contain the '-' strategy ID separator"）——與譯文 969-971（含「註冊時拋 `RuntimeError`」的 non-StrategyConfig 路徑）相符。
- 文中引用的方法均存在：`modify_orders`／`cancel_orders`／`modify_order`／`cancel_order`／`set_external_order_instrument_ids`／`market_exit`／`is_exiting`（trading stub 全命中）。
- 譯註 992 的兩項變更宣稱經 git 查證屬實（`_CUSTOM_FIELDS` 由 `bed07c6c3e` 移除；`OrderBookDepth10` 更名見 handler 清單現況）。

### 6. Signal/Noise ✅

- 譯註為本頁最高 signal 區塊：記錄三項語義級變更（keyword-only 新模式、ModifyOrder 路由反轉、`OrderBookDepth10` 更名）與 upstream 誤植（EN 725 步驟編號），變更理由與對照 commit 可溯——正是 encoder-philosophy 定義的 high signal（非顯而易見的變化＋理由）。
- 導讀提供全頁結構索引與跨頁路由（actors.md／execution.md／write_rust_strategy.md 分工），corpus 模板節。
- EN 金句 blockquote（74-76、239-240、265-266、297-298、356-358、362-365、369-371、686-688、767-769、953-954 共 10 處）＝corpus「金句 blockquote」慣例（原文關鍵句以 `>` 保留），非冗餘。
- API 簽名清單／Portfolio 方法群為 EN 原文既有的忠實翻譯內容，非譯文引入的 noise。

### 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | 精準度 | 646 | EN 668「For a valid modification, an order that is already *closed* or pending cancel logs a warning」的限定語「For a valid modification」未譯出（語義實質保留——該段上下文本即修改語境；且與 cancel 節同構句（591）趨於一致） |
| 🟢 | 自包含 | 991 | 譯註「前者建議列入 glossary（見翻譯報告）」無明確連結／檔名；所指 `receipts/strategies.md` 存在，建議補路徑 |
| 🟢 | 精準度 | 699 | EN 註記「在途（inflight）」對應 EN 723 原文拼寫「in-flight」（EN 自身 723／972 兩式並存，譯文統一為 inflight 註記；sibling execution-index 報告對同現象採忠實映射基準） |

無 🔴、無 🟡。

### 改善建議

1. 譯註 991 補 receipts 連結（`ai-analysis/reports/docs-zh-reconciliation/receipts/strategies.md`），消除「翻譯報告」的模糊指涉。
2. （可選）646 句首補「對有效修改而言」還原 EN 限定語。
3. upstream 回饋：EN `docs/concepts/strategies.md:725` market exit 流程第 4 步編號誤植為「1.」（markdown 渲染為 4）；譯文已修正並記錄於譯註，可透過既有反饋管道回報 upstream 修正源頭。

### 結論

工單四項重點全數通過：keyword-only 新模式與 Order ID tag 節跨節閉合一致（重點 1）；cancel_all_orders 逐一取消語義與 ModifyOrder 可達 `ExecutionAlgorithm` 的新路由無任何舊語義殘留（重點 2）；calendar timer sample 對照 `set_timer_zoned` 實際簽名全部有效（重點 3）；code sample 26/26 逐塊全等（重點 4）。對齊宣稱（commit＋blob）零 drift。僅餘 3 個 🟢 級微幅改善項。
