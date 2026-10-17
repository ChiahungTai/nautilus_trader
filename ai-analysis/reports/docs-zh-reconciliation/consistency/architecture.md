# consistency 六維單檔檢查：concepts/architecture.md

- ZH 頁：`ai-analysis/docs-zh/concepts/architecture.md`（全文完整讀取 845 行，非僅 diff）
- EN 對照：`docs/concepts/architecture.md`（754 行）
- 對齊基準：檔頭 `55c0e82053`（v2.0.0rc7）／EN blob `e0236d15a37f248a773c6c2d5cb2c93e0a919ab2`——兩者機驗屬實且新鮮（見證據節 1、2）
- 檢查日期：2026-10-17 · 依 receipt `receipts/architecture.md`（W2a 對帳＋結構重構）

## 總評

**9.2 / 10 — Gate PASS（0 🔴 / 1 🟡 / 2 🟢）**

工作單四個重點全部機械覆核通過：

1. **待分流 3 節**：banner＋三個「（EN 新位置：…）」標示齊備，頂部 banner 的三個節名（Design priorities／Executable invariants／Data integrity and failure）全部存在於 EN `design_principles.md`；唯一問題是第三節子 banner 誤名一個 H3（→ 🟡-1）。
2. **crash-only 搬遷連貫**：ZH H2 位置＝EN（Messaging 之後、Framework organization 之前）；「恢復行為」5 條＝EN（fail-fast 條已隨 EN 移除）；互補連結正確改指 `design_principles.md#data-integrity-and-failure`（錨點存在）；被移除的 fail-fast 原則條去向由待分流附註（L843-845）記錄，git 歷史證實與舊 EN Principles 清單第 6 條逐字對應。
3. **deterministic-ordering 殘留**：執行緒模型節（L464-491）無任何確定性定序宣稱（與 EN 同步）；全頁「確定」僅 L810 待分流舊文——該 bullet 在新 EN `design_principles.md:56-57` 亦逐字保留，非殘留錯誤。
4. **mermaid 7 圖**：逐圖 byte-identical diff，7/7 IDENTICAL（含圖節點、label、邊、狀態轉移全文）。

## 六維小節

### 1. 自洽性（9/10）

- **三方口徑一致**：導讀 L9「既有譯文暫存於頁尾『待分流』」↔ 譯註 L726「譯文暫存『待分流』」↔ 頁尾 banner L740-743 本身，三處對待分流的存在理由、去處（design_principles 頁）、刪除條件（「譯文頁完成重對齊後搬移併入該頁，屆時刪除本小節」）敘述一致。持有條件尚未滿足（ZH design_principles 對齊於 `709d414aa8`，其 EN 此後有 3 個 commit 變更，重對齊仍待做；且該頁尚無「品質屬性」內容），暫存區不過期。
- **release abort 行為**：L495（release build panic 即 abort）↔ L518（repository release profile 建置的行程）↔ L840-841（`panic = "abort"` 設定）三處一致，與待分流舊文共存無矛盾。
- **譯註 L726 五項宣稱全數機驗屬實**（git 歷史對照，見證據節 10）：設計哲學章拆出、「架構風格」改名、crash-only 升 H2 移位、Rust crate 節分類表移除（表在 `cbb8bce905:655-662`、其後 commit 刪除）、benchmark「快約 3% 至 44%」刪除（舊文 `cbb8bce905~1` memory allocation 節原句 "roughly 3% to 44% faster"）。
- **導讀 L0-L7 宣稱**：對 `crates/AGENTS.md:20-27` 分層表逐項核對——L0 `core`、L2 `common`（`MessageBus`/`Cache`）、L4 `data`、L5 `risk`/`trading`、L6 `system`、L7 `backtest`/`live` 全部正確（🟢-1 見精準維）。
- **扣分點＝🟡-1**：待分流第三節子 banner（L780）宣稱 EN 新節「含 Invalid operations／**Failure closure** 兩個 H3」——`Failure closure` 此名在 repo 全歷史從未存在（`git log --all -S` 空輸出）；實際兩個 H3 是 Invalid operations 與 **Failure containment**（`design_principles.md:31`/`:64`，對齊基準 `55c0e82053` 與 working tree 同）。同句後半又說「增補 Failure containment 內容」，等於把正確的名稱描述成第三個東西——子 banner 與頂部 banner（正確列出三個 H2）及 EN 事實兩方不一致。

### 2. 矛盾性（10/10）

未發現矛盾。重點複核：

- **crash-only「恢復行為」**＝EN 5 條（啟動恢復/外部狀態/監督器管理重啟/快速恢復/執行恢復）；舊版第 6 條 fail-fast 已隨 EN 移除，ZH 正文無殘留，去向由待分流附註承接。
- **「正常運作仍用 graceful shutdown」note**（L511-515）與 crash-only 適用範圍限定（「僅適用於無法復原的故障」）互補不矛盾，譯文限定詞與 EN 逐句對應。
- **執行緒模型**：序列處理（L473）↔ nested fan-out 順序不可保留（L456-458）↔ 佇列派發要求定義發布順序（L474-475）三方與 EN 同構，無過度宣稱（見重點 3）。
- **行程與執行緒 warning**（L687-702）：不支援並發多節點 vs 支援循序多節點的條件（先 dispose、drop 前節點）與 EN 一致，無張力。

### 3. 順序（10/10）

- 38 個共享標題（H1-H4）與 EN 逐一同序機械對照通過：EN「Architecture → Architectural style → System architecture（8 元件 H4 依序）→ Environment contexts → Common core → Data and execution flow patterns（4 個 H4）→ Messaging → Threading model → Crash-only design → Framework organization（3 H3）→ Code structure（6 H3）→ Related guides」在 ZH 全部同相對順序；ZH 僅插入 corpus 慣例 scaffolding（頂部 導讀/正文、尾部 譯註 → 相關指南 → 待分流）。
- **crash-only 搬遷位置**＝EN：`## 崩潰即恢復設計`（L493）緊接 `### 訊息傳遞`/`#### 執行緒模型` 之後、`## 框架組織` 之前——與譯註「升為 H2 移至訊息傳遞之後」的歷史描述及 EN 現行位置兩方吻合。
- EN 的結構怪癖（`#### Threading model` 直接掛在 `### Messaging` 下、無中間 H4）忠實保留，未被「修正」。
- 待分流內部（品質屬性 → 保證驅動工程 → 資料完整性與快速失敗政策＋3 個 H4）鏡像舊 EN Design philosophy 章結構（`cbb8bce905~1` L27-L171），無重排。

### 4. 自包含（10/10）

- **22 個唯一相對連結**檔案全存在（含 `../../glossary.md` → `ai-analysis/glossary.md`、`../../README.md`、`../../../crates/AGENTS.md`）。
- **8 個帶錨點連結全部解析**：EN architecture `#crash-only-design`(:503)、`#environment-contexts`(:148)；`policies.md#command-outcomes`(:72)；`reconciliation.md#component-responsibilities`(:58)；`concepts/rust.md#memory-allocator`(:139)；`callback_dispatch.md#maintenance-and-observable-state`(:122)；`design_principles.md#data-integrity-and-failure`(:25)；`developer_guide/rust.md#identifier-storage`(:521)。
- **失效錨點 `data-integrity-and-fail-fast-policy` 全 corpus 0 殘留**：`rg` 於 `ai-analysis/docs-zh/` exit 1（0 hit）；僅歷史報告 `receipts/architecture.md` 2 hit（記錄修復事實，非文檔引用）。
- **被移除章節的其餘錨點**（`#design-philosophy`／`#quality-attributes`／`#assurance-driven-engineering`／`#fail-fast-policy`）corpus 0 引用（rg exit 1）。
- **跨頁入鏈健康**：corpus 內 8 處指向 EN architecture.md 的錨點連結（strategies/data-index×2/adapters/overview/rust/cache/orders-emulated）所用 `#environment-contexts`、`#data-flow-life-of-a-quote-tick`、`#memory-allocation` 皆存在於現行 EN。

### 5. 精準（8.5/10）

- **mermaid 7 圖 byte-identical**：系統架構 flowchart（含 `Trader: actors, strategies, algorithms` 節點與 17 條邊）、quote tick sequenceDiagram、order sequenceDiagram、Component stateDiagram-v2（40 條轉移）、Actor/Component classDiagram（含 `Rc` handle 描述）、相依流向 flowchart TB、Rust crate 依賴 flowchart BT（19 條邊）——逐圖 diff 全 IDENTICAL。
- **元件名/技術名 spot check 逐字**：`NautilusKernel`、`ExecutionManager`、`LiveNode`、`BookUpdater`、`Throttler`、`ActorRef`、`Rc<UnsafeCell<dyn ...>>`、`DataEvent::Data(Data::Quote(quote))`、topic 範例 `data.quotes.BINANCE.BTCUSDT-PERP`、`mimalloc`、`nautilus_trader._libnautilus`、`UnixNanos`/`Price`/`Quantity`、`panic = "abort"`、feature 表 crate 名（`streaming`→`data`, `system`, `live`, `backtest` 等）皆 verbatim。
- **待分流譯文＝舊 EN 忠實保留**：品質屬性 6 項、保證驅動工程 4 bullet（含舊版「panic 即 abort 的 release 行為」句）、fail-fast 政策全節與 `cbb8bce905~1` 舊文逐段對應；與新 EN 的差異（bullet 3 改寫、清單→概括段落、Failure containment 新增）已由 banner 明示「搬移時依 design_principles 頁新 EN 重對齊」——差異是宣告過的暫存狀態，非翻譯失準。
- **🟡-1（本檔唯一實質缺失）**：L780「含 Invalid operations／Failure closure 兩個 H3」——`Failure closure` 名稱不存在（全歷史 `-S` 檢索為空），實為 `Failure containment`；誤名會誤導日後分流重對齊時的章節對照。
- **🟢-1**：導讀 L9「核心元件則分屬 L2 `common`…L6 `system`」列舉正確但非窮盡——未列 `ExecutionEngine`（L3 `execution`）與 `Portfolio`（L4 `portfolio`），讀作完整映射時有漏。
- **🟢-2**：`### Infrastructure and runtimes` 譯「基礎設施與執行環境」——glossary（L32）runtime 名詞「保留」，本頁正文他處（L482/L694 等）確實保留 "runtime"，標題自然化為「執行環境」屬邊緣偏離（glossary async 條目有自然化先例，且指涉對象是環境節點 crate，可辯護）。

### 6. S-N（9/10）

- 845 對 754 行的差額全部可歸因於有功能的 ZH-only 增量：導讀（導航＋分層對照）、譯註（重構歷史）、待分流暫存區（107 行，宣告過期的舊譯文）、2 個 EN 關鍵政策引文（L704-705、L785-787）＋檔頭 EN blob 行——後兩者經 corpus 調查（message_bus/cache/configuration 等 10+ 頁）確認為既定慣例，非本頁雜訊。
- 導讀單段資訊密度高（架構總綱＋L0-L7 對照＋互補頁導引）但無重複正文內容；譯註三條各承載獨立歷史事實且全數查證屬實。
- 無裝飾性空話； admonition（note/warning/info）數量與種類與 EN 一一對應。

## 證據（命令＋exit code＋計數）

1. `git hash-object docs/concepts/architecture.md` → `e0236d15a37f248a773c6c2d5cb2c93e0a919ab2`（= 檔頭宣稱，exist 0）。
2. `git diff --stat 55c0e82053 HEAD -- docs/concepts/architecture.md` → 空（exit 0，EN 對齊基準仍新鮮）；`55c0e82053`＝"Release Rust crates 0.66.0 and Python package 2.0.0rc7"。
3. mermaid 逐圖抽出 diff（`.agent-tmp/docs-zh-consistency/architecture/{zh,en}-1..7.mmd`）→ 7/7 IDENTICAL。
4. 連結抽取＋解析腳本 → 22 個唯一連結：22 FILE-OK／ANCHOR-OK，0 MISSING；8 個錨點逐一 `rg '^#+ '` 對到標題（行號見自包含維）。
5. `rg data-integrity-and-fail-fast-policy ai-analysis/docs-zh/` → exit 1（0 hit）；`ai-analysis/` 全域 2 hit 均在 `receipts/architecture.md` 歷史報告。
6. `rg 'design-philosophy|quality-attributes|assurance-driven-engineering|fail-fast-policy' ai-analysis/docs-zh/` → exit 1（0 hit）。
7. `rg '確定|定序' ai-analysis/docs-zh/concepts/architecture.md` → 僅 L810（待分流舊文；新 EN `design_principles.md:56-57` 保留同 bullet，非錯誤殘留）。
8. `git log --all --oneline -S 'Failure closure'` → 空輸出（名稱全歷史不存在，🟡-1 證據）。
9. `git show 55c0e82053:docs/developer_guide/design_principles.md` H3 結構＝working tree＝`Invalid operations`(:31)/`Failure containment`(:64)（對齊基準與現行一致）。
10. 舊文核對：`git show cbb8bce905~1:docs/concepts/architecture.md`（Design philosophy 章、Principles 第 6 條 Fail fast、"3% to 44%" benchmark）、`git show cbb8bce905:...`（crate 分類表 :655-662）——譯註五項宣稱全屬實。
11. `crates/AGENTS.md:17-27` 分層表 vs 導讀 L0-L7 宣稱 → 逐項相符（列舉非窮盡見 🟢-1）。
12. 跨頁入鏈 `rg 'concepts/architecture\.md#' ai-analysis/docs-zh/` → 8 處，錨點全存在於現行 EN。

## 建議

1. **🟡-1 修法（L780）**：「含 Invalid operations／Failure closure 兩個 H3」→「含 Invalid operations／Failure containment 兩個 H3（後者為 EN 新增內容）」，同句後半「增補 Failure containment 內容」隨之收編，避免日後分流時對錯節名。修這一行即可（頂部 banner L742 三個 H2 名稱正確，不動）。
2. **🟢-1**：導讀 L9 補列 L3 `execution`（`ExecutionEngine`）與 L4 `portfolio`（`Portfolio`），或改寫為「部分列舉」語氣（如「其中」）。
3. **🟢-2**：可保留現譯；若要貼 glossary，改「基礎設施與 runtime」即可，非必改。
4. **跨頁觀察（非本檔評分範圍，歸 overview.md 對帳卡）**：`ai-analysis/docs-zh/concepts/overview.md:9` 導讀仍以「結構與設計哲學」定位 architecture 頁——設計哲學已移往 design_principles，現行 EN overview 亦無此語；建議改為「結構」並另指 design_principles 頁。
