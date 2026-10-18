# Consistency 檢查報告：concepts/orders/emulated.md（docs-zh）

**檔案**: `ai-analysis/docs-zh/concepts/orders/emulated.md`（166 行，未 commit 的對帳後 working tree 版本）
**對照**: `docs/concepts/orders/emulated.md` @ `55c0e82053`（EN blob `aec9551516d3843a8fd30d2fa69ac7ce673065ca`，機械驗證相符）
**依據**: receipt `receipts/orders-emulated.md` §C 類要點（5 節 C＋2 段 B）＋ consistency 六維（whole-document）＋ R5 釋出後風控語義獨立對照
**檢查日期**: 2026-10-18 · **整體評分**: **96/100**

## 第 0 節：對齊宣稱機械驗證

| 宣稱 | 驗證 | 結果 |
|---|---|---|
| 檔頭 EN blob `aec9551516d3843a8fd30d2fa69ac7ce673065ca` | `git hash-object docs/concepts/orders/emulated.md` | **逐字相符**（`aec9551516d3843a8fd30d2fa69ac7ce673065ca`） |
| EN ref `55c0e82053` | `git rev-parse 55c0e82053^{commit}` | 解析為 `55c0e82053142bce3a5cba4de4221d3929c2d3bc`；該 commit 下本檔最後變更＝`e3bbb17d8a`（Refine concept documentation），與 receipt 一致 |
| EN 檔乾淨 | `git status --porcelain docs/concepts/orders/emulated.md` | 空輸出（乾淨，exit 0） |
| ZH 頁狀態 | `git status --porcelain ai-analysis/docs-zh/concepts/orders/emulated.md` | ` M`（未 commit——對帳產物正常狀態） |

## 六維結果

### 1. 自洽性 ✅

- **emulated／emulation 全文保留英文**：正文（11–158 行）零中文形譯法；「訂單模擬機制」僅出現於導讀（9 行）作機制概述——與 glossary.md:28 A 類條目的釋義文字（`訂單模擬機制（OrderEmulator 語境）`）同形，屬合規引用而非不一致。
- **釋出（release）語彙**：全文 21 處「釋出（release）」形態一致（觸發釋出／立即釋出／釋出序列／釋出類型）；「釋放」僅 1 處（163 行譯註），且正是 glossary.md:194 區分條目的引用（「與資源釋放的『釋放』——如 `on_dispose`——區分」）——正確用法，非殘留。
- **觸發語彙**：觸發類型（表格）／觸發行為／觸發價／追蹤觸發價／`emulation_trigger` 全文一致；trigger instrument 譯「觸發用的金融商品（instrument）」（43 行）與 corpus 儀器譯法一致。
- **跨節線索自洽**：48 行「**且不發 `OrderEmulated` 事件**」（粗體否定）與 136 行 `is_emulated` 的 `False` 語義（已被釋出或從未被 emulate）互為呼應；68 行警示的「執行演算法例外」與 65 行生命週期第 4 步、94 行釋出序列第 3 步三處路由語義同構（exec_algorithm_id 有設定→`ExecutionAlgorithm`，否則→`ExecutionEngine`）。
- 譯名對 corpus 慣例核實：環境情境（environment context）（52 行）＝architecture.md:153；客戶端委託（order） ID（client order ID）（76 行）＝orders/index.md:260；有效時間（time-in-force）（112 行）＝orders/index.md:177；撮合核心＝receipt 記錄的 corpus 先例譯法。

### 2. 矛盾性 ⚠️（跨頁殘留——非本頁缺陷）

**頁內**：無。68 行警示（不經 `RiskEngine` 命令檢查／`OrderReleased` 僅記錄不驗證／勿僅依賴 emulation）與 62–65 行生命週期、92–94 行釋出序列三段互證一致；29 行 `None` 停用段落與表格三值無重疊無衝突。

**工單指名四跨頁**：

- `orders/index.md` 狀態表：EN:150-151 與 ZH:159-160 的 `EMULATED`／`RELEASED` 行語義與本頁一致；ZH `RELEASED` 行同用「釋出（release）」——詞彙與語義均一致。
- `execution/index.md`：EN:60-64 路由樹（`OrderEmulator` → `ExecutionAlgorithm` or `ExecutionEngine`）、EN:81 與 ZH:87 mermaid（`emulator -. OrderReleased .-> risk` 虛線＝事件）、EN:186-189／ZH:164（`RiskEngine` 收 `OrderReleased` 事件、位於一般提交與修改路徑）——與本頁警示逐點吻合，emulated 提交經 `OrderEmulator` 分流（ZH:55-56）正是「不經命令檢查」的路由基礎。
- `adapters.md` reduce-only 合約：EN:291-293 與 ZH:262 的 send-or-reject 合約屬 venue/撮合端強制，與本頁「emulation 不保證交易前風控」互補不矛盾（本頁從未宣稱 reduce-only 由風控保證）。
- `portfolio.md`：EN 與 ZH 均無 emulation／release 語義（rg 0 命中），無矛盾面。

**🟡 跨頁殘留（本頁正確、鄰頁舊語義）**：ZH `events/order_emulated.md:36` 譯註「完整生命週期（本地持有 -> 釋出（release） -> **再風控**）」與 ZH `events/order_released.md:8` 導讀「釋出（release）委託（order），**再走一次風控與提交**」＋`:42` 譯註「交回正常執行路徑（**再風控** -> `ExecutionClient`）」仍持舊版「釋出後重經風控」語義，與本頁新警示直接矛盾。兩頁檔頭對齊 ref 均停在 `b3fab0b184`（EN events 群已於 `fab97ca724` Refine event concept guide 改版），且兩處舊語義均在其 corpus 自訂的導讀／譯註——EN 源文（`docs/concepts/events/order_released.md`）本身無 risk 字樣，語義過時是譯文編輯內容殘留。屬該二頁待重對帳範圍，非本工單可修；因兩頁與本頁互設跨頁連結，讀者動線會命中矛盾，故列 🟡 待分流。

（ZH `strategies.md:557`「釋出（release）後再路由到 `ExecutionAlgorithm`」＝新語義，一致；corpus 全域掃描「經正常風控／正常的風控／重經 RiskEngine／重新提交給風控」0 命中。）

### 3. 順序（對照 EN）✅

- 標題骨架 13:13 逐節同層同序（機械比對）：H1 → Submitting → Technical details → Lifecycle（Held／Released 兩 H3）→ Order types → Querying（cache／direct 兩 H3）→ Persistence → Best practices → Related guides；ZH 專屬 `## 導讀`／`## 正文`／`## 譯註` 為 corpus 慣例三段。
- `:::` directive 序列 7:7 種類與順序全同（機械比對）：warning → note → warning[標題] → note → info → warning → warning；帶標題警示譯出（`emulation 不保證交易前風控檢查`）不損序。
- 表格 2:2、列數 3:3 與 9:9、欄數相同。
- 🟢 編號清單風格偏差：EN 生命週期與釋出序列均用全 `1.` 的 Markdown 慣用形，ZH 用顯式 `1.2.3.4.`——渲染等價（GitHub 自動編號），語義無差；orders-advanced 頁先前選擇沿用 EN 全 `1.` 形，本頁未沿用，屬風格不一致的 🟢。

### 4. 自包含 ✅

- 10 個連結機械驗證：9 個 repo 內相對路徑全 EXISTS（EN 原文、glossary、README、architecture、execution/index、strategies、orders/index、orders/advanced、emulated 自身）＋1 個外部 URL 完整（`https://nautilustrader.io/docs/python-api-latest/cache.html`——EN 站內絕對路徑 `/docs/...` 的完整化改寫，路徑逐字保留，162 行譯註已記錄理由）。
- 錨點 `#environment-contexts`（52 行）：解析至 `docs/concepts/architecture.md:148` `### Environment contexts`（GitHub slug 規則），成立；EN 原文同錨點同目標。
- 譯註宣稱交叉核實：「已譯的 cache 頁」為真——`ai-analysis/docs-zh/concepts/cache.md:390/404/421` 含 `orders_emulated`／`is_order_emulated`／`orders_emulated_count` 三方法；glossary A/B 條目引用（163 行）與 glossary.md:28/:194 逐字核實存在。

### 5. 精準度 ✅

- **code block**：EN 0 個／ZH 0 個（機械抽取 fenced blocks）——165 行譯註「本頁無 Python 程式碼塊」宣稱為真，byte diff 平凡成立。
- **表格逐列機械比對**：訂單類型表 9 列全部 cell 級相同（`MARKET`/`MARKET_TO_LIMIT` 的 `-`/`N/A`、其餘 7 列 `✓`＋釋出類型代碼 token 逐字同）；觸發值表 3 列代碼 token（`DEFAULT`/`BID_ASK`/`LAST_PRICE`）逐字同，散文欄為譯文。
- **API／參數名**：`OrderEmulator`、`emulation_trigger`、`OrderFactory`、`TriggerType`、`exec_algorithm_id`、`ExecutionAlgorithm`、`ExecutionEngine`、`ExecutionClient`、`RiskEngine`、`OrderReleased`、`OrderInitialized`、`SubmitOrder`、`OrderEmulated`、`GTD`/`GTC`、`LAST_OR_BID_ASK`、`order.is_emulated`、`orders_emulated(...)`、`is_order_emulated(...)`、`orders_emulated_count(...)` 全部與 EN 逐字一致；全部經 crates/python 側存在性核實（見 R5 節）。
- **關鍵限定詞保全**：「合格的（eligible）」（94 行）、粗體「**且不發 `OrderEmulated` 事件**」（48 行，對應 EN `**without an OrderEmulated event**`）、警示三否定＋一例外（68 行）逐句對應 EN:70-76。

### 6. Signal/Noise ✅

- 導讀（9 行）一段完成機制定位＋節序摘要＋互補頁，與 EN 節序一致，無冗餘。
- 15 行雙語引文（EN 首句 blockquote）為 corpus 既有慣例（orders-advanced 報告同判），不扣分。
- 譯註 5 條各有所指（URL 改寫理由／glossary 詞類依據／本輪語義改版記述／無 code block 聲明＋cache 頁分流／`NO_TRIGGER` 遷移記錄），無填充內容。
- 全檔無重複段落；新術語（撮合核心／立即釋出／合格委託）僅記錄於 receipt 待辦、未私改 glossary——紀律面乾淨。

## R5 獨立對照（本頁核心＝釋出後風控語義重寫；對 EN 獨立複核＋crates 取證，未抄 receipt 結論）

| # | 要點 | 頁面驗證 | 碼取證 | 判定 |
|---|---|---|---|---|
| 1 | 釋出後不重經 `RiskEngine`，改路由至配置的 `ExecutionAlgorithm`／`ExecutionEngine` | 兩句在場：導讀後首段（17 行，主語＝emulator，轉換＋路由兩動作未併句）＋生命週期第 4 步（65 行）；68 行「不經過 `RiskEngine` 的命令檢查」 | `crates/execution/src/order_emulator/emulator.rs:1545-1548`：釋出路徑僅 `send_algo_command`／`send_exec_command`；`send_risk_command`（:1766-1770，`risk_engine_queue_execute`）不出現於釋出路徑；初始提交分流見 `crates/execution/src/order_manager/manager.rs:168-179`（emulation_trigger 有值→`SubmitToEmulator`） | **pass** |
| 2 | 新 warning「emulation 不保證交易前風控檢查」＋exec algorithm 例外句 | 67–68 行：標題警示在場；三否定（直送 `OrderEmulator`／直接釋出不經 `RiskEngine` 命令檢查／勿僅依賴 emulation）＋例外句（執行演算法的 `submit_order` 送經風控引擎）完整 | 事件面：`emulator.rs:1533` `send_risk_event(OrderReleased)` → `:1778-1782` 端點＝`risk_engine_process`（事件處理，非命令驗證）；例外句：`crates/trading/src/algorithm/mod.rs:35`（doc「Spawned orders are submitted through the `RiskEngine`」）＋`:1081/:1198`（`risk_engine_queue_execute`） | **pass** |
| 3 | `emulation_trigger` 停用值＝`None`（段落形）；不支援值＝取消＋記錄錯誤 | 29 行段落形（「保持為 `None`，即可停用本地 emulation」）；33–35 行 warning（取消＋記錄錯誤）；表格 3 列無 `NO_TRIGGER` 行（機械比對） | `emulator.rs:585-593`：非 `Default/BidAsk/LastPrice` → `log::error!("Cannot emulate order: TriggerType ... not supported")` ＋ `manager.cancel_order`；`manager.rs:168`（`is_some()` 才入 emulator） | **pass** |
| 4 | 快取資料段：提交即釋出且不發 `OrderEmulated` 事件 | 43–48 行完整（種子資料來源兩 bullet＋「提交時即釋出（release），**且不發 `OrderEmulated` 事件**」＋無快取則等待） | `emulator.rs:667-686`（"Check if immediately marketable"：提交即 `match_order` 分派釋出）；`OrderEmulated` 事件僅在持有路徑發布（`:719-747`，"Hold in matching core" 後、`OrderStatus::Initialized` 條件下） | **pass** |
| 5 | `MARKET` 釋出 TIF 段（`GTD`→`GTC`）；`TRAILING_STOP_LIMIT` 無限價 warning | 112 行 TIF 段在場（保留原始有效時間、唯 `GTD` 變 `GTC`、市價委託不支援 `GTD`）；114–118 行 warning 在場（含追蹤計算取限價／未成功前保持 emulated／`LAST_OR_BID_ASK` 需 last trade 的例子） | `emulator.rs:1447-1452`（`transform_market_order`：`Gtd => Gtc`，註解 "Market orders reject GTD, so a released GTD order becomes GTC"）；`:1401-1407`（無限價時 `log::warn` "no limit price, will retry on next update"） | **pass** |
| 6 | 轉換細節：`emulation_trigger` 設為 `None`（另一個 `OrderInitialized`）；命令「更新使其描述轉換後委託」 | 92 行第 1 步（另一個 `OrderInitialized` 事件＋設為 `None`）；93 行第 2 步（「更新原始的 `SubmitOrder` 命令，使其描述轉換後的委託（order）」——非「重送」） | `emulator.rs:1486`（`command.order_init = OrderInitialized::from(transformed)`＝原地更新）；轉換建構子不帶 emulation_trigger（`LimitOrder::new_checked` 參數表見 `crates/model/src/orders/limit.rs:88`，`emulator.rs:1424` 傳 `None`） | **pass** |

R5 小結：6/6 pass。本頁宣稱與 `crates/execution`／`crates/trading` 現碼全部相符。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 跨頁矛盾（舊語義殘留） | `ai-analysis/docs-zh/concepts/events/order_emulated.md:36`、`ai-analysis/docs-zh/concepts/events/order_released.md:8`＋`:42` | 三處「釋出（release）→ 再風控」舊語義與本頁 68 行新警示直接矛盾；兩頁對齊停在 `b3fab0b184`（EN 已於 `fab97ca724` 改版）且殘留位於 corpus 自訂導讀／譯註（EN 源無此語義）。屬該二頁自身重對帳範圍，本頁無錯；因互設連結，建議分流登記 |
| 🟢 | 風格（清單標記） | ZH 62–65／92–94 | EN 用全 `1.` Markdown 慣用形，ZH 用顯式遞增編號——渲染等價、語義無差；corpus 兩形並存（orders-advanced 沿用全 `1.`，本頁用遞增） |
| 🟢 | 跨頁詞彙 | `ai-analysis/docs-zh/concepts/orders/index.md:159` | `EMULATED` 狀態行以「模擬」作動詞（「正由 `OrderEmulator` 元件模擬」），本頁依 glossary A 類 emulated 保留英文（動詞亦然，163 行譯註）——同概念跨頁兩式；EN 原文 "is being emulated by" 兩頁同源，非語義矛盾 |

## 改善建議

1. **（🟡）** 將 events/order_emulated.md 與 events/order_released.md 的「再風控」三處殘留登記為該二頁重對帳（`b3fab0b184` → 現行 EN）的必改項：其 corpus 自訂導讀／譯註不會被 EN diff hunk 機械覆蓋，需對齊 worker 手動改寫為「路由至 `ExecutionAlgorithm`／`ExecutionEngine`、風控引擎僅收 `OrderReleased` 事件」語義。
2. **（🟢）** 編號清單風格可於 corpus 慣例文檔擇一固定（沿用 EN 全 `1.` 或顯式遞增），消除跨頁差異；本頁現狀渲染無誤，可不動。
3. 無需變更項：本頁正文六維全過，R5 核心（釋出後風控語義重寫）6/6 與碼相符；譯註 5 條與導讀均為有效信號，維持現狀。

## 機械驗證證據

| 檢查 | 命令 | 結果 |
|---|---|---|
| EN blob hash | `git hash-object docs/concepts/orders/emulated.md` | `aec9551516d3843a8fd30d2fa69ac7ce673065ca`＝檔頭宣稱，逐字相同 |
| EN ref 解析 | `git rev-parse 55c0e82053^{commit}` | `55c0e82053142bce3a5cba4de4221d3929c2d3bc` |
| EN 檔乾淨 | `git status --porcelain docs/concepts/orders/emulated.md` | 空輸出，exit 0 |
| 標題結構 | python 抽取 `^#{1,6} ` 比對 | EN 13／ZH 13（扣除 corpus 三段），層級與順序全同 |
| `:::` 序列 | python 抽取 `^:::` 比對 | EN 7／ZH 7，種類與順序全同（標題警示為譯文，屬預期差異） |
| code fenced blocks | python 抽取 ``` 圍欄 byte diff | EN 0／ZH 0（無程式碼塊，譯註宣稱為真） |
| 表格逐列 | python cell 級比對 | 表 0：3 列代碼 token 全同；表 1：9 列 cell 級全同 |
| 連結解析 | python `os.path` 逐個驗證 | 9 相對路徑全 EXISTS＋1 外部 URL 完整 |
| 錨點 | rg 目標檔標題 | `#environment-contexts` → `docs/concepts/architecture.md:148` 成立 |
| 舊語義殘留（本檔） | `rg "通過正常風控｜重新提交給 RiskEngine｜NO_TRIGGER｜pre-trade｜交易前風控"` 正文 | 正文 0 命中；`NO_TRIGGER` 僅 166 行譯註（遷移記錄，判定合規）；`交易前風控` 命中＝67-68 行新警示本身與 164 行譯註遷移記述 |
| 舊語義殘留（corpus） | `rg "經正常風控｜正常的風控｜重經 RiskEngine｜再經 RiskEngine｜重新提交給風控"` ai-analysis/docs-zh/ | 0 命中（events 二頁的「再風控」變體由人工判讀捕獲，見 🟡） |
| 跨頁狀態表 | rg `RELEASED｜EMULATED` | EN/ZH orders/index.md 行語義與詞彙一致 |
| R5 碼取證 | rg＋Read `crates/execution/src/order_emulator/emulator.rs`、`crates/execution/src/order_manager/manager.rs`、`crates/trading/src/algorithm/mod.rs`、`crates/model/src/orders/limit.rs` | 釋出路徑：emulator.rs:1545-1548；事件面：:1533＋:1778-1782；不支援值：:585-593；立即釋出：:667-686＋:719-747；GTD→GTC：:1447-1452；無限價 warn：:1401-1407；命令更新：:1486；None 停用：manager.rs:168-179＋limit.rs:88；演算法經風控：algorithm/mod.rs:35/:1081 |

> 本報告為 READ-ONLY 檢查：僅寫入本報告檔，未修改任何頁面／glossary／README；working tree 其他並行未提交變更未檢查未觸碰。term_gate／link_check 以 receipt §驗證輸出為準（1823 links／312 B-pairs，exit 0），本檢查未重跑。
