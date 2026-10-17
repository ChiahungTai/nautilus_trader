# Receipt：developer_guide/spec_data_testing.md 對帳（W2a 批次三）

- ZH：`ai-analysis/docs-zh/developer_guide/spec_data_testing.md`
- EN：`docs/developer_guide/spec_data_testing.md`
- 對帳基準：`4a842ceb46` → `55c0e82053`（drift 401+/108−；EN blob `ece2337641` → `ce1c234cf5c084c07d7757945202da6d4e6f94a4`）
- 完成後檔頭已寫入：最後對齊 `55c0e82053` ＋ EN blob `ce1c234cf5c084c07d7757945202da6d4e6f94a4`

## 逐節分類→處置表

| 節／區域 | 分類 | 處置 |
| --- | --- | --- |
| 正文 intro（"Use this test matrix..."） | C | 整段重譯：「本節定義一套嚴謹的」→「使用這套測試矩陣」；`;`→`.` 句讀同步（配置。Rust…）；「以帶前綴的 ID（如…）識別」→「採帶前綴的 ID（例如…）」 |
| 前置條件 demo/testnet bullet | A | 句讀對齊（；→。） |
| Python node 設置段 | C | 整段重譯：EN 刪除 legacy `TradingNode` 句，譯文同步刪除；`LiveNode.builder(...)` 由「使用」改「呼叫」 |
| **時間戳尺度（timestamp scale）整節** | B | 新增整節翻譯（`10^16`／116 天／1970-01-01／`000000000` 逐字核對）；四處與同族頁 spec_exec_testing 成稿對齊：標題括注、奈秒（nanoseconds，`UnixNanos`）、秒級（second-precision）、偏斜（skew，bare） |
| **Order book 同步符合規範（conformance）整節**（7 小節） | B | 新增翻譯：訂簿串流契約（`F_LAST`／`F_SNAPSHOT`／`Clear`/`Add`/`seqId` 規則）、驗證層級 L0-L4 表、故障目錄 7 列、強制技術 6 列＋路由段、Oracles（`Coverage::Episodes`/`Samples`）、壓力 harness（target 註冊 TOML、`#[path]` include、`StressVenue` 4 bullet、`FaultProxy`、旗標表、bash 指令、stderr 6 行詞表、自檢/harness 文件段）、帶內驗證（Kraken/Polymarket/OKX 3 bullet）；3 個相對連結改指 EN 原文（adapters.md#order-book-recovery-ownership、betfair.md#live-recovery-validation、polymarket.md#book-snapshot-validation，路徑存在已驗） |
| 導讀（ZH 專有） | —— | 增述兩個新驗證專節（非 EN diff 項，ZH 結構維護） |
| 全檔 label 樣式（`**X：**`→`**X**：`） | A | 機械置換 51 處（Python 配置 21＋Rust 配置 22＋注意事項 8）；新內容直接以新樣式撰寫（+4 處） |
| Group 2 摘要表 TC-D12 列 | C 前哨 | `OrderBookDepth10` → `OrderBookDepth`（型別改名，非同義改寫） |
| **TC-D12 整卡** | C | 整卡重譯：事件型別全面改 `OrderBookDepth`；通過準則「含多達 10 層」→「遵守請求的層數上限」；新增深度選擇段（`book_depth` 套用範圍＋省略時 adapter 預設）與 managed 兩 bullet（與 deltas 並行時 `managed=False` 防覆寫／僅深度時跟隨 `manage_book`）；Python 與 Rust config 各刪 `book_depth=10` 一行 |
| TC-D01／D10／D11／D20／D40 通過準則 | A | ；→。（5 處） |
| TC-D14 操作／事件序列／通過準則 | A | ；→。（3 處） |
| TC-D62 注意事項 bullet 3 | A | ；→。（Bybit/Deribit vs OKX 訂閱粒度句構） |
| **TC-D63 注意事項 bullet 2** | C | 重譯：「相對 ATM 的履約價範圍需先完成遠期價格（forward price）啟動程序」→「動態履約價（strike）範圍需先有 ATM 價格；資料引擎（data engine）請求初始參考價格，否則等待 live 選擇權 greeks」；bullet 3 ；→。 |
| Group 9 intro＋摘要表 | B＋A | intro 加「退役（retirement）清理」；表加 TC-D73/D74/D75 三列（DeFi 共享 pool 需求／DeFi 啟動程序取消） |
| TC-D70 事件序列／通過準則 | A | ；→。（2 處） |
| **TC-D73／TC-D74／TC-D75 三張新卡** | B | 新增翻譯（退役清理／DeFi pool 釋放語義／pool 快照回應捨棄；含各自注意事項：`Controller.remove_actor`／`Trader::remove_actor`、`on_dispose` 失敗保持註冊、`SubscribePool` 重疊清單、延遲回應前提、引擎重置取消） |
| DataTester 配置參考 intro | A | ；→。（一小時回看窗口。資金費率…） |
| TC-D21／D31／D53 通過準則（baseline 變異，非本 diff） | —— | 順帶對齊：「有效時間（time-in-force）戳」為 baseline 誤譯（EN＝valid timestamps，time-in-force 為誤植括注）→「有效的時間戳」；首輪「有效時間戳」寫法觸發 term_gate B 詞碰撞（見模板反饋），改「有效的時間戳」後歸零 |
| 譯註（ZH 專有） | —— | 譯註 2 補 D7x 段說明；譯註 4 重寫：指數價格等 5 詞已登錄 glossary B、遠期價格隨 EN 改寫自本頁消失、新增保留英文與首現括注清單 |

分類統計（以節／hunk 群組計）：A 機械 ≈14 組（label 51 處＋句讀 13 處＋EN U+2011 連字符標準化與尾端 `---` 刪除之 no-op）｜B 新增段落翻譯 6 組（時間戳尺度整節、conformance 整節含 7 小節、Group 9 表 3 列、TC-D73/74/75、導讀/譯註 ZH 維護）｜C 語義重譯 5 節（正文 intro、前置條件 Python node 段、TC-D12 整卡、TC-D63 注意事項、＋Group 2 表改名隨 TC-D12 計）。

## C 類重譯要點（每節最易錯三件事）

- **正文 intro**：①「定義一套嚴謹的測試矩陣」框架已刪，改為指令式「使用這套測試矩陣」，勿保留「嚴謹」② `configured through ... . Rust code imports` 分號改句號須同步 ③「Each test case is identified by」→「Cases use」主詞改為 cases 複數直述。
- **Python node 設置段**：① legacy `nautilus_trader.live.node.TradingNode` 整句刪除（非改寫）② 不得殘留「目前以 Rust 支撐的 PyO3 adapter」舊語義 ③ `LiveNode.builder(...)` 的動詞由「使用」改「呼叫」。
- **TC-D12**：① `OrderBookDepth10`→`OrderBookDepth` 是型別改名，「10 層」語義隨之從型別名移除，通過準則改為「遵守請求的層數上限」，不得保留「多達 10 層」② `managed=False` 的理由是「不能覆寫 delta 管理的訂簿」——僅在深度與 deltas／間隔 book 並行時；只啟用深度時反而跟隨 `manage_book`（條件反向，勿合併譯）③ 兩個 config 範例的 `book_depth=10` 刪除是與新語義配套（深度改由 adapter 指南決定），但配置參考表的 `book_depth` 列 EN 未刪、ZH 亦不刪。
- **TC-D63 注意事項**：① 「ATM-relative strike ranges」→「Dynamic strike ranges」：範圍錨點從「遠期價格啟動程序」改為「ATM 價格」，且主詞是 DataEngine 請求「初始參考價格」②「otherwise waits for live option Greeks」＝拿不到參考價格時的 fallback 行為，勿譯成「或」條件 ③ 遠期價格（forward price）一詞自本頁消失，譯註 4 須同步移除，避免 glossary 括注義務懸空。
- **Group 9 新卡（B 但高風險）**：① TC-D73「The first retirement keeps shared data active」與「final retirement releases」是先後兩次斷言，共享 bar 中介句（must remain…and stop…）是通過準則的重述 ② TC-D74 重疊清單三 bullet 各有獨立跳過語義（較窄型別過濾隨任一訂閱存活／雙 client 各保需求）③ TC-D75 第二次訂閱請求快照的前提「pool 不在 cache 中」與延遲回應是本案成立的必要條件，漏譯即失去測試意義。

## 新術語待辦（glossary 未收，首現已括注；待裁決）

- oracle —— 保留英文（adapters.md 先例；conformance 節核心元件）
- 暗訂簿（dark book）—— 已訂閱但從未收到資料的訂簿
- 攪動（churn）—— 訂閱輪替壓力技術
- 探針（probe）—— L2 edge probe／L3 race probe 方法名
- 帶內驗證（in-band verification）／帶內（in-band）
- 原像（preimage）—— Polymarket hash 驗證
- 退役（retirement）／除籍（deregistered）—— TC-D73 actor 生命週期
- pool／profiler —— DeFi 語境保留英文（TC-D74/75）
- 事件段（episode）—— glossary 已註記待補注升 B；本頁每次括注（同 adapters.md）
- 震盪（flap）—— glossary pending；首現括注（強制技術表）
- 恢復家族／快照截止時間／重試預算／重試上限／替換 —— adapters.md 先例自然化（未入 glossary）
- 時間戳尺度（timestamp scale）／奈秒 —— 同 spec_exec_testing receipt 待辦（兩頁譯法已對齊）

## 待分流清單

無（EN 內容無移往他頁；Python node 段的 legacy `TradingNode` 句為 EN 刪除，非搬移；遠期價格（forward price）為 EN 語義改寫消失，非搬移）。

## 未涵蓋變更＝零聲明

`git diff 4a842ceb46..55c0e82053 -- docs/developer_guide/spec_data_testing.md`（944 行 diff）全部 hunk 已逐 hunk 分類處置如上表；無未處置 hunk。EN 側 no-op 項：U+2011 非斷行連字符標準化（One‑time／adapter‑specific 等，ZH 譯文無對應字符）、檔尾 `---` 刪除（ZH 結尾為譯註節，無對應）、TC-D71/D72 表格 cell 重排（ZH 譯文等價）。ZH 導讀、譯註 1-4 為 ZH 專有內容（EN 無對應），本次僅做結構維護（導讀增述新節、譯註 2/4 更新），譯註 1/3 未動。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1793 link(s) all resolve
link_check exit=0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 275 strict B-pairs, 0 bare occurrences
term_gate exit=0
```

- link_check：corpus 全綠（1793 links），exit 0。
- term_gate：corpus 全綠（275 B-pairs、0 findings），exit 0——本頁 0 findings，硬要求達成（首輪曾出現本頁 3 findings：「有效時間戳」撞 B 詞 time-in-force 前綴，改寫「有效的時間戳」後歸零）。
- 殘留掃描：ZH 頁內 `OrderBookDepth10`＝0、舊 label 樣式 `**X：**`＝0、`time-in-force` 誤植＝0、code fence 96 標記成對。
- 頁 diff 規模：317 insertions / 90 deletions（僅本頁）。

## 並行變更聲明

工作期間 working tree 另有其他檔案被修改（W2a 批次三並行 worker）：`concepts/architecture.md`、`concepts/dst.md`、`concepts/live.md`、`concepts/strategies.md` 及新增 `receipts/architecture.md`、`receipts/dst.md`、`receipts/strategies.md`。兩 gate 計數（1793 links、275 B-pairs 0 findings）含並行頁面貢獻；term_gate 為 corpus 全綠，無需歸因切割。本工單僅改 `developer_guide/spec_data_testing.md`＋本 receipt。

## 模板反饋

- **B 詞前綴碰撞**：B 表譯名為日常複合詞前綴時（「有效時間」⊂「有效時間戳」），自然化譯文會誤觸 term_gate——本頁 baseline 舊譯「有效時間（time-in-force）戳」實為硬塞括注的 workaround（且 gloss 本身錯植：EN 該 cell 為 timestamps 非 time-in-force）。建議 glossary 該條加註語境限縮或 term_gate 對「有效時間」採詞邊界判斷；本案以「有效的時間戳」改寫繞開。
- 同族頁（spec_exec_testing）已譯過 timestamp scale 節；本頁後譯時做了四點成稿對齊（標題括注／奈秒括注／秒級／偏斜）。建議模板對「同 EN 段落出現於多頁」情形明示「後譯頁須對照先譯頁成稿」，否則依賴 worker 自發對照。
- conformance 整節為本批最大新增（~150 行），其連結目標（integrations/betfair.md、polymarket.md）在 EN universe 排除範圍（integrations）——ZH 連 EN 原文的 corpus 慣例使 link_check 通過，但 drift gate 的 EN universe 對帳不涵蓋這些目標頁，錨點失效只能靠 link_check（僅驗路徑）＋R5 人工；建議後續考慮錨點級檢查。
