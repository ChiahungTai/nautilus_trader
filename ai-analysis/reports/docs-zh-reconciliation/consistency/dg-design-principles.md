# consistency 六維單檔檢查：dg/design_principles.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/design_principles.md`（全文完整讀取 149 行，非僅 diff）
- EN 對照：`docs/developer_guide/design_principles.md`（201 行）
- 對齊基準：檔頭 `55c0e82053`（v2.0.0rc7）／EN blob `d22480726a234c206fd23ee26e70187eaa226ee5`——兩者機驗屬實且新鮮（見證據節 1、2）
- 檢查日期：2026-10-17 · 依 receipt `receipts/dg-design-principles.md`（W2a 對帳＋吸收 architecture 待分流 3 節）

## 總評

**9.5 / 10 — Gate PASS（0 🔴 / 0 🟡 / 4 🟢）**

工作單四個重點全部機械覆核通過：

1. **吸收 3 節融合無縫**：層次上，設計優先序／可執行的不變量為 H2、資料完整性與失敗帶 2 個 H3——與本頁原生 8 節及 EN 結構同構（H3 僅此一節有）；術語上，品質屬性（quality attributes）、不變量（invariant）、所有權（ownership）、panic、失敗合約等全依 glossary 形，與原生節零形差；敘事上，導讀把 3 節編入「前半核心政策」枚舉（與原生 11 節同一序列、同一分組語），正文無任何「外來節」接縫痕跡。EN 改寫點（可執行的不變量 bullet 3 移除 Rust 特定細節、fail-fast 的 panic/`Result` 清單改概括段、Failure containment 全新）皆照新 EN 譯而非照搬舊譯，與 receipt 處置表逐項相符。
2. **architecture 側對帳屬實**：`rg "待分流"` 於 ZH corpus 僅餘 data/index.md（catalog 拆分案，非本次範圍）與 3 處歷史記錄文字＋本頁譯註自述——architecture 頁本體 0 待分流殘留；其導讀 L9「既有譯文已併入該頁對應節」與譯註 L726「譯文已隨該頁重對齊併入，原『待分流』小節刪除」↔ 本頁譯註 2「譯文自該頁頁尾『待分流』小節吸收重對齊……該小節隨之刪除」，三方表述一致且與檔案現狀相符；architecture L517 反向連結 `design_principles.md#data-integrity-and-failure` 錨點存在（EN L25）。被移除章節的舊錨點（`#design-philosophy` 等 4 個）corpus 0 hit。
3. **Message immutability 重譯語義完整**：新 EN 的全部語義點都在——「訊息生命週期的其餘時間內保持不變」（L86，承接句式反轉）、「生產者在建立當下所報告、觀察、請求或推論」「保留可得的溯源（provenance）」（L91 前半）、「**不可變性並不確立生產者的資訊為真**」（L91）、「**更正需要一筆明確的新紀錄**」（L91 末）；bullet 重組（Determinism＋Reliable replay → 穩定的輸入、Easier debugging＋Better auditability → 除錯與可稽核性）照新 EN 結構譯，非舊譯拼接。金句 blockquote（L83-85）與 EN L96-97 逐字一致。
4. **與 dg/rust.md 語彙一致**：panic 保留原文；「失敗合約」對 rust.md H3「失敗合約示例」（L301）同形，L60 連結 `[Rust 錯誤合約](...#failure-contract-examples)` 忠實映照 EN 連結文字（error contracts）與目標標題（Failure contract examples）的既存差異；「可失敗（fallible）」＝rust.md L291 用形；「監督器（supervisor）」「panic 終止行程」與 rust.md L327（`panic = "abort"`）語義互補不重複（本頁不重述 abort，依 receipt 由 rust.md 承接）；「排空（drain）」「沖刷（flush）」「讓出」與 live.md L165/L280 既有形一致。「失敗圍堵（failure containment）」為本頁新引入詞——每次出現括注、譯註 3 列 glossary 待辦、corpus 無衝突用法（`rg 圍堵` 他頁 0 hit）。

## 六維小節

### 1. 自洽性（9.5/10）

- **三方口徑一致**（吸收敘事）：本頁導讀 L8「其中前三節自架構頁原『設計哲學』章移入」＝本頁譯註 2（三節名列「設計優先序」「資料完整性（data integrity）與失敗」「可執行的不變量（executable invariants）」）＝architecture 導讀 L9／譯註 L726 的「已併入」表述；「前三節」所指＝頁面實際前三個 H2，無歧義。
- **B-term 零裸用**：pcre2 全頁掃描（含標題）——所有權／不變量 0 bare；回呼／後備儲存／對帳／委託／快取／部位／曝險／監督器／訊息匯流排／埠與轉接器／高保證／品質屬性／執行演算法 0 bare；唯一 hit 為 L107「種子控制執行（seed-controlled execution）」複合詞整體括注（種子屬自然化詞，非違規）。與 receipt term_gate「本頁 0 findings」宣稱獨立複驗相符。
- **導讀枚舉＝實際結構**：前半 4 節＋後半 7 節共 11 節，節名與順序逐一對上正文 H2 序列。
- **回測（backtesting）**雖屬 advisory（glossary SKIP_ZH），正文 4 處仍全數括注，僅 H2 標題不帶（glossary L12「標題行豁免」明文允許）。
- 扣分點＝🟢-2（venue 括注兩次，違 glossary「首現可括注一次」字面）與 🟢-4（executable invariant 單複數形差）。

### 2. 矛盾性（10/10）

未發現矛盾。重點複核：

- **fail-fast 確定性行為（L58）vs 受控的非確定性（L105）**：L58 自帶「非確定性輸入仍可能改變結果」限定詞，與 L105「任何確定性保證都必須載明其 binary、平台與輸入條件」互補不矛盾（EN L56-57↔L130-136 同構）。
- **失敗圍堵（L64，隔離已建立則不必停無關元件）vs 失敗後的恢復（L117，不得在可能無效狀態上運作）**：範圍不同——L64 同句即載明「不可信的共享狀態則可能需要停下整個節點」的前提分界，無張力。
- **訊息不可變性 vs L125「元件透過明確的介面與不可變訊息溝通」**：一致；L94「明確地衍生新的本地狀態或新的訊息」是不變性的出口規則，非例外。
- **本頁不重述 panic=abort**（rust.md L327／architecture L495 職責），L58「或行程直接終止」的弱表述與兩頁無矛盾。

### 3. 順序（10/10）

- 11 個 H2＋2 個 H3 與 EN 逐一同序機械對照通過：Design priorities → Data integrity and failure（Invalid operations→Failure containment）→ Executable invariants → Message immutability → Evidence and authority → Controlled nondeterminism → Bounded resource use → Recovery after failure → Domain and integration boundaries → Backtest and live behavior → Queued callback dispatch requirements；ZH 僅插入 corpus 慣例 scaffolding（檔頭→導讀→正文→各節→譯註）。
- 標題層級無跳級（H1→H2→H3）；吸收 3 節落位＝EN 現行位置（導讀「前三節」宣稱與實際相符）。

### 4. 自包含（10/10）

- **14 個唯一連結目標全存在**：9 個 EN 檔案目標（runtime_conformance／callback_dispatch／rust／execution/policies／dst／live／behavioral_models／concepts/architecture／concepts/message_bus）＋`../../glossary.md`→`ai-analysis/glossary.md`、`../../README.md`→`ai-analysis/README.md`（目錄 README 存在，catalog L196 已列本頁 ✅）。
- **7 個錨點全部解析**（逐一 `rg '^#+ '` 對到 EN 標題）：`#data-integrity-and-failure`（dp L25）、`rust.md#failure-contract-examples`（L347）、`architecture.md#crash-only-design`（L503）、`architecture.md#common-core`（L156）、`message_bus.md#message-integrity`（L35）、`live.md#dispatch-priority-and-overload-behavior`（L335）、`runtime_conformance.md#callback-ordering-and-ownership`（L46）。
- **architecture 側殘留檢查**：`rg "待分流" ai-analysis/docs-zh/` → architecture.md 僅 L726 譯註歷史記錄 1 hit（記錄刪除事實，非待搬內容）；被吸收內容（品質屬性六項清單、fail-fast 三組清單、rust 範例）於 architecture.md 正文 0 殘留（全文讀取核對）。
- **舊錨點全 corpus 0 引用**：`rg 'design-philosophy|quality-attributes|assurance-driven-engineering|fail-fast-policy'` → exit 1（0 hit）。
- **跨頁入鏈健康**：corpus 唯一錨點入鏈（architecture L517）解析；無指向本頁不存在錨點的連結。

### 5. 精準（9/10）

- **逐段語義核對通過**（11 節＋2 小節全文對 EN）：含吸收 3 節的全部 EN 改寫點——設計優先序末段三句（EN L21-23）逐句對應；無效操作節「概括段」（EN L59-62，storage 為新增語義碎片）完整；失敗圍堵兩段（EN L66-73）含「working venue orders」→「仍在 venue（交易場所）生效的委託（order）」的限定詞。
- **Message immutability**：首段三句（含 See 句的所有權規則指引）、6 個 bullet 全部語義到位（見總評 3）。
- **金句 blockquote 逐字**：L31-33＝EN L27-29、L83-85＝EN L96-97，verbatim。
- **技術名 spot check**：High Assurance Rust URL、`#message-integrity` 等 7 錨點、panic／failible／drain／flush／fan-out 用語全數對上 EN 與 glossary。
- 扣分點＝🟢-1（L95「更穩健的分散式」缺中心名詞，EN "More robust distribution"）、🟢-3（L135「事件時間點的快取（cache）快照」與 architecture.md L219「事件時間快照」對同一 EN 複合詞 event-time 兩形）；另 L57「診斷資訊」對 EN "Diagnostic context"（context→資訊）為可接受的自然化偏移，不另列。

### 6. S-N（9.5/10）

- ZH 149 行 vs EN 201 行的行數差全因 EN 換行寬度；ZH-only 增量全部有功能：檔頭對齊基準 2 行（drift 追蹤必需）、導讀（前/後半結構圖＋吸收溯源＋3 個互補頁導引，無重複正文）、譯註 4 條（術語裁決記錄＋吸收處置記錄，皆決策證據）、2 個 EN 金句 blockquote（corpus 既定慣例）。
- 導讀單段高密度且零空話；譯註 3（術語待辦清單）偏長但屬 pending glossary 裁決的必要 ledger，非雜訊。
- 無 API 表、無 >5 行範例（全頁無 code）、無版本號/日期流水（檔頭 blob 行為 corpus 慣例）。

## 證據（命令＋exit code＋計數）

1. `git hash-object docs/developer_guide/design_principles.md` → `d22480726a234c206fd23ee26e70187eaa226ee5`（＝檔頭宣稱，exit 0）。
2. `git diff --stat 55c0e82053 -- docs/developer_guide/design_principles.md` → 空輸出（exit 0，EN 對齊基準新鮮）；`55c0e82053`＝"Release Rust crates 0.66.0 and Python package 2.0.0rc7"。
3. `git status --porcelain` → design_principles.md 與 architecture.md 均 M（W2a 未 commit 狀態，符合工單預期）。
4. 連結目標存在性：`ls` 9 個 EN 檔案＋glossary＋README → 全存在（README.md 為 `ai-analysis/README.md`，`../../` 兩級自 developer_guide/ 正確解析）。
5. 錨點：`rg '^## Data integrity and failure|^### Failure contract examples'` 等 7 組 → 全對到標題（行號見自包含維）。
6. `rg "待分流" ai-analysis/docs-zh/` → 6 hit＝data/index.md 3（catalog 案）＋execution/index L546＋architecture L726＋execution/policies L214（歷史記錄）＋本頁 L146（自述）——與 receipt「僅餘 data/index.md 與三處歷史記錄」宣稱一致。
7. B-term 掃描：`rg --pcre2 "所有權(?!（)|不變量(?!（)|..." <本頁>` → 僅 L107 複合詞整體括注 1 hit（自然化詞，非違規）；其餘 0 bare。
8. glossary 對照：fail-fast（L80）、invariant（L82）、ownership（L110，2026-10-17 批次二全 corpus 統一形）、backing store（L88）、callback（L67）、supervisor（L87）、venue（L23「首現可括注一次」）、backtesting（L65）、標題行豁免（L12）——本頁用形全部相符（venue 例外見 🟢-2）。
9. 舊錨點殘留：`rg 'design-philosophy|quality-attributes|assurance-driven-engineering|fail-fast-policy' ai-analysis/docs-zh/` → exit 1（0 hit）。
10. 入鏈：`rg 'design_principles\.md#' ai-analysis/docs-zh/` → 1 hit（architecture L517，錨點存在）；「圍堵」「讓出」corpus 掃描 → 圍堵他頁 0 hit（新詞無衝突）、讓出與 live.md L165/L280 同形。

## 建議

1. **🟢-1 修法（L95）**：「更穩健的分散式」→「更穩健的分散式訊息傳遞」或「更穩健的分散」——EN "More robust distribution" 為名詞短語，現譯缺中心名詞。
2. **🟢-2（L99）**：venue 第二度括注可除——L66 已首現括注，glossary L23 明定「首現可括注一次」；非必改。
3. **🟢-3（L135）**：「事件時間點的快取（cache）快照」→「事件時間的快取（cache）快照」，與 architecture.md L219「事件時間快照」同形（EN 兩頁共用 event-time 複合詞）。
4. **🟢-4（L8）**：導讀「可執行的不變量（executable invariant）」→「（executable invariants）」，與 H2 標題（L68）同形。
5. **跨頁觀察（非本檔評分範圍，歸 overview.md 對帳卡）**：`concepts/overview.md:8` 導讀仍稱 architecture 頁為「結構與設計哲學」——設計哲學已移往本頁，前一份 architecture consistency 報告（建議 4）已列至今未改，建議隨 overview 對帳一併處理。
6. **跨頁觀察（可選，不改亦可）**：architecture 側「已併入」表述用舊節名（品質屬性／保證驅動工程／資料完整性與快速失敗政策），未列新節名對照；本頁導讀與譯註 2 已載明「前三節自架構頁移入」及新節名，雙向可尋，receipt 亦有完整映射——保留現狀可接受。
