# dg-design-principles receipt（W2a 尾批 A）

- 頁：`ai-analysis/docs-zh/developer_guide/design_principles.md`（EN `docs/developer_guide/design_principles.md`）
- 對齊：`709d414aa8` → `55c0e82053`（EN blob `d22480726a234c206fd23ee26e70187eaa226ee5`，已寫入檔頭）
- drift：188+/13-（201 行 tier，與工單標示一致）

## 逐節分類→處置（以 EN 新版結構單元為單位，節級就高）

| EN 單元 | 分類 | 處置 |
|---|---|---|
| H1 下引言兩段（runtime conformance contract 指引） | B | 新譯 |
| Design priorities | B | 吸收 architecture 待分流「品質屬性」：六項清單逐字復用；首句按新 EN 敘事重對齊；末段（Performance improvements…optional）新譯 |
| Data integrity and failure（H3 Invalid operations／Failure containment） | B | 吸收 architecture 待分流「資料完整性與快速失敗政策」：首段與三組清單復用；EN 改寫處見待分流搬移處置表；Failure containment 全新譯 |
| Executable invariants | B | 吸收 architecture 待分流「保證驅動工程」：bullet 1/4、首尾段復用；bullet 2 依新 EN 簡化 fuzzer 表述；bullet 3 重譯（EN 語義改寫） |
| Message immutability | C | 整節重譯（節內混合 A context 行＋C 改寫，就高處理），詳 C 類重譯要點 |
| Evidence and authority | B | 新譯 |
| Controlled nondeterminism | B | 新譯 |
| Bounded resource use | B | 新譯 |
| Recovery after failure | B | 新譯 |
| Domain and integration boundaries | B | 新譯 |
| Backtest and live behavior | B | 新譯 |
| Queued callback dispatch requirements | B | 新譯 |

分類統計：**B 類 11 節／C 類 1 節／A 類 0 節**。C 僅 Message immutability 一節（含 3 個未變 bullet——Safer concurrency／ownership boundaries／More robust distribution——文字沿用但整節按 C 重行）。

## C 類重譯要點（Message immutability）

1. **首段句式反轉**：舊 EN「Once a message … is created, its fields must not be mutated」（命令式）→ 新「Messages … are immutable after creation. Their fields remain unchanged **for the rest of the message lifetime**」（陳述式＋新增生命週期語義）。沿用舊譯「一旦建立…不得再變動」會丟失「訊息生命週期其餘時間」的新資訊；已譯「在建立之後即不可變，其欄位在訊息生命週期的其餘時間內保持不變」。
2. **Temporal integrity 語義大改**：舊「preserves what was true when the system emitted it」（系統發出當下為真）→ 新「preserves what its **producer** reported, observed, requested, or inferred at creation time. Preserve the available provenance. **Immutability does not establish that the producer's information is true.** Corrections require an explicit new record.」——新增生產者視角、溯源（provenance）保留、「不可變≠為真」否定語義、更正需新紀錄四件事；照搬舊譯「事件與指令始終是事實記錄，而不是狀態持續漂移的容器」會完全漏掉。
3. **bullet 重組合併**：Determinism＋Reliable replay and simulation → **Stable inputs**（replay 語義併入）；Easier debugging＋Better auditability → **Debugging and auditability**（稽核語義改為「收到/建立了什麼、何時、做了什麼」的調查能力表述）。兩處合併都有語義增刪，不可兩條舊譯拼接。

## 待分流搬移處置表（AC：architecture.md「## 待分流」3 節吸收）

| 待分流節 | 去向 | 處置 |
|---|---|---|
| 品質屬性（quality attributes） | 設計優先序 | 六項清單逐字復用（EN 六項不變）；首句重對齊（舊「架構決策往往是在多個優先事項之間取捨」→ 新「設計決策會大致依下列順序衡量」）；末段三句全新譯 |
| 保證驅動工程（assurance-driven engineering） | 可執行的不變量（executable invariants） | 首段／bullet 1／bullet 4／尾段／延伸閱讀復用；bullet 2 依新 EN 將「模糊測試（fuzzing / differential fuzzing）器（fuzzer）」簡化為「模糊測試器（fuzzer）」；**bullet 3 重譯**——EN 從「Rust 所有權與型別系統、`Result` 介面、panic 即 abort」改為「以型別與明確失敗合約落實所有權與狀態不變量」，Rust 特定細節已移除 |
| 資料完整性（data integrity）與快速失敗（fail-fast）政策（含 3 個 H4＋金句 blockquote＋rust 範例） | 資料完整性（data integrity）與失敗（含 H3 無效操作／失敗圍堵（failure containment）） | 首段與金句 blockquote 復用；H4「快速失敗原則」→H3「無效操作」：首句與三組清單（4+4+4）逐字復用（EN 僅句式微調語義不變）；H4「適用時機」panic/`Result` 清單 EN 已刪→概括段重譯（復用「網路／業務驗證／使用者輸入」語義碎片，新增 storage）；「Unrecoverable invariant violations stop the operation or process」句＝crash-only 原第 6 條 fail-fast bullet 的承接句（architecture receipt 判定）；H4「範例情境」rust code block EN 已刪→**不搬**；末兩段（核心型別貫徹／panic=abort）EN 已刪→**不搬**（panic=abort 資訊由 rust.md 承接）；H3 Failure containment 全新譯；crash-only 附註隨小節刪除（語義已由概括段承接，記錄於此） |

architecture.md 同步：刪除「## 待分流」整節（僅當 3 節全歸位——已滿足）；導讀與譯註的「暫存待分流」表述改為「已併入」（與 execution/index↔policies 先例形式一致）；corpus 殘留 `rg "待分流"` 僅餘 data/index.md（catalog 拆分案，非本次範圍）與三處歷史記錄文字。

## 新術語待辦（glossary 未收，禁自改，待裁決）

- 中譯＋括注：runtime conformance contract（runtime 符合規範（conformance）合約）、callback dispatch contract（回呼（callback）派發合約）、failure containment（失敗圍堵（failure containment））、message immutability（訊息不可變性（message immutability），沿用本頁先例）、temporal integrity（時序完整性）、dead-letter（死信（dead-letter））
- 中譯首現括注：activation criterion（啟用準則）、error surface（錯誤介面）、fallible（可失敗）、rollout（上線）、drain（排空）、flush（沖刷）、fan-out 單獨形（扇出（fan-out）——glossary 僅收 nested fan-out）、rejection 泛指形（譯「拒絕」，glossary rejected 條為 OrderRejected 語境）

## 未涵蓋變更＝零聲明

本工單僅動 `ai-analysis/docs-zh/developer_guide/design_principles.md`、`ai-analysis/docs-zh/concepts/architecture.md`（待分流清理）＋本 receipt。EN／README／glossary／其他頁零變更。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1816 link(s) all resolve`，exit=0（baseline 1797；+19 歸因＝本頁 +14（新頁 19 連結−舊頁 5）−architecture 待分流刪 2＋並行 worker 頁 +7，見並行聲明）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 首跑 `[FAIL] 10 bare B-term occurrence(s)`（全在本頁：訊息不可變性×2、資料完整性×1、不變量×2、所有權×1、後備儲存×1、回呼×3——B 詞每次出現皆須括注）；逐項修復（含「回呼派發合約」複合詞改「回呼（callback）派發合約」）後複跑 `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0
- 收尾複跑（本 receipt 落盤前最終 state）：link_check `[OK] 1818 link(s) all resolve` exit=0；term_gate exit=1 但 22/22 findings 全在 `concepts/orders/advanced.md`（並行 worker 寫入中頁面，含其 +2 連結）——**本頁 0 findings**，依模板「他頁預存 findings 歸因＝非本頁」記錄續行
- 標題結構對照：EN 11 個 H2＋2 個 H3 ↔ ZH 正文 11+2 逐一對應（ZH overlay 另有導讀／正文／譯註）
- 金句 blockquote 逐字核對 EN（data integrity 段 EN L27-29、message immutability 段 EN L96-97）一致；本頁 EN 無數字／公式／code sample（範例情境已隨 rc7 移除）
- EN 連結目標存在性：runtime_conformance.md、callback_dispatch.md、execution/policies.md、dst.md、live.md、behavioral_models.md 均在；錨點 `rust.md#failure-contract-examples`（H3 L347）、`architecture.md#crash-only-design`、`architecture.md#common-core`（H3 L156）、`live.md#dispatch-priority-and-overload-behavior`、`runtime_conformance.md#callback-ordering-and-ownership`（H2 L46）均驗存在
- 禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為，遵模板未跑）

## 並行變更聲明

工作期間 git status 顯示並行 worker 修改中：`concepts/actors.md`、`concepts/options.md`、`concepts/positions.md`、`concepts/rust.md`（各自 receipt：actors.md／options.md／positions.md／rust-concepts.md，同波 W2a 尾批），收尾複跑時另見 `concepts/orders/advanced.md` 寫入中（term_gate 22 findings 與 link_check +2 均歸因該頁）。本工單未觸碰該五頁。

## 模板反饋

1. term_gate「B 詞每次出現皆須括注」與寫作者「首現括注」直覺衝突，且複合詞括注位置易踩雷——本頁首跑 10 findings 中 3 個來自複合詞「回呼派發合約（callback dispatch contract）」（須寫成「回呼（callback）派發合約（callback dispatch contract）」才過 gate）。建議模板步驟 2 補一句「B 詞每次出現皆須括注（非僅首現）；複合詞內的 B 詞成分單獨括注」，減少一輪 gate 修復迭代。
