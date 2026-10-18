# consistency 六維單檔檢查：logging.md

## 文檔品質檢查報告
**檔案**: `ai-analysis/docs-zh/concepts/logging.md` | **評分**: 97/100

檢查基準：全文完整讀取（463 行，非 diff）；對照 EN 原文 `docs/concepts/logging.md`（443 行）；W2a 變更形態以 `git diff HEAD` 機械確認（working tree 52 insertions／21 deletions，ZH 檔為未 commit 狀態）；10 個 code block 以腳本逐位元組比對 EN（10/10 相同、90 內容行）；殘留掃描（舊宣稱精確片語＋廣義詞）rg 機械執行（本檔 0 命中）；工單指定的跨頁對照對象（`ai-analysis/docs-zh/concepts/backtesting/execution-flow.md` 關閉語義節、`ai-analysis/docs-zh/concepts/live.md` 錯誤時關閉節 420-462、`ai-analysis/docs-zh/concepts/backtesting/apis-and-runs.md` 錯誤時關閉節 149-168、`ai-analysis/docs-zh/concepts/dst.md` 日誌相關節、`ai-analysis/docs-zh/concepts/index.md` 日誌條目）相關節完整讀取，EN 對應節（`docs/concepts/live.md` 547-575、`docs/concepts/backtesting/apis-and-runs.md` 190-211、`docs/concepts/dst.md` 556-570、`docs/concepts/index.md` 115-117）同步對照；對外連結 13 條（含 2 個 `#shutdown-on-error` 錨點、2 個同頁改寫錨點）逐條解析；R5-lite 三項獨立對 EN 自驗（見各維節與結論）。檢查日期：2026-10-18。

### 0. 對齊宣稱機械驗證（前置）

- 檔頭宣稱 EN blob `e38c47cbbd38caa1ad326b7c100b6b22ef8bdb1d`：`git hash-object docs/concepts/logging.md` 實算 `e38c47cbbd38caa1ad326b7c100b6b22ef8bdb1d` 完全一致；`git status --short docs/concepts/logging.md` 無輸出（乾淨）；`git diff 55c0e82053 HEAD -- docs/concepts/logging.md` 為 0 行——對齊 commit 以來 EN 零 drift，freshness 宣稱準確（檔頭同時宣稱最後對齊 `55c0e82053`）。
- code block：10/10（mermaid 架構圖 44 行／python 節點配置 15 行／bash `NAUTILUS_LOG` 範例 1 行／python 僅元件配置 8 行／bash log_components_only 範例 1 行／bash OKX 模組過濾 2 行／python `init_logging` 12 行／python `init_tracing` 3 行／bash `RUST_LOG` 2 行／tracing 輸出樣本 2 行）與 EN **逐位元組相同**，合計 90 內容行——writer「90 行全同」宣稱復驗屬實。
- 舊語義殘留掃描（本檔 0 命中為過）：「避免格式化瓶頸」／「不受格式化拖累」／「高效能子系統」／`:::info` 舊 directive 精確掃描 0 命中；廣義詞「瓶頸」／「拖累」／「高效能」全頁掃描亦 0 命中——diff 證實舊導言（「使主執行緒不受日誌格式化與檔案 I/O 拖累」「避免日誌字串格式化或檔案 I/O 操作造成的潛在瓶頸」「以 Rust 實作的高效能日誌子系統」）已整段替換，directive 已 `:::info`→`:::tip`。
- W2a 變更形態屬實（diff 逐項核對）：導言 C 類重譯（雙面陳述）、正文首段去「高效能」、架構 bullet 主語改 NautilusTrader、檔案日誌新增 `:::warning`（初始化失敗）與沖刷段（100 毫秒）、輪替新增「備份檔管理」第三 bullet（上限範圍）與「輪替失敗」整塊、命名慣例新增副檔名取代 bullet、「Python 回呼（callback）例外」全新 H2 節（17 行）、`LogGuard` 粗體強調隨 EN、三處粗體標題冒號全形化、譯註新增第三條（跨頁錨點）。

### 1. 自洽性 ✅（工單重點語彙全過）

- **日誌輪替（log rotation）**：全頁 23 處「輪替」零變體（無「旋转／旋轉」），涵蓋大小輪替／日期輪替／不輪替／輪替失敗／輪替檔名；glossary C 表（glossary.md:400-401）已登錄「日誌輪替（log rotation）」，譯註 bullet 4 宣稱與 glossary 一致。
- **日誌等級（log level）**：8 行使用「日誌等級」，無「日志等級／記錄等級」競爭詞；配置清單「最低 `LogLevel`」（105-106 行，EN "Minimum"）與規格表「最高等級」（239-240 行，EN "Maximum"）方向詞與 EN 逐處對應，無混用。
- **沖刷（flush）**：5 處全「沖刷」（134-135 沖刷段、376 最後 guard 沖刷並同步、450 Windows 節、458 譯註），無「沖洗／刷新」變體；glossary C 表登錄「沖刷（flush）」。
- **備份上限**：「備份」4 處自洽——「最大備份日誌檔數」（108）→「五個備份檔」（150）→「**備份檔管理**」塊（159-162）；「上限」語鏈一致：大小上限（146、152、158）→此上限僅適用於當前行程（162），同一「limit」概念全頁一詞。
- **回呼（callback）**：10 處全帶「（callback）」括注（PCRE 負向環視掃描裸「回呼」0 命中），新節 6 個語境（order／position／market-exit／data／timer／事件回呼）括注密度一致。
- **基礎詞**：執行緒 14／行程 5 零變體；寫入器 3 處一致（stdout/stderr 寫入器、檔案寫入器）；「派發」2 處（329、334）與 live.md 譯註及 execution 家族（glossary C：dispatch＝派發）一致；「惰性（lazy）」130、251 兩處同構。
- 「保持最新」（tailed log stays current）、「遺失已緩衝或已排入佇列的行」（135）與 LogGuard 節「突然終止仍可能遺失緩衝中的日誌」（381）、Windows 節「延後的 drop 可能導致日誌截斷」（451）三處資料遺失語義同向互證，皆忠實 EN 對應句。

### 2. 矛盾性 ✅（工單重點：導言新主張與後文、跨頁 `shutdown_on_error`）

- **導言雙面陳述 ↔ 後文細節互證（頁內）**：導言「讓日誌輸出 I/O 離開呼叫執行緒（訊息引數仍在事件排入佇列前於呼叫執行緒格式化）」（8 行）與正文 15-16 行逐義相同，並與架構 bullet「NautilusTrader 將所有日誌事件經由 MPSC channel 送往專屬執行緒，因此日誌的 I/O 操作不會阻塞主執行緒」（85 行，EN 72-73）互證一致——I/O 在專屬執行緒、格式化在呼叫執行緒，兩面並存無矛盾；「事件排入佇列」的佇列即架構節的 MPSC channel，語義鏈閉合。舊宣稱（格式化不拖累主執行緒）已全頁清除（見第 0 節）。
- **沖刷時序頁內互證**：檔案日誌節「大約每 100 毫秒…沖刷到作業系統，但不同步到磁碟」（134）與 LogGuard 節「計數器歸零時…沖刷**並同步**」（376）、Windows 節「drop 最後一個 guard 正是沖刷並同步…的動作」（450）互補不矛盾——週期性沖刷（無 sync）與最終沖刷＋sync 是 EN 原文的並存結構，ZH 各自忠實。
- **跨頁 `shutdown_on_error`（工單重點）**：本頁 332-334 行「在回測引擎或 live 節點配置中啟用…該請求會在 runtime 下一次檢查關閉時生效，而非中斷當前的事件派發」與三頁語彙逐項對齊——live.md:424「live 事件迴圈**下一次檢查關閉時**，kernel 便發布 `ShutdownSystem` 命令」（EN 547-551）；apis-and-runs.md:163「回測迴圈**觀察到此請求後**，會停止 trader 與各引擎」（EN 201）；execution-flow.md:192 將 `BacktestEngine::end()` 與 `shutdown_on_error` 配置明確區分（「有別於」）——本頁「正常關閉」措辭與 apis-and-runs「請求一次正常的關閉」（EN "request a normal shutdown"）一致。潛在張力點查證無矛盾：live.md:459／apis-and-runs.md:241 說 `shutdown_on_error` 只觀察 **Rust `log` 記錄**、Python `logging.error(...)` 不觸發——本頁新節所述 Python 回呼錯誤正是**經 Nautilus Rust logger** 以 `ERROR` 記錄（326-327 行「這些記錄以發出事件的 Rust 模組作為其元件」），落在 Rust log 記錄範圍內，兩頁互補而非矛盾。
- **dst 頁語彙**：dst.md:552「日誌子系統透過 `std::thread::Builder` spawn 寫入執行緒並使用 `std::sync::mpsc`」與本頁 15 行「核心 logger 在獨立執行緒中運行，使用…（MPSC）channel」同一機制兩種粒度（實作細節 vs 使用者視角），語義同向；dst.md:469「日誌寫入執行緒在模擬下被 cfg 閘排除」不涉本頁主張。dst 頁「例外」用語（181 行 hook 例外形式）與本頁「例外（chained exceptions）」同詞無衝突。
- index.md:110「以 Rust 實作的高效能日誌」與本頁精確雙面主張的軟張力：經查 EN index.md:117 現文即 "High-performance logging"——ZH index 忠實鏡像其 EN 源，屬 EN 兩源自身措辭差異（概覽級形容 vs 內文精確化），非 ZH 缺陷，詳問題清單 🟢-3。

### 3. 順序 ✅

- EN 全部 8 個 H2 內容節在本頁 1:1 存在且順序一致：Architecture→架構（31）、Configuration→配置（87）、**Python callback exceptions→Python 回呼（callback）例外（319，新節插位與 EN 310 完全一致：Log colors 之後、Using a logger directly 之前）**、Using a logger directly→直接使用 logger（336）、LogGuard: managing log lifecycle→LogGuard：管理日誌生命週期（365）、Tracing subscriber for external Rust libraries→外部 Rust 程式庫的 tracing subscriber（387）、Platform-specific considerations→平台特定考量（445）、Related guides→相關指南（461）。
- H3/H4 層級與順序全同：Configuration 下 Standard output logging→標準輸出日誌（118）、File logging→檔案日誌（122；H4 Log file rotation→日誌檔案輪替 144、Log file naming convention→日誌檔案命名慣例 166）、Component log filtering→元件日誌過濾（199）、Environment variable configuration→環境變數配置（226）、Components-only logging→僅元件日誌模式（255）、Module path filtering (Rust only)→模組路徑過濾（僅 Rust）（279）、Log colors→日誌顏色（312）；LogGuard 下 Reference counting implementation→參考計數實作（370）；tracing 下 Enabling the subscriber→啟用 subscriber（393）、Filtering with RUST_LOG→以 RUST_LOG 過濾（403）、How it works→運作原理（414）；Platform 下 Windows shutdown behavior→Windows 關閉行為（447）。無跳級、無缺漏。
- `:::` directive 序列 8 組逐一對應且開閉成對：ZH tip(27)／warning(128)／note(250)／tip(296)／note(301)／warning(306)／tip(436)／note(441) ↔ EN tip(14)／warning(117)／note(245)／tip(287)／note(291)／warning(296)／tip(422)／note(427)；首 directive `:::info`→`:::tip` 變更屬實，`:::info` 殘留 0（第 0 節）。
- ZH 增設節位置與 sibling 頁模板一致：導讀（6）、正文（10）、譯註（453，倒數第二 H2）。

### 4. 自包含 ✅

- 對外連結 13 條全數解析：同頁 EN 原文自指（3）；`../../glossary.md`／`../../README.md`→`ai-analysis/glossary.md`／`ai-analysis/README.md` 實存（4）；architecture.md×2（8、463）實存；Vector `https://github.com/vectordotdev/vector`（28）完整；API Reference 絕對 URL×2（101、358）完整且帶 `#nautilus_trader.common.LoggerConfig` 錨點（站內絕對連結改寫為完整 URL，譯註 bullet 1 登記為家族慣例）。
- **新節 `shutdown_on_error` 錨點（工單重點）**：`../../../docs/concepts/backtesting/apis-and-runs.md#shutdown-on-error`→EN apis-and-runs.md:190 `## Shutdown on error` 實存；`../../../docs/concepts/live.md#shutdown-on-error`→EN live.md:547 `## Shutdown on error` 實存——兩目標均以原文路徑＋EN 錨點形式（譯文標題為中文、GitHub 式錨點不匹配的既定裁決，譯註 bullet 3 登記為 execution-flow 頁同款慣例）。
- 同頁錨點改寫：`#log-file-rotation`／`#log-file-naming-convention`→原文路徑＋錨點（142 行），EN logging.md:134／160 標題實存（譯註 bullet 2，event_sourcing 頁同款）。
- 譯註宣稱逐條屬實：bullet 1＝101、358 行實查；bullet 2＝142 行；bullet 3＝332-333 行；bullet 4＝glossary 查證（guard／channel／MPSC＝A 表 33-34 行、tracing／tracing subscriber＝38 行；沖刷／日誌輪替／日誌等級／參考計數／直譯器＝C 表 400-401 行登錄在案）；bullet 5＝10/10 code block 逐位元組比對自動成立。
- 本頁為 corpus 葉節點（其他 ZH 頁無 inbound 連結；concepts/index.md:108-110 以描述性條目呈現、不逐頁連結，為該頁既定格式）——無孤兒錨點議題。

### 5. 精準度 ✅（含 R5-lite 三項獨立對照）

- **R5-lite 1（導言 C 類重譯）PASS**：EN 5-7 "This moves log output I/O off the calling thread. Message arguments are still formatted on the calling thread **before the event is queued**." → ZH 15-16「這讓日誌輸出的 I/O 離開呼叫執行緒；但訊息引數**在事件排入佇列前**，仍在呼叫執行緒上格式化」——時點限定（before the event is queued）逐字保留；雙面陳述兩面俱全（I/O 移出＋引數格式化仍在呼叫執行緒）；"still" 譯「仍」並以「但」顯化對比（EN 以 still 隱含對比，語義等值）；導言 8 行括注複述（「訊息引數仍在事件排入佇列前於呼叫執行緒格式化」）兩面亦俱全。EN blockquote（18-20 行）同步更新為新 EN 原文（diff 證實舊文 "This design ensures that the main thread remains performant, avoiding potential bottlenecks…" 已替換）。
- **R5-lite 2（新節 `shutdown_on_error` 行為敘述）PASS**：EN 319-325 對 ZH 329-334 逐義核對——預設行為："By default, the runtime continues dispatching events"→「預設情況下，runtime 會繼續派發事件」（即預設不啟用關閉）＋"It does not roll back work the callback completed before raising"→「不會回滾…在拋出例外前已完成的工作」；作用範圍："in the [backtest engine] or [live node] configuration"→「在回測引擎或 live 節點配置中啟用」（兩連結目標實存，見第 4 節）；生效時點："takes effect when the runtime next checks for shutdown, rather than interrupting the current event dispatch"→「會在 runtime 下一次檢查關閉時生效，而非中斷當前的事件派發」——三要素（預設、範圍、時點）零偏離；記錄等級敘述（order／position／market-exit／data／timer 回呼 `ERROR`、Rust 模組作為元件、traceback＋chained exceptions、fallback 到型別與訊息）逐句對 EN 310-317 等值。
- **R5-lite 3（File logging 兩新段＋輪替兩新塊）PASS**：逐段對 EN——(a) `:::warning`（EN 117-121 ↔ ZH 128-132）：初始化失敗條件（目錄無法建立或檔案無法開啟）、節點不啟動、純 Rust 執行檔回報錯誤並僅以主控台日誌續行，三句等值；(b) 沖刷段（EN 123-125 ↔ ZH 134-135）：approximately 100 ms→「大約每 100 毫秒」、without syncing to disk→「但不同步到磁碟」、tailed→「以 `tail` 追蹤」、stays current→「保持最新」、Blocking console output can delay a flush→「阻斷的主控台輸出可能延後沖刷」、"can **still** lose lines that are buffered **or queued** for the logging thread"→「**仍**可能遺失**已緩衝或已排入日誌執行緒佇列**的行」，全要素保留；(c) 備份上限範圍 bullet（EN 154-155 ↔ ZH 162）：「此上限**僅**適用於當前行程輪替所產生的檔案」（「僅」顯化 EN 上下文隱含的限制語義）＋早前執行檔案不刪＋`logrotate` 外部工具跨重啟保留，等值；(d) 輪替失敗塊（EN 156-158 ↔ ZH 163-164）：例（無法開啟新檔）、續寫當前檔、下一個大小或日期邊界重試，三要素俱全。
- **API 名／格式字串**：`shutdown_on_error`、`file_rotate`、`file_name`、`stdout_level`／`fileout_level`、`component_levels`、`log_components_only`、`clear_log_file`、`init_logging`／`init_tracing`、`LogGuard`、`NAUTILUS_LOG`／`RUST_LOG`、`LoggerConfig`／`FileWriterConfig`／`LiveNodeConfig`／`BacktestEngineConfig` 全程 code font 保留原文；檔案命名格式字串與範例（`{trader_id}_{%Y-%m-%d_%H%M%S-%3f}_{instance_id}.{log|jsonl}`、兩個 `TESTER-001_…` 範例、`my_custom_log*` 三條）與 EN 逐字元相同；規格表 7 列鍵名 byte-identical。
- 語義抽查：日期輪替 bullet 主語補「logger」（82 行 hunk，隨 EN 146-147 句構）、「Named exactly as provided」→「與所提供的一字不差」、"much like Python's built-in `logging` API"→「與 Python 內建 `logging` API 非常相似」——零偏離。

### 6. Signal/Noise ✅

- High Signal 充分：導讀一段完成本頁定位且與實際節構逐項對映（含新節「Python 回呼（callback）例外的記錄行為與錯誤後關閉」插位正確）；導言雙面陳述是不可從 API 推得的行為契約（格式化仍在呼叫執行緒＝對高頻路徑有實際成本含義），全數保留且舊錯宣稱清除；檔案日誌失敗語義（節點不啟動、Rust binary 降級續行）與資料遺失邊界（沖刷時序、突然終止、Windows 延後 drop）為 live 交易可用性相關高價值內容；`shutdown_on_error` 生效時點（下一次檢查關閉、非中斷當前派發）是跨頁一致的行為契約。
- 譯註五條皆高價值且經本報告逐條複驗屬實（URL 改寫、錨點改寫×2、glossary 裁決、code block parity）——無流水帳。
- Low Noise 控制良好：表格逐欄譯且鍵名／API 名／enum 保留原文；code block 為 EN 逐字鏡像；4 處 EN blockquote（18-20、292-294、362-363、384-385）為 docs-zh 成文慣例（normative 語句標記；strategies 頁 13 行、message_bus 頁 3 行、live 頁 1 行同款）。
- 引用語法：全部 `[描述](path)` 形，無裸 URL、無損壞語法。

### 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 自洽（跨頁） | 325 | "component identity" 譯「元件識別」——corpus 對 identity 慣用「身分」（networking:340 憑證／客戶端身分、actors:9 runtime 身分、event_sourcing:152-156 訊息身分），且本頁「識別碼」已用於 identifier（175、177 行），identity／identifier 兩概念在家族層尚未分化。頁內僅此一處、無頁內衝突，語義可解。 |
| 🟢 | S-N（頁內） | 243 | 規格表列 `` `log_components_only`| `` 缺 pipe 前墊空白（其餘 6 列皆有），markdown 渲染結果相同，純源碼格式不一致。v1 既有（本波 diff 未觸及該行）。 |
| 🟢 | 矛盾（跨頁，EN 源） | —（vs index.md:110） | concepts/index.md:110「以 Rust 實作的高效能日誌」與本頁精確雙面主張有概覽級軟張力；經查 EN index.md:117 現文即 "High-performance logging"——ZH index 忠實鏡像 EN 源，屬 EN 兩源自身措辭層級差異（行銷級形容詞 vs 內文精確化），非 ZH 缺陷，不需本頁動作。 |

### 改善建議
1. （🟢 可選）325 行「元件識別」改「元件身分」並與 corpus（networking／actors／event_sourcing）對齊，或登記 glossary 家族調和項統一 identity＝身分／identifier＝識別碼的分化；未調和前現狀無語義風險。
2. （🟢 可選）243 行表格補齊 pipe 前墊空白，與同表其餘列格式一致（純 cosmetic，可在下次觸及該表的對齊波順帶處理）。
3. （🟢 觀察）index.md 與 logging.md 的「高效能」措辭層級差異跟隨 EN 兩源，待 EN upstream 收斂後隨 index 頁對齊波處理即可，勿在本頁單邊改動。

### 機械驗證證據表

| # | 命令 | 結果 | exit |
| --- | --- | --- | --- |
| 1 | `git hash-object docs/concepts/logging.md` | `e38c47cbbd38caa1ad326b7c100b6b22ef8bdb1d`＝檔頭宣稱 blob，一致 | 0 |
| 2 | `git status --short docs/concepts/logging.md` | 無輸出（EN 檔乾淨，僅 ZH 檔 ` M`） | 0 |
| 3 | `git diff 55c0e82053 HEAD -- docs/concepts/logging.md \| wc -l` | 0——對齊 commit 後 EN 零 drift | 0 |
| 4 | `uv run --project python --no-sync python .agent-tmp/logging-codeblock-diff.py`（逐位元組比對 10 組 fenced block） | `10/10 blocks byte-identical, 90 content lines total`（mermaid 44／py 15／bash 1／py 8／bash 1／bash 2／py 12／py 3／bash 2／plain 2） | 0 |
| 5 | `rg -n "避免格式化瓶頸\|不受格式化拖累\|高效能子系統\|:::info" ai-analysis/docs-zh/concepts/logging.md` | 0 命中（舊宣稱＋舊 directive 清除） | 1 |
| 6 | `rg -n "瓶頸\|拖累\|高效能" ai-analysis/docs-zh/concepts/logging.md` | 0 命中（廣義殘留掃描） | 1 |
| 7 | `rg -n "^#{1,4} " …`（EN／ZH 各自） | EN 8 個內容 H2＋ZH 1:1 同序；新節插位 EN 310 ↔ ZH 319 一致 | 0 |
| 8 | `rg -n "^:::" …`（EN／ZH 各自） | 兩側 8 組 tip/warning/note 序列完全一致（見第 3 節行號） | 0 |
| 9 | `rg -n "shutdown_on_error" ai-analysis/docs-zh/concepts/{live,backtesting/apis-and-runs,backtesting/execution-flow}.md` | live 4 處、apis-and-runs 5 處、execution-flow 1 處——語彙與本頁一致 | 0 |
| 10 | `rg -n "^#+ .*[Ss]hutdown" docs/concepts/backtesting/apis-and-runs.md docs/concepts/live.md` | `## Shutdown on error` 分別在 190／547 行——`#shutdown-on-error` 錨點目標實存 | 0 |
| 11 | `git diff --numstat HEAD -- ai-analysis/docs-zh/concepts/logging.md` | `52 / 21`（W2a 變更形態，hunk 逐項核對見第 0 節） | 0 |
| 12 | `ls ai-analysis/glossary.md ai-analysis/README.md docs/concepts/architecture.md docs/concepts/backtesting/apis-and-runs.md docs/concepts/live.md` | 全部實存（相對路徑解析） | 0 |

### 結論
六維全數通過；無 🔴、無 🟡、3 個 🟢（1 個跨頁字級調和項＋1 個 v1 既有源碼格式點＋1 個 EN 源衍生的跨頁觀察）。工單重點全數過關：導言「輸出 I/O 移出呼叫執行緒、引數仍在進佇列前於呼叫執行緒格式化」的雙面陳述與後文（架構 bullet、MPSC 佇列語義鏈）互證無矛盾，舊「格式化瓶頸避免」宣稱全頁清除；新節 `shutdown_on_error` 與 execution-flow／live／apis-and-runs 三頁語彙（正常關閉、下一次檢查關閉、觀察請求）逐項一致且與「Rust log 記錄 vs Python `logging.error()`」邊界互補不矛盾；H2-H4 與 EN 1:1 含新節插位、directive 序列一致且 `:::info`→`:::tip` 無殘留。機械基礎紮實：EN blob 實算一致零 drift、10/10 code block 90 行逐位元組相同、新節兩錨點目標實存、13 條對外連結全解析、譯註五條宣稱全數複驗屬實。R5-lite 三項（導言重譯、新節行為敘述、檔案日誌／輪替新段）全數 PASS。可過 gate。

---

*本報告為 READ-ONLY 檢查產出：僅寫入本報告檔，未修改任何頁面／glossary／README；`ai-analysis/docs-zh/concepts/logging.md` 的未 commit 狀態為交付常態，working tree 其他頁的並行未提交變更依工單不檢查不修改。機械驗證暫存輸出位於 `.agent-tmp/`（logging-codeblock-diff.py／.out／logging-zh-diff.txt），供 full 複驗。*
