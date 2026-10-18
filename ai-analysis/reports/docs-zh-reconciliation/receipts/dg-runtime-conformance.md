# Receipt：developer_guide/runtime_conformance.md 新頁翻譯

- 目標頁：`ai-analysis/docs-zh/developer_guide/runtime_conformance.md`（EN `docs/developer_guide/runtime_conformance.md`）
- 對齊基準：新頁全譯 EN@`55c0e82053`（EN blob `bd643fa52c07da405434a6a63ef9a36fb3ea3f1a`）；EN 141 行 → 譯文 89 行（含導讀與檔頭）
- 頁域要求：runtime 一致性契約——design_principles 已用「runtime 符合規範（conformance）合約」連入本頁（design_principles.md L8/L14/L141），本頁採同詞對為題名與全頁主詞；與 spec_exec_testing 語彙對照見下節
- 工單範圍：新頁＋README 列＋本 receipt（工單明示授權 README 列更新）；禁 commit 已遵守
- 日期：2026-10-18

## 逐節分類→處置

新頁＝全譯（無 A/C 分類）；處置表按 EN 節序：

| 節 | 處置 |
| -- | ---- |
| 標題＋導語三段（定位句／基準解析規則／條目性質宣稱） | 全譯；「點名的測試是原始碼引用，不是測試執行記錄」與「兩者皆不對未來變更構成保證」逐句對位；導讀（zh-only）概述四條目與 testing／spec 測試分工 |
| Evidence and outcome provenance | 全譯；`INFLIGHT_TIMEOUT` 駁回（rejected）／`OrderCanceled`／提交保留（submission retention）三組語彙沿 reconciliation.md L549-552 與 policies.md L190 成稿先例；連結 policies.md#terminal-reconciliation-provenance |
| Callback ordering and ownership | 全譯；「runtime 在少數幾個明確的所有權（ownership）邊界上掌管排程」「跨有界趟次的延續」「扇出（fan-out）」「同時間戳工作」對位 design_principles.md L137-139 既有譯文同族句；實作表 5 列（Dispatch／配置存取／Live 有界排空／Runner／Live node）與代表性檢查 7 bullets 全譯；「該拒絕尚未實作」保留未實作宣稱 |
| Recovery | 全譯；啟動對帳（reconciliation）程序、`perform_startup_reconciliation`、啟動整合測試檢查欄位（數量／價格／交易識別／手續費／部位（position）數量／終態狀態）逐項對位 |
| Overload handling | 全譯；「無界訊息 channel／不對生產端施加背壓／佇列深度上限／節流（throttling）feed」對位 live.md「派發優先順序與過載行為」節成稿語彙 |

術語統計：glossary B 詞出現且逐次括注——符合規範（conformance）／回呼（callback）／委託（order）／成交（fill）／對帳（reconciliation）／所有權（ownership）／部位（position）／後備儲存（backing store）／監督器（supervisor）／事件儲存（event store）／節流（throttling）／在途（inflight）／溯源（provenance，僅標題）；C 詞首現括注——排空（drain）／沖刷（flush）／扇出（fan-out）；A 詞保留——runtime／live／venue／client／production／runner／channel／feed／guard／kernel／panic／trader。

## 重譯要點（本頁最易錯三件事）

- **基準標籤三元組**：EN 用 Historical source baseline／Source baseline／Source reviewed at 三種標籤，且導語以 "unless labeled historical" 交互指涉——三標籤譯名（歷史原始碼基準／原始碼基準／原始碼審查版）須與導語「除非標示為歷史」嚴格對上位，錯一格即破壞節級證據語義。
- **否定與未實作宣稱**：①「啟用必須在接納回呼（callback）之前，拒絕以獨立啟動進行的佇列交付。該拒絕尚未實作。」——最後一句是現況宣稱，漏譯會把缺口讀成已修；②「僅有對帳（reconciliation）旗標無法區分 venue 回報與本地政策解析」——cannot 區分的標的是旗標單獨使用時；③「除非委託（order）從未被接受且要求保留」——unless 條件同時掛兩個限定。
- **Limit 段的三段式收束**（每節 Limit 都是「檢查證不了什麼 → 整合層仍需什麼 → 營運面只有什麼」）：Overload 節最末「佇列監控提供營運訊號，但不會自動節流（throttling）feed 或停止交易」的 without 是不自動、不是不做——與 live.md 無界佇列 warning 的「門檻是營運訊號，不是服務時間保證」同族，語氣不可譯成禁令。

## 新術語待辦（glossary 未收，建議裁決）

- **runtime conformance contract 詞對回補**（工單明列）：glossary B 表 L358 已收「runtime 符合規範（conformance）合約（runtime conformance contract）」但註記「（design_principles 指引語境）」——本頁定稿後該詞對升為本頁頁域詞（標題＋全頁主詞），建議 glossary 註記更新為「design_principles 與 runtime_conformance 頁域」。
- `fatal latch`／`fatal 閂鎖（fatal latch）`：live node 失敗閂鎖語境（callback_dispatch 未譯，本頁為 corpus 首例），建議收錄。
- `callback roots`／`rooted messages`（回呼（callback）根／有根訊息）：銷毀釋放語境，描述性譯法，建議隨 callback_dispatch 頁翻譯一併裁決。
- `admission accounting`（準入計量）：dispatch.rs 準入計量語境；刻意有別於 B 詞「受理順序（admission order）」（adapter 命令執行順序語境），建議 glossary 註記防混。
- `delivery boundary`（交付邊界）、`source baseline`／`source reviewed at`（原始碼基準／原始碼審查版）：描述性，備查不建議立條。
- `submission retention`（提交保留）：沿 reconciliation／policies／live 三頁既有裸用先例，未入 glossary，備查。

## 與 spec_exec_testing 的 conformance 語彙對照

EN spec_exec_testing 全文無 "conformance" 名詞；其 zh 譯文僅在通過準則表用自然動詞「結果**符合** adapter 合約」（spec_exec_testing.md L1417）。本頁「符合規範（conformance）」為名詞 B 詞（對規範的符合狀態），與該動詞用法不同詞類、不衝突；「合約」在本頁限 conformance／dispatch／lifecycle 三個專名複合，spec_exec_testing 的「adapter 合約」為另一專名複合，各自成族。

## 待分流清單

無（新頁，EN 內容無移往他頁者）。

## 未涵蓋變更＝零聲明

EN@`55c0e82053`（blob `bd643fa`）全文 141 行——導語三段＋四節（Evidence and outcome provenance／Callback ordering and ownership／Recovery／Overload handling）——全部翻譯，無略節、無摘要式壓縮；::: directive 與 code block 本頁 EN 無。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1891 link(s) all resolve`，exit=0（corpus 全綠；本頁 27 連結（23 相對＋4 外部 http），12 個相對檔案目標逐一驗存在）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit=1，輸出僅餘 `concepts/backtesting/simulation-modules.md: 「抽取器」（extractor）`——該檔為並行工單未追蹤新頁（git status `??`），非本工單所動；**本頁 0 findings 硬要求已達成**（首跑本頁曾出現導讀「在途」裸用 1 筆，已修為「在途（inflight）逾時」後歸零）。
- 識別字核對：EN/zh 兩側 backtick 識別字排序 diff——EN 46 項全部在 zh 側；zh 側多出 3 項＝檔頭 `55c0e82053`＋EN blob hash（檔頭慣例）＋導讀重提 `reconciliation=true` 一次（zh-only 導讀）。
- hash 核對：EN 兩個 40-hex commit（`46f87cd1…`×2、`16f2163a…`×2）逐字一致。
- 殘留檢查：`rg "nautilus_trader\.(model|common)\."` 本頁零命中（deep-import 譯註項 N/A——新頁）。
- 事實抽查：`crates/live/src/execution/manager.rs` L2044/L2055（`retain_unresolved_submissions`／`RetainUnresolved`）、`crates/live/tests/integration/manager.rs` L7004（`test_inflight_pending_update_generates_canceled`）、`crates/live/src/node/mod.rs` latch 符號在場——譯文點名符號與 working tree 相符（EN@ref 為翻譯權威，working tree 僅佐證）。
- 禁跑 `--drift --en-ref` 已遵守（dirty tree fail-closed，留給主 session commit 後統一驗）。
- 收尾複跑（receipt 定稿前）：link_check `[OK] 1917 link(s) all resolve` exit=0；term_gate exit=1 僅餘 `developer_guide/python_adapters.md` 4 筆（並行工單新落地頁，非本頁）——**runtime_conformance 兩次跑均 0 findings**。corpus 計數由 1891→1917、findings 由 simulation-modules 1 筆變為 python_adapters 4 筆，均為並行工單落地所致（simulation-modules 該筆已被其所属工單修復）。

## 並行變更聲明

工作期間 working tree 有其他並行工單產物：`ai-analysis/docs-zh/concepts/backtesting/simulation-modules.md`（未追蹤新頁，term_gate 唯一殘餘 finding 所在）、`ai-analysis/README.md` 曾在本工單編輯前被並行修改（Edit 前 re-read 後落地，僅改 runtime_conformance 列）。link_check 計數 1891 為含並行新頁後的 corpus 總數；gate 數字若與其他 receipt 不同，歸因於並行變更的計數漂移。README「developer_guide 其餘（21…）」節首計數為表列總頁數（21 列），本工單僅翻狀態列（⬜→✅＋譯文連結），總數不變。
