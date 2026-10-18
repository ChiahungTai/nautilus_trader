# 文檔品質檢查報告（consistency 六維／flash 層）

**檔案**: `ai-analysis/docs-zh/developer_guide/testing.md`（W2a 對帳後）
**對照 EN**: `docs/developer_guide/testing.md`
**整體評分**: 96/100

## 新鮮度宣告（機械驗證）

- EN 當前 blob = `eac2fdeca8f3039c98646622792f13d1cb541d24`（`git hash-object`），與譯文頁首宣告的 EN blob **一致**；對齊 commit `55c0e82053` 存在（`git cat-file -t` = commit）。譯文與 EN 同步、無 stale。

## 工單重點項結論

| 重點項 | 結論 | 證據 |
| --- | --- | --- |
| 1. 等待非同步效果節語義方向（通知 channel 優先、`wait_until_async` 退路） | **PASS** | 優先序完整保留：通知 channel／測試擁有的事件優先於反覆求值（:229），兩步驟「先訂閱再讀權威狀態→每次通知後重新檢查」（:231-232，順序與 EN :284-285 一致），無合適訊號才用 `wait_until_async(...)`（:234），固定 sleep 僅限時間窗口本身是被測對象（:234）；符號真偽已驗：`pub async fn wait_until_async` 位於 `crates/common/src/testing.rs:106`（= `nautilus_common::testing`），帶 `timeout: Duration`（有界逾時語義成立） |
| 2. 機制階梯四項偏好清單與後續各節呼應 | **PASS** | 四項順序與 EN :32-35 逐項對應（型別系統→`check_*`→`debug_assert!`→`assert!`，:36-39）；呼應點一致無衝突：:28「把不變量推進型別系統」對應第 1 階、:30「新增測試或 `debug_assert!` 敘述之前先決定層」對應第 3 階、:70「`debug_assert!` 只加在測試搆得到的地方」深化第 3 階、:71 proptest 優先對應 :41「從最低層開始、輸入空間成長才升階」、:72 spec 驗收卡對應階梯表第 6 列（:50）；`nautilus_core::correctness` 的 `check_*` 家族存在（`crates/core/src/correctness.rs:242` 起 `check_predicate_true` 等） |
| 3. doctests 排程變更與 CI 描述一致 | **PASS** | :176 宣稱逐項對上 `.github/workflows/nightly-tests.yml`：workflow 名 `nightly-tests`（:1）、`schedule: cron "0 12 * * *"`（:12-13，確為排程）、job 名 "Rust doctests (Python ${{ matrix.python-version }})"（:142）、matrix `["3.13","3.14"]`（:147-149）、執行 `make cargo-test-doc`（:182）；`make cargo-test-doc` target 存在（Makefile:1006）；ZH 該節其餘命令（`cargo test --doc ... --profile nextest`）與 EN 逐字一致（見機械證據） |
| 4. 測試風格 log bullets 絕對→條件式許可語義 | **PASS** | 第一 bullet 保留「行為測試斷言回傳值／狀態變化／副作用而非日誌」＋三個理由（全域狀態、執行順序依賴、措辭變動失效）（:209 = EN :252-253）；第二 bullet 條件式許可四要素齊：「只有當日誌本身是合約時」＋例（排除機密／保留診斷脈絡）、「釋放擷取前先將存取序列化並 join 所有發射 task」（= EN "Serialize capture and join emitting tasks before releasing it"）、「對相關記錄與機密不存在做斷言」、「避免整份 transcript 斷言」（:210 = EN :254-256）；絕對禁止→條件式許可的兩段結構未遭扁平化 |

## 六維檢查結果

### 1. 自洽性 (Self-Consistency) ⚠️（僅 🟢 級）

- 🔴／🟡 無。
- 🟢 :8 導讀將 `rust.md` 稱為「Rust 開發慣例」，而 :34、:176、:225 三處均稱「Rust 指南」（EN 原文 "Rust guide"）——同一連結目標兩種名稱，建議統一為「Rust 指南」。
- 🟢 :227「## 等待非同步效果」與 :236「## mock」是全頁僅有的兩個無 EN 括注的內文標題（其餘全譯標題皆帶（English）形，如「## 測試政策（Testing policy）」）；且「## mock」為小寫（EN 標題 "## Mocks"），按 譯註 3 mock 詞條慣例可作「## 模擬（mock）」。
- 🟢 :48「真實（非 mock）」與 :82「ambient 時鐘讀取」將 mock／ambient 留裸英文，對照 譯註 3「mock（模擬）…採中譯加括注（每次）」與 :77「環境性非確定性（ambient non-determinism）」的已括注形——兩處均在括注內／形容詞位置，補括注會產生巢狀括號，屬可接受的邊緣偏離。
- 通過面：委託（order）、金融商品（instrument）、不變量（invariant）、夾具（fixture）、掛鐘（wall-clock）、處理器（handler）、型別化發布（typed publish）、閘門（gate）、回歸、效能基準等術語全頁用法與括注一致；覆蓋率表 `OptionChainSlice` 引擎欄 `-` 與 :321「沒有自己的引擎訂閱指令」敘述一致；層矩陣路徑與「新增資料型別」清單五層路徑逐一對應（同五個位置）。

### 2. 矛盾性 (Contradiction) ✅

- 全頁無互相矛盾陳述。易生疑義處均相容：:163「純 `cargo test` 對 doctest…仍然合適」與 :168-176「doctest 走 `make cargo-test-doc` target」相容（該 target 底層即 `cargo test --doc`）；:132「用 `make pytest` 而不要直接叫用 pytest」與 :134 以 make 變數調 worker 數相容；階梯「從最低層開始」與 :71「不變量橫跨整類輸入時優先 proptest」互補不衝突（升階條件正是輸入空間成長）。

### 3. 順序 (Order/Structure) ✅

- h2/h3/h4 結構與 EN 完全對應：以 `rg '^#{2,4} '` 機械抽取，EN 28 個內文標題（Testing policy→…→Adding a new data type）與 ZH 28 個一一同序；ZH 僅加掛 corpus 標準包裝（頁首 導讀／正文、頁尾 譯註）。
- 段落級順序亦忠實：EN 將 pytest 執行器說明（EN :134-139）放在 Fuzzing 節尾、Running tests 之前的位置怪異安排，譯文 :112-116 照原位保留，未擅自搬移。

### 4. 自包含 (Self-Contained) ✅

- 引用路徑全數存在（`ls` 逐項驗證）：`scripts/fuzz-adapter.sh`、`scripts/cargo-features.bash`、`scripts/ci/check_test_network.py`、`crates/common/src/live/dst.rs`、`crates/execution/src/reconciliation/ids.rs`、`crates/common/src/actor/tests.rs`、`crates/common/src/python/actor.rs`、`crates/data/tests/integration/engine/`、`python/tests/providers.py`、`python/tests/unit/common/test_actor.py`、`docs/developer_guide/{rust,test_datasets,benchmarking,spec_data_testing,spec_exec_testing}.md`、`ai-analysis/glossary.md`、`ai-analysis/README.md`。
- 連結 anchor 全部可解析：`rust.md#design-by-contract`（rust.md:276 "### Design by contract"）、`#doc-examples`（:691）、`#testing-conventions`（:806）、`test_datasets.md#dataset-categories`（test_datasets.md:7 "## Dataset categories"）；相對連結深度（`../../../docs/...`、`../../glossary.md`）自 `ai-analysis/docs-zh/developer_guide/` 出發皆正確。
- 譯註 1 宣稱的四組 `1.` 清單（Adding a new data type 五項 :327/:329/:335/:342/:346、Mechanism ladder 四項 :36-39、Waiting 兩步 :231-232、Debugging 兩步 :278-279）與實際標記數核對無誤。

### 5. 內容精準度 (Accuracy) ✅

機械逐字項全數通過（證據見文末）：fenced code blocks 逐字相同、覆蓋率表 14 列含 ✓/- 記號相同、層矩陣路徑集合相同、全頁 inline code spans EN→ZH 無一缺漏或改動（ZH 僅 +4 項且全在頁首宣告與譯註）。

事實性宣稱逐項對上 repo 實體：

- `make pytest` 平行細節：Makefile `pytest -n logical`＋`PYTEST_XDIST_AUTO_NUM_WORKERS` 取 `HOST_CPU_COUNT`、`[ "$$n" -gt 32 ] && n=32`（Makefile:1406-1413）——「每 CPU 一個 worker、上限 32」成立；`pytest: build-debug`（Makefile:1424）支撐 :136「本地使用來自 `make build-debug` 的 debug extension」；模組隔離（`--ignore=tests/unit/test_live_node.py` 後另行程跑）支撐 :132。
- `make test-scripts` 確執行 `scripts/ci/check_test_network.py`（Makefile:942，target 範圍 :897-945）；腳本行為對上 :120-122：loopback 允許（check_test_network.py:76）、保留網域 localhost/example.* 等（:62-64）、「test directories and the tail of Rust files containing a test module」（:83，=「自具名測試模組起的內容」）、live-test switch／fork-RPC option 規則（:25-27、:45）。
- fuzz 敘述：workspace 釘 `libfuzzer-sys = "0.4.13"`（Cargo.toml:195）；libFuzzer 整合在 `nautilus-live`（crates/live/Cargo.toml、crates/live/src/fuzz/mod.rs）；獨立 `publish = false` 套件＝Lighter pornin（crates/adapters/lighter/fuzz/pornin/Cargo.toml:5），`ecgfp5` 以 git rev 釘住且註解明言 "Keep the git-pinned Pornin reference outside the published adapter package"（:40）——:110 三項宣稱全數吻合。
- `cargo-test-crate-nautilus-serialization` 經 `cargo-test-crate-%` pattern target 有效（Makefile:1139；`crates/serialization` 存在）；`make cargo-ci-benches`（Makefile:1325）、`make cargo-test-debug`（:1117）、`[profile.debug-pyo3]`（Cargo.toml:445）皆存在。
- DST 節：`nautilus_common::live::dst` 路徑成立（crates/common/src/lib.rs:159 `pub mod live` + live/mod.rs:23 `pub mod dst`）；`surface` 探針在 dst.rs:183/201（"Compile-time probe of the DST re-export surface"）；`nautilus_core::time` 成立（crates/core/src/lib.rs:87）。
- `OptionChainManager` 存在（crates/data/src/option_chains/manager.rs）；`TestInstrumentProvider`（providers.py:42）與 `TestDataProvider`（providers.py:31 re-export、:37 `__all__`）可自 `python/tests/providers.py` 取用。

### 6. Signal/Noise Ratio ✅

- 譯文側增值訊號明確：導讀（頁面定位＋入門路徑）、譯註 1（`1.` 標記慣例解釋，避免讀者誤判編號錯誤）、譯註 2（深 import 檢查結論）、譯註 3（未登錄 glossary 詞彙的完整處理決策）。
- 2 處 EN blockquote（:14、:138）為 corpus 保留 EN 規範句慣例（與 dg-spec-exec-testing 報告所記同源），屬可接受冗餘。
- 表格與命令區塊為上游鏡像，是本頁功能（測試總論）必要內容；無填充段落。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🟢 | 自洽 | :8 | 導讀稱 rust.md 為「Rust 開發慣例」，其餘三處（:34、:176、:225）均稱「Rust 指南」；同一文件兩名 |
| 🟢 | 樣式 | :227、:236 | 「## 等待非同步效果」「## mock」為全頁僅有兩個無 EN 括注的內文標題；後者且為小寫（EN "## Mocks"） |
| 🟢 | 自洽 | :48、:82 | 「（非 mock）」「ambient 時鐘讀取」留裸英文，與 譯註 3 括注慣例／:77 已括注形不一致（均為巢狀括號避讓位置，屬邊緣偏離） |

## 改善建議

1. :8「Rust 開發慣例」改「Rust 指南」，與 :34、:176、:225 及 EN "Rust guide" 對齊。
2. 可選：:236 標題改「## 模擬（mock）」、:227 補括注「## 等待非同步效果（Waiting for asynchronous effects）」，使標題括注慣例全頁一致；不改亦不影響語義。
3. 可選：:82「ambient 時鐘讀取」改「環境性（ambient）時鐘讀取」之類的輕量括注，與 :77 用語呼應。

## 機械驗證證據

- `git hash-object docs/developer_guide/testing.md` → `eac2fdeca8f3039c98646622792f13d1cb541d24`（= 譯文頁首宣告，exit 0）；`git cat-file -t 55c0e82053` → commit（exit 0）。
- Fenced code blocks：awk 抽取 bash fence 內容後 `diff` → 無輸出（exit 0），EN/ZH 各 26 行逐字相同。
- 標題結構：`rg '^#{2,4} '` 兩檔各 28 個內文標題，順序一一對應。
- 覆蓋率表：14 列（含 ✓/- 記號）正規化空格後 `diff` 無輸出（exit 0）。
- 層矩陣：反引號路徑抽取 `sort` 後 `diff` 無輸出（exit 0）。
- Inline code spans：`rg -o '`[^`]+`' | sort | uniq -c` → EN 128 個 unique span 全部在 ZH 以相同次數出現；ZH 多出 4 項（`1.`、`55c0e82053`、`eac2fdeca8f3039c98646622792f13d1cb541d24`、`nautilus_trader\.(model|common)\.` 及 `nautilus_trader.model`/`._libnautilus` 各 +1）全數歸因於頁首宣告與譯註，非譯文漂移。
- IntelliJ 命令字串 `test --package nautilus-model --lib data::bar::tests::test_get_time_bar_start::case_1` 兩檔逐字相同（rg 命中比對）。
- nightly-tests 宣稱：`.github/workflows/nightly-tests.yml` rg 命中 name（:1）、cron（:12-13）、doctest job（:142）與 matrix 3.13/3.14（:147-149）、`make cargo-test-doc`（:182）。
- Makefile／Cargo.toml／crate 符號：本文「內容精準度」節所引 `path:line` 均為 rg/ls 實際命中位置。
- 譯註 2 深 import 宣稱：rg `nautilus_trader\.(model|common)\.` 於譯文 → 0 命中，與譯註說法一致。

_檢查層級：L1 靜態全文＋機械字串比對；產出時間：2026-10-17；檢查範圍：單檔內部一致性＋與 EN 之結構／逐字對照（flash 層）。_
