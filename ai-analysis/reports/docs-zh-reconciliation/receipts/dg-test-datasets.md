# Receipt：developer_guide/test_datasets.md 對帳（W2b 尾段）

- 目標頁：`ai-analysis/docs-zh/developer_guide/test_datasets.md`（EN `docs/developer_guide/test_datasets.md`）
- 對齊基準：`709d414aa8` → `55c0e82053`（EN blob `55fcc8d26a4d52aee54f4a0c7c49253f1fc99b72`）
- diff 規模：41+/44−（85 行 tier）；檔頭已寫入新基準＋blob
- 頁域要求：與 dg/testing 成稿語彙對照——新引入的「準備夾具（fixture）」語彙與 dg-testing L152「執行完整套件前，先準備大型測試夾具（fixture）」對齊；「資料集類別（Dataset categories）」節名與節體保留（dg-testing 引用之錨點 `test_datasets.md#dataset-categories` 指向 EN 頁，EN 未動即解析，zh 側節名不變）
- 日期：2026-10-17

## 逐節分類→處置

分類統計：A×3｜C×8（共 11 個 hunk/處置單元；節級就高原則已套用）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 檔頭＋導讀（zh-only） | – | 基準改 `55c0e82053`＋EN blob；導讀補「與大型資料的準備指令」反映新增準備流程 |
| 資料集類別 | C | 整節重譯：`ensure_test_data_exists()` 行為反轉（下載＋驗證 → 只檢查本機檔案，缺件測試失敗並指名設定指令）；新增 `prepare-test-data` 指令塊與四項行為（下載缺失／驗證每個夾具（fixture）／替換校驗和不符快取、manifest 不變／拒絕且移除不符下載＋CI 還原快取後執行）＋`TEST_DATA_ROOT_PATH`；user-fetched 段 applies when 句式＋「此限制同時涵蓋公開 repo 與公開 R2 儲存桶」 |
| 必備 metadata（兩處表格） | A | `user‑facing`（U+2011）→ `user-facing` 連字號正規化，zh 無對應詞，不變 |
| 必備 metadata（user-fetched 彈性段） | C | 單段重譯為「對 user-fetched 資料集：」＋兩 bullet（省略 `file`/`sha256`/`size_bytes` 條件；供應商按帳號或請求產生確切檔案時 `original_url` 彈性）——EN 條件句倒裝為先決句 |
| 儲存格式 | – | EN 未變（EN 引文 blockquote 為 corpus 慣例形態，多頁先例，保留） |
| 命名慣例 | – | EN 未變 |
| 編整工作流（簡單檔案 code） | A | `curate-dataset.sh` 參數 `<licence>` → `<license>` 逐字同步（EN 表欄位名 `licence` 不變，zh 表隨之不變） |
| 編整工作流（user-fetched pipeline 步驟 2） | C | 「本機抓取指令或輔助函式」→「…或腳本」（helper → script） |
| 新增資料集（步驟 6） | C | 「需要共享 testkit 存取時，加上路徑輔助函式」→「需要時，加入共享的測試資料路徑函式」（shared 修飾對象改變）；七項編號不變 |
| 新增資料集（`#[ignore]` 句） | C | 主從倒裝重譯：「若某個…Rust 測試預期不會在預設 CI 執行，偏好 `#[ignore]`」 |
| 測試執行器循序化 | C | EN 整節刪除——zh 刪節（含 toml code 塊）＋譯註 1（serialization＝循序執行）隨刪；證據：`.config/nextest.toml`@`55c0e82053` 僅剩 `serial-tests` 群組（`large-data-tests` 已移除）、`git grep large-data-tests 55c0e82053 -- docs` 零命中——屬刪除而非搬移，不入待分流 |
| 再生成資料集（步驟清單） | C | 新增步驟 5（替換 `test_data/large/` 快取檔案＋執行準備指令驗證＋`TEST_DATA_ROOT_PATH` 對應快取）、Commit 順延為步驟 6；EN 改重複 `1.` 樣式（六項），zh 沿用連續編號（渲染等價），譯註同步改「六個步驟」 |
| 再生成資料集（Tardis cargo） | A | `cargo test -p nautilus-tardis --features arrow test_curate_deribit_deltas …` 逐字同步 |
| 執行教學 | C＋A | 「建置 V2 Python 套件」→「建置 Python 套件」（V2 宣稱棄用）；code block 兩處 `UV_PROJECT_ENVIRONMENT="$PWD/.venv" \` 行逐字刪除，其餘命令字串不動 |
| 舊版資料集 | – | EN 未變 |
| 譯註（zh-only） | – | 譯註 1 隨刪節移除；編號重排 1–3；譯註 1（原 2）改述六步驟編號樣式 |

## C 類重譯要點（每節最易錯三件事）

- **資料集類別**：① `ensure_test_data_exists()` 語義整個反轉——舊譯「首次使用時下載檔案並驗證完整性」已失效，現在只檢查本機檔案，照舊譯會讓讀者誤以為測試會自動下載；② 下載/驗證職責移到 `prepare-test-data` 指令——「下載缺失／驗證受版控校驗和 manifest 中每個夾具（fixture）／替換不符快取且 manifest 不變／拒絕並移除不符下載」四個行為缺一不可；③ user-fetched 段限制範圍改為明示列舉（同時涵蓋公開 repo 與公開 R2 儲存桶），applies when 取代 is used when。
- **必備 metadata（user-fetched 彈性段）**：① 兩個彈性條件各自獨立成 bullet——省略欄位條件（沒有單一 committed 或鏡像產物）與 `original_url` 彈性條件（供應商按帳號/請求產生確切檔案）不可再併一句；② EN 把 when 子句倒裝為先決句＋In that case，條件與結論順序對調，照舊譯會保留舊語序；③ `target_files` 的權威僅及本機輸出檔案，不可擴權成整個 metadata 的權威。
- **新增資料集（步驟 6＋`#[ignore]` 句）**：① 步驟 6 的 shared 修飾對象從「存取」改為「函式」——「共享的測試資料路徑函式」；② `#[ignore]` 句主從倒裝，判準仍是「預設 CI 不預期執行」；③ 相鄰「測試執行器循序化」整節消失，七項清單編號不受影響。
- **測試執行器循序化（刪節）**：① EN 是刪除不是搬移——`.config/nextest.toml`@ref 已無 `large-data-tests` 群組、docs/ 全域零命中，故 zh 刪節而非移「待分流」；② 譯註 1（serialization 消歧）隨節刪除，留著會指向不存在的節；③ 刪節後 `#[ignore]` 句與 pytest guard 直接相接，已確認語境銜接。
- **再生成資料集**：① 新步驟 5 插在「上傳 R2」與「commit」之間——順序即操作序（先替換快取驗證再 commit），不可後移；② EN 編號改重複 `1.`（六項），zh 沿用連續編號（渲染等價），譯註同步；③ `--features arrow` 逐字核對（偏差＝錯誤）。
- **執行教學**：① V2 已棄——保留「V2 Python 套件」會是多出的事實宣稱；② 兩處 `UV_PROJECT_ENVIRONMENT` 行逐字刪除；③ 其餘命令字串（`make build-debug`／`NAUTILUS_DATA_DIR`／`uv run --project python --no-sync`）逐字不動。

## 新術語待辦（glossary 未收，建議裁決）

- 無新 prose 術語。`prepare-test-data`（bin 名）與 `TEST_DATA_ROOT_PATH`（環境變數）依機械規則保留原文，無需 glossary 條目，備查；「受版控（tracked）」「下載入口（entry point）」為描述性自然化譯法。

## 待分流清單

無（「Test runner serialization」屬刪除非搬移——`.config/nextest.toml`@`55c0e82053` 僅剩 `serial-tests` 群組、`git grep large-data-tests 55c0e82053 -- docs` 零命中）。

## 未涵蓋變更＝零聲明

`git diff 709d414aa8..55c0e82053 -- docs/developer_guide/test_datasets.md` 全部 8 個 hunk 均已分類處置（對應上表 11 個處置單元），無未分類 hunk。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1835 link(s) all resolve`，exit=0（corpus 全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings，含本頁 0 findings 硬要求達成）。
- 殘留檢查：`rg "循序化|nextest|large-data-tests|UV_PROJECT_ENVIRONMENT|V2 Python|輔助函式|首次使用時下載"` 對本頁零命中（exit=1）；`rg "licence"` 僅命中 metadata 表欄位 `licence` 與「`licence` 與 `added_at`」prose——EN 表欄位名未變，正當保留。
- 事實抽查：`scripts/curate-dataset.sh`@ref 參數為 `<license>`（EN code 同步）；`cargo test -p nautilus-tardis --features arrow` 與 EN 逐字一致；錨點面——EN 頁 `## Dataset categories` 節未動，dg-testing zh L152 連結目標（EN 頁錨點）解析不受影響。
- 禁跑 `--drift --en-ref` 已遵守（dirty tree fail-closed，留給主 session commit 後統一驗）。

## 並行變更聲明

工作期間 working tree 有其他並行工單的修改：`ai-analysis/docs-zh/concepts/backtesting/apis-and-runs.md`、`bar-execution.md`、`fill-models.md`、`ai-analysis/docs-zh/developer_guide/markdown_style.md`，以及未追蹤 receipt `receipts/bar-execution.md`。上述 gate 計數（1835 links／319 B-pairs）是含並行修改後的 corpus 總數；本工單只動 `ai-analysis/docs-zh/developer_guide/test_datasets.md` 與本 receipt，gate 結果若與其他 receipt 數字不同（如 dg-testing 的 1821／302），歸因於並行變更的計數漂移。
