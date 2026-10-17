# Receipt: concepts/architecture.md 對帳（W2a 批次三）

- ZH 頁：`ai-analysis/docs-zh/concepts/architecture.md`
- EN 頁：`docs/concepts/architecture.md`
- 對齊基準：`e0493f10cd` → `55c0e82053`（EN blob `e0236d15a37f248a773c6c2d5cb2c93e0a919ab2`）
- diff 規模：196+ / 255−（刪除型重構：設計哲學章拆出＋crash-only 節搬遷＋多節條列/警語化）
- 分類統計（以 EN 節為單位，節級就高）：**C 類 10 節／B 類 3 節／A 類 16 節**（頁內 29 節）＋**移出 3 節**（→ `docs/developer_guide/design_principles.md`，譯文入頁尾待分流）＋真刪除 1 項（crate 分類表，見下）
- 風險等級：高（系統架構總綱頁；mermaid 圖與元件名逐字、狀態機轉移新增、並發/派發語義收緊）

## 搬移 vs 真刪除判定（工單要求先驗）

| 移出內容 | 去向（git grep @55c0e82053 驗證） | 處置 |
|---|---|---|
| Quality attributes | `docs/developer_guide/design_principles.md` → `## Design priorities`（"weigh these quality attributes"） | 譯文移頁尾待分流 |
| Assurance-driven engineering | 同頁 → `## Executable invariants`（"high-assurance practices…High Assurance Rust"）；EN 已改寫（第 3 bullet 改 types／explicit failure contracts 表述） | 譯文移待分流＋搬移時重對齊警示 |
| Data integrity and fail-fast policy（含 Fail-fast principles／When fail-fast applies／Example scenarios 三 H4） | 同頁 → `## Data integrity and failure`（含 Invalid operations／Failure containment）；EN 已改寫（panic/`Result` 適用清單改概括段落＋新增 containment 內容） | 譯文移待分流＋搬移時重對齊警示 |
| Crash-only design（**節內搬遷**，非跨頁） | 同頁 H3（設計哲學下）→ H2（訊息傳遞之後）；"Principles:"→"Recovery behavior:"；fail-fast bullet 移除（歸入 data-integrity 主題）；互補連結改指 `design_principles.md#data-integrity-and-failure` | 節整體搬移＋逐項編修 |
| Crash-only 原 fail-fast bullet | 語義由 design_principles#data-integrity-and-failure 承接（"Unrecoverable invariant violations stop the operation or process"） | 譯文隨待分流資料完整性小節附註保留，不丟失 |
| Crate categories 表（Rust crates 節） | **真刪除**（git grep "Crate categories"／"Core and domain" @55c0e82053 全 docs/ 僅本頁舊版；資訊與 Framework organization 各節清單重複） | ZH 同步移除 |
| 記憶體配置 benchmark 宣稱（3%-44%、Windows CRT/glibc 熱迴圈開銷） | **真刪除**（無去向頁；EN 改為「效果取決於工作負載」＋指向 benchmarking 指南） | 隨 C 類重譯消化 |
| 執行緒模型 "deterministic event ordering…backtest-live parity" 句 | **真刪除**（改為序列處理協調＋queued dispatch 定義順序；parity 一詞 glossary B 條目仍存，他頁適用） | 隨 C 類重譯消化＋金句 blockquote 刪除 |

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| 頁首導言＋system boundary note | C | 重譯：說明對象改「元件、runtime 邊界與資料流」＋design_principles 指引句；italics→bold |
| H2 Architectural style（含清單＋收尾句） | C | 章名「設計哲學」→「架構風格」；「達成品質屬性」句刪除，改 design_principles 指向句；清單五項連字號正規化 |
| （移出）Quality attributes | 移出 | 待分流（EN 新位置 Design priorities） |
| （移出）Assurance-driven engineering | 移出 | 待分流（EN 新位置 Executable invariants；EN 已改寫） |
| （移出）Data integrity and fail-fast policy | 移出 | 待分流（EN 新位置 Data integrity and failure；EN 已改寫） |
| H2 System architecture 引言＋kernel 圖＋後續句 | A | 圖 byte-identical；分號→句號斷句；「adapter則」補空格 |
| H3 Core components／`NautilusKernel` | A | 連字號正規化 |
| `MessageBus` | A | 連字號＋reflow＋一句拆兩句（語義不變） |
| `Cache` | A | 無 diff |
| `DataEngine` | B | 新增 bullet：訂閱保持活躍至最終所有者釋放＋保留原始路由與參數 |
| `ExecutionEngine` | C | reconciliation bullet 改寫（"Handles reconciliation of external execution state"→"Applies reconciliation events and reconciles individual venue reports"）＋新增 `ExecutionManager`／`LiveNode` 段與元件圖連結 |
| `RiskEngine`／`Portfolio`／`Trader` | A | 連字號正規化 |
| Environment contexts | A | 連字號；「包括paper」補空格 |
| Common core | A | 連字號 |
| Data flow: quote tick（步驟 6＋note） | C | 步驟 6 條件化（插入成功且無較新 quote 取代才回傳同一筆）；note 重構為條列＋新增「已發布 quote 可能不在快取」「callback 可見較新狀態／傳遞順序非事件時間快照」＋callback_dispatch 連結 |
| Execution flow: order 導言 | C | 重寫：簡化追蹤聲明（省略執行演算法／emulation／不明確傳輸結果）＋Execution／command outcomes 兩連結＋adapter 轉譯句 |
| Component state management | C | stateDiagram 新增 3 轉移（STOPPING→DISPOSING／FAULTING→DISPOSING／DISPOSING→FAULTING : on_dispose() error）逐字；標點 `**…**：`；新增 4 段（dispose 例外語義／reset 訂閱／正常退役流程／最終所有者退訂規則） |
| Actor vs Component traits | C | 登錄表段落重構為 `:::warning`＋「元件存取／Actor 存取」兩 bullet；金句 blockquote 併入 warning（Obtain→Get 措辭隨 EN）；新增 queued dispatch 段（釋放守衛≠安全傳遞邊界） |
| Messaging | A | 無 diff |
| Threading model | C | 核心段重寫（序列處理協調／同步重入約束／queued dispatch 定義發布順序）；"single thread" 加粗；金句 blockquote 刪除（EN 已無對應句）；LMAX note 連字號 |
| H2 Crash-only design | C | 節搬遷 H3→H2 至訊息傳遞後；「原則：」→「恢復行為：」；fail-fast bullet 移除（入待分流附註）；互補連結改 `design_principles#data-integrity-and-failure`；兩處分號→句號；References 標點 |
| Framework organization（三小節） | A | 連字號正規化 |
| Code structure | A | retain→keep 措辭 |
| Dependency flow | A | 圖不變 |
| Rust crates | A＋刪除 | crate 分類表移除（真刪除，見判定表）；Feature flags 標點 `**…**：` |
| Type safety | A | 無 diff |
| Errors and exceptions | A | 連字號 |
| Processes and threads | B | 新增：同執行緒建替代 `LiveNode` 前須 drop 前節點或釋放 Python 引用、僅 dispose 不釋放建構守衛；「跨已 dispose 節點」細節隨 EN 刪；bullet 分號→句號；金句 blockquote 保留（EN 句仍在） |
| Memory allocation | C | 全節重譯：刪 3%-44%／hot-loop 開銷宣稱；mimalloc 連結 github→crates.io；新增比較配置器＋記錄要求（修訂版/建置/環境/量測法/吞吐量/常駐記憶體）＋benchmarking 指南連結 |
| Related guides | B | 新增 5 條（Design principles／Identifier storage／Behavioral models／Python／Rust）＋排序 |

ZH overlay 節：導讀——改寫（設計哲學內容移出事實＋待分流指引；L0-L7 對照保留）；譯註——保留 2 條既有（L0-L7、PyO3 邊界），新增第 3 條記錄 rc7 重構（拆章／改名／升階／表刪除／benchmark 宣稱刪除）。

## C 類重譯要點（每節最易錯三件事與處理）

1. **頁首導言＋Architectural style**：① 說明對象整段反轉——舊「架構原則與結構＋四 bullet」→ 新「元件、runtime 邊界與資料流」單句＋design_principles 指引句，四 bullet 全刪不可保留；② 章名 Design philosophy→Architectural style（ZH「設計哲學」→「架構風格」），殘留舊章名會與導讀矛盾；③ 「These techniques help achieve certain architectural quality attributes.」已刪——品質屬性整章移出，若沿用舊句會指向不存在的節。
2. **`ExecutionEngine`**：① 舊 bullet「處理外部執行狀態的對帳」為已移除宣稱——新版動詞拆分「套用對帳事件」＋「對個別 venue 回報進行對帳」兩動作；② 新段所有權切分：`ExecutionManager`＝追蹤狀態＋協調個別操作、`LiveNode`＝週期性檢查／期限／取消——三項歸屬不可互換；③ 連結指 EN `execution/reconciliation.md#component-responsibilities`（錨點已驗存在）。
3. **Data flow: quote tick**：① 步驟 6 條件化——「插入成功後回傳同一筆」→「僅在插入成功**且讀取前無較新 quote 取代**時」，漏掉第二條件即回復舊宣稱；② note 首個 bullet 尾句為新增推論（同步插入失敗→已發布 quote 可缺席快取），非單純重排；③ 第三段「callback 可見較新狀態（含同步重入）＋傳遞順序非事件時間快照＋queued dispatch 不额外提供」——三個否定語義逐字核對。
4. **Component state management**：① 圖 3 新轉移線逐字（含 `on_dispose() error` 觸發標籤）——已機械驗證與 EN byte-identical；② dispose 例外語義：`on_dispose` 失敗→FAULTED（仍可退役）vs `on_stop`/`on_fault` 失敗→停留過渡狀態（退役仍可從該狀態呼叫 dispose）——兩向對比不可混；③ 最終所有者規則：上游退訂僅在最終所有者釋放**同一實體訂閱**後；引擎管理資源清單（book 快照/synthetic feed/spread quote/內部 bar/選擇權鏈）五項不可增刪。
5. **Actor vs Component traits**：① 段落→`:::warning` 重構中「Component access／Actor access」兩 bullet 的保護範圍相反（元件：借用守衛拒絕重疊生命週期存取但不含原始 handle；actor：不阻止兩個同時守衛）——不可合併為單一敘述；② 金句 blockquote 併入 warning 且 Obtain→Get、"Never store…"加粗——ZH 譯文同步（**絕不要儲存它，或讓它跨越 `.await` 點。**）；③ 新段三連否定：釋放守衛≠安全傳遞邊界（外層可變借用也須結束）、加入順序≠巢狀扇出時的發布順序、待處理傳遞需註冊＋生命週期身份。
6. **Threading model**：① 舊宣稱「單執行緒核心提供確定性事件順序＋維持回測-live 一致性（backtest-live parity）」EN 已刪——沿用即虛假宣稱；新句為「序列處理協調節點內狀態變更」＋「live 輸入與延遲仍可能造成與回測的行為差異」（保留差異警示、刪除一致性保證）；② 對應金句 blockquote（README:25 慣例）隨 EN 刪句移除；③ 發布順序的定義權移交 queued dispatch requirements——「跨巢狀 callback 的發布順序由…定義」不可譯為舊的「提供確定性事件順序」。
7. **Crash-only design（節內搬遷）**：① 節階層 H3→H2、位置移至訊息傳遞之後——ZH 標題與位置隨 EN，錨點 `#crash-only-design` 不變；② "Principles:"→"Recovery behavior:"（「原則：」→「恢復行為：」）——清單其餘五條僅斷句調整；③ fail-fast bullet 移除但其譯文隨待分流保留（模板「移往他頁者不刪」），互補連結舊自錨 `architecture.md#data-integrity-and-fail-fast-policy` 已失效——改 `design_principles.md#data-integrity-and-failure`。
8. **Memory allocation**：① 舊量化宣稱全刪（3%-44% 快、熱迴圈開銷近半、Windows CRT/glibc malloc）——新版僅「效果取決於工作負載、平台與建置配置」，不可保留任何舊數字；② mimalloc 連結改 crates.io（ZH 同步）；③ 新增義務句：自訂 binary 選配置器前先在具代表性工作負載比較，並記錄六項（原始碼修訂版/建置設定/環境/量測方法/吞吐量/常駐記憶體）——記錄對象逐字核對、連 benchmarking 指南。

## 新術語待辦（glossary 未收，首現已括注）

| 詞 | 本次處置 | 建議 |
|---|---|---|
| queued dispatch requirements | 佇列派發要求（首現括注；dispatch 為 C 詞「派發」） | callback_dispatch 譯頁建立時定稿，屆時回補 |
| synchronous reentry／reentry | 同步重入／重入（re-entrant 先例已存在於本頁） | 考慮入 glossary（dispatch 家族） |
| nested fan-out | 巢狀扇出（nested fan-out）（首現括注） | 考慮入 glossary |
| architectural style | 架構風格（architectural style）（首現括注） | 考慮入 glossary C 表 |
| final owner／final-owner rule | 最終所有者（規則） | 訂閱生命週期家族詞，隨 data engine 文檔增多再定 |
| construction guard | 建構守衛（無括注，直譯） | 若 callback_dispatch／python 頁再現則入表 |
| retire／retirement（元件語境） | 退役（corpus 先例 networking.md「退役 session」） | 考慮入 glossary C 表 |
| `ExecutionManager` | code span 保留原文（元件名） | 非譯詞，無待辦 |

## 待分流清單（頁尾「## 待分流」，層級依 corpus 先例 data/index.md 用 H2）

| 暫存節 | EN 去向 | 搬移時注意 |
|---|---|---|
| 品質屬性（quality attributes） | design_principles#Design-priorities | EN 改敘事（"Design decisions weigh these quality attributes in roughly this order"），六項清單不變 |
| 保證驅動工程（assurance-driven engineering） | #Executable-invariants | EN 已改寫：第 3 bullet「Rust 所有權/`Result`/panic-abort」→「以型別與明確失敗合約落實所有權與狀態不變量」——搬移時重譯，不可逐字照搬 |
| 資料完整性（data integrity）與快速失敗（fail-fast）政策（含 3 H4＋rust 範例＋金句 blockquote） | #Data-integrity-and-failure | EN 已改寫：panic/`Result` 適用清單→概括段落＋Rust error contracts 連結、新增 Failure containment 全節、範例情境節移除——搬移時重對齊 |
| （附註）crash-only 原第 6 條 fail-fast bullet | 同上主題範圍 | 已附註於待分流小節尾，隨資料完整性節一併處置 |

## 未涵蓋變更＝零聲明

本頁 EN diff（`e0493f10cd..55c0e82053`，28 hunks）全部歸入上表分類；無未處理 hunk。A 類中 EN 大量 non-breaking hyphen（U+2011）→ASCII hyphen 正規化不影響 ZH（譯文無此字元）。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1793 link(s) all resolve`，`exit=0`（收線時重跑值；首跑 1774 同綠——差額來自並行 worker 的 strategies.md 新增連結，見並行變更聲明。含本次新增 EN 連結：design_principles×3、callback_dispatch×3、benchmarking、execution/index、policies#command-outcomes、reconciliation#component-responsibilities、behavioral_models、python.md、rust.md#identifier-storage——錨點標題均已 rg 驗存在）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 收線時重跑：`[OK] term_gate: 275 strict B-pairs, 0 bare occurrences`，`exit=0`（corpus 全綠）。首跑時 `exit=1` 有 10 findings 全部位於 `concepts/strategies.md`（當時該頁由並行 worker 修改中、非本頁）；`concepts/architecture.md` 兩次跑皆 0 findings（本頁硬要求達成）
- mermaid 機械比對（python 腳本，EN vs ZH 逐行）：**7/7 blocks byte-identical**（33/14/21/42/51/12/50 行）；rust block EN=0（範例已移 design_principles）、ZH=1＝待分流刻意保留
- 標題結構對照：EN 33 個 H2-H4 ↔ ZH 正文 1:1 對應（ZH overlay：導讀/正文/譯註/待分流）
- 殘留檢查：`rg data-integrity-and-fail-fast-policy ai-analysis/docs-zh/` 0 命中（失效錨點已清除）；「設計哲學」僅存於 ZH overlay 的歷史指涉（導讀/譯註/待分流出處註）
- 檔頭已寫入：最後對齊 `55c0e82053`＋EN blob `e0236d15a37f248a773c6c2d5cb2c93e0a919ab2`

## 並行變更聲明

工作期間 `ai-analysis/docs-zh/concepts/strategies.md` 由並行 worker 修改（`git status` 所見；本工單僅動 architecture.md 與本 receipt）。本工單首跑 term_gate 時的 10 個 findings 全數位於該頁（當時進行中狀態）；收線重跑時該 worker 已修復——term_gate 轉為 corpus 全綠（exit=0）、link_check 由 1774 增至 1793 亦為該頁新增連結。gate 計數差異解讀以本聲明為準。

## 模板反饋

1. 模板「### 待分流」層級與 corpus 先例（data/index.md 用 `## 待分流`）不一致——本次依 corpus 先例；建議模板改述為「待分流小節（層級依頁尾結構，corpus 先例 H2）」。
2. 刪除型重構（本頁 255−）中「EN 節移往他頁」與「C 類整節重譯」互動未明：移出節不適用 C 重譯（既有譯文入待分流即可）；建議模板步驟 2 補一句。
3. 金句 blockquote 慣例（README:25）在 EN 刪句/平文化時的處置本次依 dg-rust receipt 先例（更新措辭或刪除）；模板未提，建議納入。
