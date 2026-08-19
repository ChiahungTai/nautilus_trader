# EP: NT v2 文檔繁中翻譯集（docs-zh）— concepts 全量 + Rust authoring 文檔

> **ep_type**: implementation（**docs mode 主體** — 產出幾乎全為 `.md`；唯一例外是 S1 的一支 stdlib-only 工具腳本 `link_check.py`，驗證 = 實際執行兩模式）
>
> **狀態：✅ 完成（2026-08-20）** — 128/128 頁全譯（concepts 105 + Rust authoring 5 + developer_guide 18）；三機械 gate 綠（term_gate 256 pairs / link_check 1551 links / drift 128 clean）；滾動模式結案，後續維護 = rebase 後跑 README「drift 使用說明」流程。

baseline: `26bd89c6d5`（2026-08-18，EP 建立當下 `git rev-parse --short HEAD`）

## 實作總覽

將 NautilusTrader v2 的官方文檔翻譯為繁中，建立 `ai-analysis/docs-zh/` 文檔集，作為「完整理解 NT v2」四軌道學習計畫的第一軌（後續：use-cases 導讀、rust-study 練習場、per-crate 導覽——各自另立 EP）。

- **翻譯範圍（三個來源區）**：
  1. `docs/concepts/` **全量 105 頁**（根目錄 29 長文頁 + backtesting/ 9 + data/ 13 + events/ 22 + instruments/ 20 + orders/ 12，含各 index.md）——系統概念的主體
  2. **Rust authoring 六檔**：`concepts/rust.md`（已在 105 內）+ `developer_guide/rust.md` + `how_to/run_rust_backtest.md`、`run_rust_live_trading.md`、`write_rust_actor.md`、`write_rust_strategy.md`——服務 rust-study 軌與 mosaic W1（indicator crate / Rust strategy）的實作前讀物
  3. **developer_guide 全量 18 檔（2026-08-19 使用者裁定擴充——「都做」，學習 NT 開發與測試流程）**：ffi、testing、adapters、design_principles、environment_setup（原五候選）+ spec_exec_testing、spec_data_testing、test_datasets、benchmarking、releases、security、docs、shell、coding_standards、markdown_style、python、plugins、index
- **明確不譯**：root `README.md` 與 `crates/*/README.md`（門面/cargo 樣板）、`MIGRATION_V2.md`（查閱型參考、已有 rename 表）、`docs/integrations/`（各 adapter 零散頁）、tutorials（上游自認 v1 殘留未補強）
- **產出位置**：`ai-analysis/docs-zh/` **鏡像 `docs/` 相對路徑**（concepts/x.md → docs-zh/concepts/x.md；how_to、developer_guide 同理）
- **工作流**：完全沿用 afml 翻譯專案已驗證的模式（mlfinlab repo `ai-analysis/afml/`）——品質優先慢慢翻、一頁完成才算數、多 session 由 README 進度表接續
- **git 策略**：直接 commit 到 fork `main`（使用者 2026-08-18 決策，決策 c）；每段一個 commit；`git add` 一律明確路徑（`git add ai-analysis/`）
- **rebase 語境**：fork main 持續 rebase on upstream nightly——所有產出為**新增檔案**（零 in-place 修改 upstream 檔），錨點以 path + symbol 為主、行號僅資訊性；`link_check.py --drift` 偵測 rebase 後原文變動
- **消費者**：使用者本人（VSCode split 閱讀：譯文一側、原文/source 一側）

## UC 盤點（docs mode）

### Backlog / SYSTEM-MAP

- 無 `.kanban/`、無 `SYSTEM-MAP.md`——**正當跳過**：fork repo 不引入這兩個載體；進度載體 = `ai-analysis/README.md` 進度表（afml 模式，任何 session 讀表接續）

### 掃描範圍

- `crates/AGENTS.md`（閱讀順序權威：model→common→system→data/execution）、`docs/AGENTS.md`、memory `upstream-v2-fork-gap`（docs 成熟度：concepts 大致 v2 命名、仍有 34 處深層 v1 import）、memory `nt-v2-study-corpus`（四軌道計畫與優先序）

### 能力關聯（corpus 非 library，無 Capabilities 表）

| 服務對象 | 本 EP 貢獻 |
|---|---|
| 理解 NT v2（軌道 3 主體） | concepts 全量中文化，建立共同詞彙 |
| rust-study（軌道 1） | Rust authoring 六檔 = 練習單元的官方規格書 |
| mosaic W1/W2 | backtesting/execution/data 群 = 接線工作的概念前置 |

## Review Findings（2026-08-18 獨立 agent 審查 + judge——9 項全數評估，8 採納 1 輕量採納）

| ID | 嚴重度 | 位置 | 問題 | 處置 | 狀態 |
|----|--------|------|------|------|------|
| F-1 | 🟡 | 總覽/段落 0 | 子目錄分佈數字錯（自稱 105 但加總 111） | 改實測 13/22/20/12 | adopted |
| F-2 | 🟡 | S1/S2 | 固定 `../../../` 前綴只對根層 34 頁成立；子目錄 76 頁深度 4 | 慣例改「前綴按鏡像深度」；模板給兩種檔頭 | adopted |
| F-3 | 🟡 | S2 | fields 表模板頁（54 頁，逾半 corpus）從未原型化，違反自身垂直切片主張 | S2 增第三頁 `events/order_filled.md` | adopted |
| F-4 | 🟡 | S5 | 完成定義數字 23/87 與段落加總不符 | 改 22/88（含 F-3 重算） | adopted |
| F-5 | 🟡 | S1 --drift | 全域 ref 與 per-page hash 語義混用未閉合 | drift 以 per-page 檔頭 hash 為 diff 基準 | adopted |
| F-6 | ℹ️ | S5 | networking/index 未列滾動順序（29−7=22 頁只列 20） | 補列 | adopted |
| F-7 | ℹ️ | baseline | fork-local hash rebase 後僅 reflog 可達，gc 後失效 | 輕量版：drift 附註 unreachable fallback（hash 失效→該頁標人工校對）；不建 tag 基建 | adopted |
| F-8 | ℹ️ | 段落 0 | 「內容提 rust 近乎全部 concepts」理由句與實測不符（spec_exec_testing 72 次 > ffi 9 次） | 刪理由句改「作者導向文檔」準則；environment_setup 入候選 | adopted |
| F-9 | ℹ️ | S1 | link_check 無故障路徑驗證 | S1 驗證加負向用例（插壞連結驗 [FAIL] 後還原） | adopted |

## Scenario Matrix（docs 語境）

| # | 場景 | 觸發 | 預期行為 | Checkpoint | 對應 |
|---|------|------|---------|------------|------|
| SM-1 | rebase 後 upstream 修改已譯頁 | git rebase nightly | `link_check.py --drift <baseline>` 列出變動頁 → README 標 🔶 待校對 | drift 清單 | — |
| SM-2 | 譯到一半 session 中斷 | 多 session 作業 | README 進度表該頁標 🔶 並列已完成節 | 表即恢復點 | — |
| SM-3 | 頁面含 v1 殘留（deep import、v1 class） | 翻譯遇到 | 忠實翻譯原文 + ⚠️ 譯註指向 `MIGRATION_V2.md`，**不改原文代碼** | 無 | — |
| SM-4 | 遇到 glossary 未登錄的新術語 | 翻譯中 | **先登錄 glossary 再使用**（B 類需定括注形式） | 無 | — |
| SM-5 | upstream 新增 concepts 頁 | rebase 後 `fd` 對照 | README 表新增 ⬜ 列；drift 模式提示 | 無 | — |
| SM-6 | 短模板頁（events/instruments）量大重複 | 逐頁翻譯 | 共享譯註模式（欄位表逐欄譯、Example 不譯碼只譯說明）；README 按子目錄批次推進顯示 | 無 | — |
| SM-7 | 譯文內部連結目標頁未譯 | 見到同站連結 | **一律連原文** `docs/` 路徑（原文恆存在、錨點穩定），中文版從 README 導航 | 無 | — |

## 段落 0：全域研究摘要（2026-08-18 實測，執行時直接引用）

- **concepts 清點**：105 頁（`fd -e md . docs/concepts/ | wc -l`）；結構 = 根 29 頁 + backtesting/ 9 + data/ 13 + events/ 22 + instruments/ 20 + orders/ 12（F-1 實測修正；總和 = 105 自洽）
- **兩種頁面形態**（模板需涵蓋）：
  - 長文頁（prose 主導）：`architecture.md` 813 行、`strategies.md` 898、`cache.md` 687、`execution.md` 644、`message_bus.md` 623…；含 docusaurus directive（`:::note` / `:::tip`）
  - 短模板頁：`events/order_filled.md` 形態 = 簡介段 + Fields 表 + Example；events/、instruments/、orders/ 多屬此類
- **Rust 文檔全集**（檔名/主題判定——「Rust 作者導向文檔」準則；非關鍵字密度過濾，developer_guide 多頁高密度提 rust 如 spec_exec_testing 但非 Rust 作者文檔）：concepts/rust.md、developer_guide/rust.md、how_to 四檔；developer_guide 另有 ffi/testing/adapters/design_principles/environment_setup 五候選
- **afml 可抄作業清單**（mlfinlab `ai-analysis/afml/`）：README 進度表格式（狀態 ⬜🔶✅ + 每檔段落欄）、glossary 三類譯名制（A 保留英文 / B 中譯+每次全形括注 / C 自然化不括注）+ 機械驗收規則（A 類出現中譯=finding、B 類裸譯名=finding、C 類括注=finding、longest-match-first）、每頁檔頭（原文連結+導讀+前後頁導航）、金句 blockquote 保留原文
- **風險假設**：
  - 中：upstream nightly 高頻改 docs → 由「新增檔案 + 連原文 + drift 模式」吸收；譯文語義為主，代碼塊原樣不漂移
  - 中：VSCode 對 `#L42` 行錨支援不確定 → 連結慣例不依賴行錨（link text 帶行號資訊即可），實測若支援則自由增益
  - 低：譯名漂移 → glossary 先登錄後使用 + gate

## 段落劃分原則

S1 基建先行（所有段落依賴 README/glossary/gate）；S2 用一短一長兩頁定案模板（後續所有頁引用）；S3 Rust 六檔（使用者點名優先、rust-study 依賴）；S4 核心概念群（mosaic 消費點導出）；S5 收尾。S2-S4 每頁獨立可用 gate 驗收（垂直切片原則）。

---

## S1 基建：README 進度表 + glossary 種子 + link_check

### Context

corpus 的三份地基。依賴：無。與 S2-S5 的整合點：進度表是唯一 session 接續載體；glossary 是譯名唯一權威；link_check 是每頁 gate 的一環。

### 修改要點（docs mode，無 pseudo code；`link_check.py` 為唯一程式）

1. `ai-analysis/README.md`：
   - 四軌道總進度表（本 EP 只填 docs-zh 軌，其他三軌佔位標 ⬜ 未開工：use-cases / rust-study / crates 導覽）
   - docs-zh 進度表：105 + 5 頁全列（來源清單機械生成：`fd -e md . docs/concepts/` + 五檔 Rust 文檔），欄位：頁 / 原文連結 | 譯文 | 狀態 | 備註
   - **錨點與連結慣例**（全 corpus 共用，顯式寫出；F-2）：markdown 相對連結一律指向真實路徑，**相對前綴按鏡像深度計算**——根層鏡像頁（`docs-zh/concepts/x.md`、`docs-zh/how_to/x.md`）連原文用 `../../../docs/...`、連 glossary/README 用 `../../...`；子目錄鏡像頁（`docs-zh/concepts/<sub>/x.md`）連原文用 `../../../../docs/...`、連 glossary/README 用 `../../../...`（76 頁屬此類）。link text 可帶 `path:line` 行號資訊但**行號僅供參考**（rebase 會 rot）；譯文內容中的內部連結一律連原文路徑不連未譯鏡像（SM-7）
2. `ai-analysis/glossary.md`：抄 afml 三類制（A/B/C + 機械規則 + longest-match-first）；種子詞彙首批（從 afml glossary 繼承通用交易域詞 + 新增 v2 專有名詞：MessageBus、Cache、Actor、Strategy、ExecutionEngine、DataEngine、Portfolio、Venue、Instrument、Catalog、BacktestEngine/LiveNode 等——A 類為主）
3. `ai-analysis/scripts/link_check.py`（stdlib only：`re`/`os`/`sys`/`subprocess`）：
   - **check 模式**（預設）：掃 `ai-analysis/**/*.md` 所有 markdown 相對連結，驗證目標檔存在；輸出 `[OK] n links / [FAIL] 清單`
   - **--drift 模式**（F-5 語義閉合）：對每個已譯鏡像頁，解析其檔頭「最後對齊 `<hash>`」，跑 `git diff --name-only <hash>..HEAD -- <對應原文路徑>`——per-page hash 是 drift 的唯一基準（各頁翻譯時點不同）；不帶 `--since <ref>` 全域模式。**unreachable fallback**（F-7）：hash 因 rebase 後 gc 失效時，該頁輸出 `[MANUAL] <頁>（baseline unreachable，需人工校對）`而非 crash——drift 是 advisory 非 gate
   - 自帶 `.gitignore` 不需要（ai-analysis/ 全部入 git；`ai-analysis/reports/` 若 illustrate 暫存則 README 註明 gitignore 自理——本 EP 不建 reports/）

### 驗證策略

- `python3 ai-analysis/scripts/link_check.py`：空 corpus（僅 README/glossary）自身連結全綠
- **負向用例**（F-9）：暫時在 README 插一條壞連結 → 確認 `[FAIL]` 真的報且 exit code ≠ 0 → 還原後重跑綠（壞連結不進 commit）
- `python3 ai-analysis/scripts/link_check.py --drift`：產出空清單（EP 當下無譯文）
- README 表列數 = 110（105+5）機械核對：`fd -e md . docs/concepts/ | wc -l` 對照
- glossary 種子詞可被 rg 抽查（A 類詞表中存在 MessageBus 等）

---

## S2 模板垂直切片：三頁定案（overview + architecture + order_filled）

### Context

三種頁面形態各取一頁，走完「翻譯→譯註→glossary→gate→README 更新→commit」全流程，確立**每頁模板**（後續 100+ 頁引用，模板缺陷在此修正成本最低；F-3）。依賴 S1。語義約束：與 S3-S5 共享模板與 gate 定義（本段產出）。

### 每頁模板（本段定案，寫入 README 慣例節；F-2 兩種深度檔頭）

根層鏡像頁（concepts/how_to/developer_guide 直下）：

```markdown
# <頁名>（<English Title>）

> 原文：[docs/<相對路徑>.md](../../../docs/<相對路徑>.md) · 最後對齊 `<短hash>`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀
（3-5 句：這頁講什麼、在系統/分層（crates/AGENTS.md L0-L7）的位置、對應 crate、與哪些頁互補）

## 正文
（逐節全文翻譯；:::note 等 directive 保留語法只譯內容；表格逐欄譯；
 程式碼塊原樣不譯；金句以 blockquote 保留原文——afml 風格）

## 譯註
（⚠️ v1 殘留、語義陷阱、與 Rust source 對照點（相對連結到 crates/）；無則省略）
```

子目錄鏡像頁（concepts/<sub>/ 下）：檔頭前綴加深一層——原文 `../../../../docs/concepts/<sub>/...`、glossary/README `../../../...`。

**fields 模板頁要點**（order_filled.md 定案，events/instruments/orders 54 頁沿用）：簡介段照譯；Fields 表逐欄譯（欄位名/型別保留原文，Description 譯）；Example 程式碼原樣、說明文字譯；頁內連到 index.md 錨點一律連原文（SM-7）。

### 修改要點

- 譯 `docs/concepts/overview.md`（短 prose 頁）、`docs/concepts/architecture.md`（813 行長文頁）、`docs/concepts/events/order_filled.md`（fields 模板頁）
- glossary 增補本三頁新詞（先登錄後使用）
- README 模板慣例節定稿（含兩種深度檔頭、SM-7 內部連結規則、blockquote 金句規則、fields 頁要點）

### 驗證策略（每頁 gate，後續段落沿用）

1. 全節翻譯（對照原文無略節；`:::` directive 語法完整）
2. 譯註涵蓋該頁 v1 殘留（若有：rg 該頁 `nautilus_trader\.(model|common)\.` 深 import）
3. glossary 一致性：B 類詞每次出現皆全形括注（rg 抽查）；無未登錄譯名
4. `link_check.py` 本檔連結全綠
5. README 表更新（✅ + 段落數）
6. commit（`git add ai-analysis/`，訊息描述該頁）

---

## S3 Rust authoring 文檔群（六檔）

### Context

使用者點名優先。rust-study 軌（後續 EP）每個練習單元的官方規格書；mosaic W1 P1（indicator crate 開工）的前置讀物。依賴 S2 模板。加值點：這六檔的譯註可**對照 crates/ source 驗證代碼範例**（如 `Indicator` trait 定義於 `crates/indicators/src/indicator.rs`），是 corpus 中最早建立「文檔↔source」雙向錨點的一群。

### 修改要點

- 譯六檔：`concepts/rust.md`、`developer_guide/rust.md`、`how_to/write_rust_actor.md`、`write_rust_strategy.md`、`run_rust_backtest.md`、`run_rust_live_trading.md`
- 譯註重點：文檔版本 vs 本地 source 的 drift（若有）；Rust 語法點連往 glossary Rust 詞彙（trait / `Rc<RefCell<>>` / blanket impl 等——B 類處理，服務 rust-study）
- how_to 與 developer_guide 目錄的 index.md **不鏡像不譯**（選譯子集，README 表註明）

### 驗證策略

- 每頁 gate（S2 六項）
- 代碼範例錨點抽查：譯註引用的 crates 路徑存在（`fd` / `ls` 驗證）
- 跨頁一致性：trait / macro 譯名六檔統一（rg 抽查）

---

## S4 核心概念群首批（13 頁）

### Context

mosaic 消費點 P0/P1 導出的核心：common 骨幹三頁 + execution + backtesting 全子目錄。對應 crates/AGENTS.md 閱讀順序（common → system → execution → backtest）。依賴 S2 模板。

### 修改要點

- 依序譯：`message_bus.md`、`cache.md`、`actors.md`、`execution.md`、`backtesting/` 九頁（index → apis-and-runs → data-and-venues → bar-execution → execution-flow → fill-prices-and-matching → fill-models → trade-execution → accounts-and-margin）
- 每頁導讀標注對應 crate（common/execution/backtest）與 mosaic 消費點關聯（可引用 mosaic v2-system-architecture 的 UC 名，如「BACKTEST 日K 軌」——一句話即可，不展開）

### 驗證策略

- 每頁 gate；跨頁術語一致（rg 抽查核心詞：MessageBus/Cache/Actor 的譯法在 13 頁一致）

---

## S5 收尾：滾動規則 + drift 演練 + 擴充候選決策

### Context

本 EP 的「完成」定義是**啟動完成**（模板定案 + 22 頁譯 + 滾動機制就位；S2 3 + S3 6 + S4 13 = 22），其餘 88 頁（110−22）按 README 滾動推進、不重開 EP（afml 模式：一個 EP 管全部，進度表承載）。

### 修改要點

- README 定稿「後續滾動順序建議」：strategies → live → adapters → networking → configuration → data/ 群 → orders/ 群 → events/ 群 → instruments/ 群 → 其餘根頁（dst/visualization/greeks/options/synthetics/continuous_futures/custom_data/event_sourcing/reconciliation/logging/portfolio/positions/accounting/reports/value_types/order_book/index）→ 擴充候選五檔（F-6 補 networking 與 index；根頁 22 頁全列）
- drift 演練：跑 `link_check.py --drift` 一次並把輸出解讀寫進 README 慣例節（含 F-7 的 `[MANUAL]` fallback 語義）
- 擴充候選五檔（ffi/testing/adapters/design_principles/environment_setup）：本段向使用者提出建議清單，**不擅自擴大範圍**——納入則 README 建列
- 收尾自查：105+5 頁全列表中已完成頁 ✅、進行中 🔶、未開工 ⬜，數字與 fd 對帳

### 驗證策略

- `fd -e md . ai-analysis/docs-zh/ | wc -l` = 已譯頁數，與 README 表一致
- `link_check.py` 全 corpus 綠
- drift 演練輸出可判讀（列格式固定）

---

## 整合策略

- 段落順序：S1 → S2 → S3/S4（可並行不同 session，皆依賴 S2 模板）→ S5
- 每段一個 commit；跨 session 由 `ai-analysis/README.md` 進度表接續（afml 慣例：任一 session 開場讀表 → 找 🔶/⬜ 接手）
- 與其他三軌的整合點：rust-study EP 引用 S3 譯文當單元讀物；use-cases EP 引用 S4 的 backtesting 譯文當概念前置——本 EP 不需要反向依賴

## 收尾步驟（docs mode）

1. instruction 檔更新：`ai-analysis/README.md` 即本 corpus 的 instruction 檔（進度表 + 慣例）；不新增 Capabilities 表（非 library）
2. `/audit-test`：N/A（無測試產出；`link_check.py` 的兩模式執行紀錄即驗證證據）
3. MEMORY 更新：corpus 啟動完成後，在 `nt-v2-study-corpus` memory 標注 docs-zh 軌狀態
