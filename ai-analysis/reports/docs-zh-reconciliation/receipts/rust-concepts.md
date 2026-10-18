# Receipt：concepts/rust.md（W2a 尾批 A 單頁對帳）

> 工單：docs-zh 對帳——單頁 Rust 概念導論（W2a 尾批 A）· 2026-10-17
> 基準：檔頭舊「最後對齊 `acda73b3e2`」→ 新 `55c0e82053`；EN diff `acda73b3e2..55c0e82053 -- docs/concepts/rust.md` = 142+/127−（與派工 ≈142+/127− 相符）
> 譯文：`ai-analysis/docs-zh/concepts/rust.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: f9f2b891ac528f6b84dc3fde9f1dd7eb0a6dc22b`（＝`git rev-parse 55c0e82053:docs/concepts/rust.md`；工作樹 EN 與 ref 零 diff 已證）
> 語彙對照：與 `developer_guide/rust.md` 成稿核對——變體／不可失敗（:420「不可失敗的完整轉換」）／借用（C 類不括注）；查找沿 cache.md、遞送沿 message_bus.md（「遞送是同步的」）與 live.md（型別化遞送）先例。

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言段（# Rust 下首段＋blockquote） | **C** | 「領域模型在所有路徑間共享、v2 PyO3 路徑讓 Python strategy…」→「領域模型與 Python 套件共享…透過 PyO3」；整段重譯＋頁內 EN 引句更新為新句 |
| ## System implementations（含三→兩路徑改寫） | **C** | v1 legacy/v2 Rust/v2 PyO3 三路徑 → Rust/Python 兩路徑；「Config serialization」列刪除；Python bullet 新增 python.md 連結 |
| ### Capability matrix | **C** | 4 欄→3 欄；Controller/Tearsheets 由 ✓/-/✓ → -/✓；新增 :::note（Controller runtime 以 Rust 實作、註冊路徑 Python-only）；19 列逐列核對 |
| ### Adapters | **C** | 4 欄→3 欄；BitMEX 列刪除；Blockchain/Coinbase/Derive/Lighter 由 -/✓ → ✓/✓；18 列逐列核對 |
| ### Choosing a path | **C** | 三 bullet → 兩 bullet；v1 legacy bullet（Controller/配置序列化指引）刪除 |
| ## Project setup（Cargo.toml×3＋MSRV） | A＋C | A：0.61→0.65（機械）；C（從寧）：`stubs`→`test-support` feature 改名（API/參數）＋git 段落併句 |
| ### Feature flags 表 | **C** | `high-precision`「Required for crypto」刪除；`stubs` 列→`test-support` 列（描述改為「測試夾具（fixture）、builder、spec 與預設值」） |
| :::tip（精度） | **C** | 「價格可能帶多位小數（例 `0.00000001`）」→「價格**或數量**需要超過九位小數」；例子字串隨 EN 刪除 |
| ### Memory allocator | **C** | code sample 增 `register_allocator_mimalloc` import＋`fn main()`；新增「註冊**只更新標頭詮釋資料（metadata）**、不選擇配置器」段；Windows 熱迴圈（hot loop）吞吐量下降宣稱整句刪除→「在工作負載與平台上量測」 |
| ## Actors 導言 | A | 段落拆二（`;`→`.` 與 facade 段獨立）；語義不變 |
| ### Handler methods 表 | **C** | `on_order_filled`/`on_order_canceled` 兩列刪除（移至 Strategies 導言配套） |
| ## Strategies 導言 | **C** | 整段重譯；新增「strategy 另可覆寫 `Strategy` trait 上的委託（order）事件處理器（handler）」句 |
| ### Order management | A | EN 僅 via→through（譯文已用「透過」，無變更）＋既有「委託（order）清單（order list）」收斂為標準形「委託清單（order list）」 |
| ### Cache and clock access | **B** | 新節全譯（`try_*` 查找 `Access` 變體／`get()` 走 `anyhow::Result`／不可失敗存取器 panic／釋放借用＋不延後回呼（callback）不改遞送順序） |
| ### Core wiring macros | **C** | 表後「一般程式碼使用門面（facade）方法，例如：」＋9 項 bullet 清單刪除（與 Native traits 節清單重複，EN 已去重）；blockquote 句未變保留 |
| ### Native traits | **C** | 段落重排：「…because those types do not cross the Python boundary」因果句拆為「這些型別不會跨越 Python 邊界；不要…」；blockquote 引句同步更新；表格連字符正規化（譯文無此形） |
| #### `DataActorNative` methods | A＋B | A：`live‑cache` 連字符（譯文無此形）；B：新增 `try_cache_ref()`/`try_clock_mut()`/`ComponentAccessError`（ReadConflict/WriteConflict/NotRegistered）三 bullet＋重入診斷連結段全譯 |
| #### `StrategyNative` / `ExecutionAlgorithmNative` methods | —（無 diff） | 譯文照舊 |
| ### Running Rust components＋兩子節 | A | EN 僅 via→through（譯文已用「透過」）；code sample 逐字核（見 §6） |
| 內建 strategy/actor 配置兩表 | —（無 diff） | 譯文照舊 |
| ## Backtesting＋兩子節 | —（無 diff） | 譯文照舊 |
| ## Live trading（adapter 範例表） | **C** | BitMEX 列刪除；18 列全表逐列核對 |
| ## Related guides | **B** | 新增首條 [Python](python.md) 連結（譯文措辭對齊 live.md:448 既有條） |
|（zh 專屬）導讀 | — | 「三條實作路徑（v1 legacy Cython、v2 純 Rust、v2 PyO3）」→「兩條實作路徑（純 Rust、Python on Rust）」；其餘敘述仍成立 |
|（zh 專屬）譯註 | — | 註 1 改寫（三路徑並存辯護→兩路徑框架＋MIGRATION_V2 歷史對照指引）；註 2「三條路徑」→「兩條路徑」；註 3 不變；註 4 MSRV 1.97.1→1.99.0、`0.61`→`0.65` |

統計（節級）：C 類 11 節（導言／System implementations／Capability matrix／Adapters／Choosing a path／Feature flags／tip／Memory allocator／Handler methods／Strategies 導言／Core wiring macros／Native traits／Live trading 表——其中 System implementations 三個子表計 3 節）、B 類 2 節（Cache and clock access／Related guides 新條）、A 類 4 節（Project setup 版本、Actors 導言、Order management、Running Rust components）、A＋B 混合 1 節（DataActorNative）、無 diff 照舊 5 節＋zh 專屬 2 節。

## 2. C 類重譯要點（每節最易錯三件事）

1. **導言＋System implementations**：① 「兩條路徑」是新框架，殘留任何 v1/v2/PyO3 三路徑措辭即錯譯；② Python bullet 的連結對象是 python.md（Python 使用者元件），非 PyO3 繫結頁；③ 「Config serialization」列隨 EN 刪除，不得以譯註方式復活。
2. **Capability matrix＋:::note**：① Controller 在 Rust 欄由 ✓ 改 -，但 note 說明 runtime 實作仍在 Rust——兩個事實方向不可混（矩陣記缺席的原因＝註冊路徑 Python-only）；② Tearsheets 同改 -/✓；③ 列數 19（含表頭 21 行）與 EN 逐列核。
3. **Adapters 表（兩處）**：① BitMEX 在能力矩陣後的 Adapters 表與 Live trading 範例表**同時**消失，漏任一處即不一致；② Blockchain/Coinbase/Derive/Lighter 由「-/✓/✓」翻轉為「✓/✓」——舊的「Rust 缺席」標記殘留即錯；③ 表頭由 4 欄縮 3 欄，欄位對位須重排不可只刪首欄。
4. **Feature flags＋tip**：① `stubs`→`test-support` 是 API 改名，Cargo.toml（crates.io 與 git 兩塊）與表格三處須同步，殘留 `stubs` 即錯；② `high-precision` 的「加密貨幣必備」已刪——現文只陳述 16 位精度事實；③ tip 新增「**或數量**」（prices or quantities）且例子 `0.00000001` 已移除。
5. **Memory allocator**：① 新語義鏈：宣告 `GLOBAL`＝選定配置器；`register_allocator_mimalloc` ＝**只更新標頭詮釋資料（metadata）**、不選配置器——兩者因果不可互換；② 呼叫時點＝`main` 開頭、建構 Nautilus 節點**之前**；③ 舊句「Windows 上配置器額外開銷可達熱迴圈執行時間一半」為 EN 已刪宣稱，殘留即錯譯。
6. **Handler 表＋Strategies 導言**：① `on_order_filled`/`on_order_canceled` 是**搬家**不是刪除——Actor 表移除後，Strategies 導言必須補上對應句（`OrderFilled`/`OrderCanceled` 型別名隨句保留）；② 「一般 strategy 邏輯透過 `self` 上的 `Strategy` 方法與門面（facade）方法」存取主詞順序依新 EN；③ 兩段落拆分須跟隨。
7. **Core wiring macros＋Native traits**：① 巨集節尾的 9 項 facade 方法清單是**去重刪除**（Native traits 節保留同名清單）——刪錯節即失去 facade 方法索引；② Native traits 因果句拆分後，「不跨越 Python 邊界」是獨立事實句、不再是「不要使用」的原因子句（語氣：先事實後禁令）；③ 頁內 EN 引句（blockquote）兩處須同步新 EN 原文。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| borrow conflict | 借用衝突 | 借用為 C 類自然化（glossary 已收）；複合形自然化 |
| reentrancy diagnostics | 重入診斷 | 連結文字；「重入」沿 glossary reentry 條自然化語境；指向 EN `callback_dispatch.md#reentrancy-and-dispatch-diagnostics`（錨點存在已驗：EN :539 `## Reentrancy and dispatch diagnostics`） |
| base class | 基底類別 | zh-TW 標準譯法；corpus 首例（Controller :::note） |
| version header | 版本標頭 | 標頭沿 networking.md 先例（HTTP 標頭）；allocator 註冊語境 |
| infallible accessor | 不可失敗存取器 | 「不可失敗」沿 developer_guide/rust.md:420 先例 |
| lookup error（`Access` 變體） | 查找錯誤 | 查找沿 cache.md 先例；變體沿 corpus 通行譯法 |

## 4. 待分流清單

**無**。EN 側刪除內容均為本頁內刪除：「Config serialization」列與 v1/v2 框架為全 repo 概念層改版（非搬往他頁）、`on_order_filled`/`on_order_canceled` 表列為本頁內搬到 Strategies 導言、Windows allocator 宣稱與 `0.00000001` 例子為單純刪除、BitMEX 列為 adapter 下架。舊譯文隨 EN 同步刪除，無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。EN@55c0e82053 全部 26 個標題（1 個 `#`、8 個 `##`、14 個 `###`、3 個 `####`）皆已對應譯出（paste 對照表已驗，zh 另加導讀／正文／譯註三個 corpus 慣例節）；admonition 6 行（warning×2 行＋note×2 行＋tip×2 行）= EN 6 行；3 張表列數 21/20/20 與 EN 全等；code block 逐位元組 diff exit 0（63 行全同，含更新後含 `register_allocator_mimalloc` 的 Rust sample）；backtick token 集合 diff——EN-only = 0（zh-only 3 個皆為檔頭 hash/EN blob 與譯註 `0.65` 引用）。僅動目標頁＋本 receipt。

## 6. 驗證輸出節錄（2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → 本頁改版後首跑 `[OK] link_check: 1800 link(s) all resolve`，exit=0（基線 1795→1800；+3 本頁＝python.md×2＋callback_dispatch.md×1，+2 並行 actors.md——逐檔 HEAD 對照歸因，options.md 連結數不變）；收尾複跑 → `[OK] link_check: 1817 link(s) all resolve`，exit=0（+17 全來自並行頁面，見 §7）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 本頁改版後 `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0（基線同為 302/0）；收尾複跑 → exit=1：10 findings，**全部位於 `developer_guide/design_principles.md`（並行工單進行中頁面，非本頁；`grep -c "concepts/rust.md"`＝0）**。**本頁 0 findings 硬要求達成**（兩跑 findings 清單皆無 rust.md）。
- 結構核對：`grep -E "^#{1,4} "` EN@ref vs zh——26 標題 1:1 對應＋zh 3 慣例節；code block `awk` fence 抽取 diff exit=0（63/63 行）；admonition 6=6 行；3 表列數 21/21、20/20、20/20。
- 內碼抽樣：backtick token 集合 diff——EN-only token = 0；zh-only = `0.65`／`55c0e82053`／`f9f2b891ac…`（檔頭與譯註，皆合法）。
- 殘留檢查：`rg "v1 legacy|v2 PyO3|v2 Rust|stubs|0\.61|1\.97\.1|BitMEX|配置序列化|熱迴圈|三條|三種實作|0\.00000001|audusd_sim"` → 僅 1 命中＝譯註歷史對照句（刻意保留的 MIGRATION_V2 指引）；其餘 0 命中。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；提交後由主 session 統一驗。

## 7. 並行變更聲明

工作期間 working tree 另有（均非本工單觸碰；狀態隨收書時間演進）：早期＝`concepts/actors.md`、`options.md`；收尾時新增＝`concepts/positions.md`、`developer_guide/design_principles.md`（後者為並行工單**進行中**頁面，mtime 晚於本工單 gate 首跑）。gate 計數解讀：link_check 1795→1800→1817——+3 來自本頁（逐檔 HEAD 對照證實 rust.md 25→28）、其餘增量來自並行頁面；term_gate 首跑 302 pairs / 0 findings，收尾複跑 exit=1 之 10 findings 全在 design_principles.md（並行工單未收斂的裸 B 詞），非本頁產物。本頁隔離判定＝兩跑 findings 清單皆無 rust.md（本頁 0 findings），且殘留 rg 對本頁單獨跑僅譯註 1 命中。
