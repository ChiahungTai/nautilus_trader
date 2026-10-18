# Receipt：developer_guide/benchmarking.md 對帳（W2b 最終批）

- 目標頁：`ai-analysis/docs-zh/developer_guide/benchmarking.md`（EN `docs/developer_guide/benchmarking.md`）
- 對齊基準：`709d414aa8` → `55c0e82053`（EN blob `6db6b5157ba6946e5eaf470451d918585a9d585b`）
- diff 規模：37+/27−（64 行 tier）；檔頭已寫入新基準＋blob
- 頁域要求：criterion/iai 工具與指令語彙照舊；與 dg/rust.md 工具語彙對照——`cargo-codspeed` 工具名沿用 environment_setup「釘選在 `[workspace.metadata.tools]`」語境（釘選＝pinned 先例）、CI job 名依機械規則保留（releases.md `publish-cargo-crates` job 先例）、pull request 保留英文（coding_standards/environment_setup 先例）；退役（retirement）詞族依 glossary C 表（L443）自然化——本頁落實：移除「退役 CPU 指令（retired instructions）」括注
- 日期：2026-10-17

## 逐節分類→處置

分類統計：A×4｜B×3｜C×1｜EN 未變×3（檔頭導讀與譯註為 zh-only 另計；節級就高原則已套用——本頁無 A+C 混合節，唯一 C 節為整段重譯）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 檔頭＋導讀（zh-only） | – | 基準改 `55c0e82053`＋EN blob；導讀工具選型補「CodSpeed 以 CPU 模擬做穩定比較」、目錄佈局補「（含 nightly CI 效能工作流與 CodSpeed 子集）」 |
| 工具總覽 | B＋A | 新增 CodSpeed 列（模擬的 CPU 成本與快取行為／確定性 CPU 工作的穩定 pull request 比較）；EN 側 U+2011 連字號正規化（Wall‑clock 等）zh 無對應；zh 側清整——移除「（wall-clock time）」重複括注（首現括注已是「掛鐘（wall-clock）」），移除「（retired instructions）」括注（retirement 詞族 C 化） |
| 目錄佈局 | C | 整段重譯：「opt into」→「use」（要加入→要使用…先註冊）；`CI_BENCH_CRATES` 條件句改「若…未包含所屬 crate」；新增 `CODSPEED_BENCH_TARGETS` 條件句（CPU 模擬能保留量測意圖時加入確定性 Criterion 目標）＋否定清單四項（iai、`iter_custom`／`with_filter` API、依賴作業系統的工作、並行的掛鐘（wall-clock）時間效能基準不入 CodSpeed 子集） |
| 撰寫 Criterion 效能基準 | A | 編號清單 1–5 → 標籤 bullet（設置／輸入／有變動的 bench／吞吐量／意圖），語義不變的 EN 改寫，zh 結構同步＋措辭隨新 EN 收緊（「否則捨棄大型擁有結構會主宰量測結果」） |
| 撰寫 iai 效能基準 | – | EN 未變 |
| 在本地執行 bench（表格＋新段） | B | 表格新增兩列（建置 CodSpeed 子集 `make cargo-codspeed-build`／檢查已建置的 CodSpeed 子集 `make cargo-codspeed-run`）；新增段落（`make install-tools` 安裝釘選版 `cargo-codspeed`；本地執行 CodSpeed 只驗建置註冊不上傳；量測上傳由 `.github/workflows/performance.yml` 的 `codspeed-benchmarks` job 負責） |
| 標準回測工作負載（語意檢查指令） | A | `--test canonical_backtest_workloads` → `--test integration canonical_backtest_workloads::` 逐字同步；EN 側連字號正規化（checked‑in→checked-in 等）zh 無對應 |
| 標準回測工作負載（v2 連結段） | B | 新增：跨版本的回測比較程序見 v2 遷移指南（`../../../MIGRATION_V2.md#compare-backtest-performance`） |
| 為發布量測 Criterion | A | EN hyper‑threading（U+2011）→ hyper-threading，zh 既有「超執行緒（hyper-threading）」已是 ASCII，不變 |
| 產生火焰圖 | A | EN optimisation→optimization 拼字修正，zh 為「最佳化」無對應，不變 |
| 範本 | – | EN 未變 |
| 譯註（zh-only） | – | 譯註 1 改述退役詞族 C 化依據；譯註 4 專名清單補 CodSpeed、生態詞補 pull request、「retired instructions（退役指令）」自括注組移入自然化組 |

## C 類重譯要點（每節最易錯三件事）

- **目錄佈局（CI 註冊段）**：① 開頭動詞從「opt into（加入）」改為「use（使用）」——主句是「要使用工作流，先註冊」，照舊譯「要加入」會把註冊對象誤導為工作流本身；② 條件句「when CPU simulation preserves what the benchmark intends to measure」是加入 `CODSPEED_BENCH_TARGETS` 的前提——譯成無條件建議（漏掉 when）或加強成「唯有…才」（EN 無 only）都失真；③ 否定清單四項不可漏——iai、`iter_custom`／`with_filter` API、OS 依賴工作、並行 wall-clock bench，與 Makefile L1303 註解「CodSpeed excludes iai, iter_custom, with_filter, OS-dependent, and concurrent benchmarks」一致（事實核對）。

## 新術語待辦（glossary 未收，建議裁決）

- CodSpeed：OSS 工具專名，依 glossary A 類專名規則保留英文（同 Criterion／iai／Cachegrind 先例）；建議 glossary A 表收錄備查。`CODSPEED_BENCH_TARGETS`（Makefile 變數）、`cargo-codspeed-build`／`cargo-codspeed-run`（make target）依機械規則保留原文，無需條目。
- 「CPU 模擬（CPU simulation）」「快取行為」「CodSpeed 子集」「跨版本比較程序」為描述性自然化譯法，無需條目。pull request 沿用 corpus 既有保留英文用法（coding_standards／environment_setup 先例），非本頁新引入。
- retirement 詞族：glossary C 表已有條目（scope 註明 benchmarking.md）——本頁將 retired instructions 由括注改自然化，屬落實既有條目，非新詞。

## 待分流清單

無（本波 EN 變更無內容移往他頁）。

## 未涵蓋變更＝零聲明

`git diff 709d414aa8..55c0e82053 -- docs/developer_guide/benchmarking.md` 全部 6 個 hunk（`@@ -12,13`／`@@ -50,25`／`@@ -133,24`／`@@ -169,6`／`@@ -203,7`／`@@ -267,7`）均已分類處置（對應上表 12 個處置單元），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1838 link(s) all resolve`，exit=0（corpus 全綠；本頁貢獻 +1 條 `MIGRATION_V2.md` 連結）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 324 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，含本頁 0 findings 硬要求達成）。
- 中繼觀察：第一次 term_gate 跑出 1 finding（`concepts/events/order_fill_voided.md`「作廢」）——該檔當時正被並行工單編輯（其 working diff 新增的譯註行，`git diff` 可見 + 行），複跑即歸零；歸因＝並行 mid-edit 暫態，非本頁、非本工單。
- 殘留檢查：`rg "（retired instructions）|（wall-clock time）|--test canonical_backtest_workloads$|要加入 nightly|1\. \*\*把 setup|2\. \*\*把輸入"` 對本頁零命中（exit=1）。
- 事實抽查：`crates/backtest/tests/integration/canonical_backtest_workloads.rs`@`55c0e82053` 存在（`--test integration`＋`::` filter 對應）；Makefile 有 `CODSPEED_BENCH_TARGETS`（L1305）、`cargo-codspeed-build`（L1332）、`cargo-codspeed-run`（L1336）與 L1303 排除清單註解（與 EN 敘述一致）；`MIGRATION_V2.md`@ref L980 有 `## Compare backtest performance` 錨點（連結可解析）。
- 禁跑 `--drift --en-ref` 已遵守（dirty tree fail-closed，留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 同時存在多個並行工單產物（W2b 批次）：`concepts/backtesting/data-and-venues.md`、`concepts/events/order_fill_voided.md`、`concepts/index.md`、`concepts/synthetics.md`、`developer_guide/python.md` 修改中，receipts/ 新增 `concepts-index.md`、`data-and-venues.md`、`synthetics.md`。本工單僅動 `developer_guide/benchmarking.md` 與本 receipt。gate 計數差異歸因：link_check 總數 1835（dg-test-datasets 時點）→1838（本頁 +1、並行頁 +2）；term_gate strict B-pairs 319→324 為 glossary B 表他處擴充，非本頁造成（本頁未動 glossary）。
