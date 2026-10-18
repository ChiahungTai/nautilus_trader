# 效能基準（Benchmarking）

> 原文：[docs/developer_guide/benchmarking.md](../../../docs/developer_guide/benchmarking.md) · 最後對齊 `55c0e82053` · EN blob: `6db6b5157ba6946e5eaf470451d918585a9d585b`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 效能基準的撰寫、執行與剖析指南：工具選型（Criterion 量掛鐘（wall-clock）時間、iai 量指令數、CodSpeed 以 CPU 模擬做穩定比較、flamegraph 做呼叫堆疊剖析）、目錄佈局與註冊方式（含 nightly CI 效能工作流與 CodSpeed 子集）、本地執行指令、發布級量測程序（`bench-lto` profile、主機靜置、ASLR），以及入門範本。效能基準的範圍、證據要求與 CI 政策屬 repo 根目錄的 `BENCHMARKING.md`。

## 正文

用本指南撰寫、執行與剖析 NautilusTrader 的效能基準。內容涵蓋效能基準的佈局、範例、本地指令，以及發布結果的量測程序。

效能基準的範圍、證據要求與 CI 政策，見 repo 根目錄的 [`/BENCHMARKING.md`](../../../BENCHMARKING.md)。

---

## 工具總覽（Tooling overview）

依工作與結果選擇工具：

| 工具                                                       | 測量什麼                            | 用於                                    |
| ---------------------------------------------------------- | ----------------------------------- | --------------------------------------- |
| [Criterion](https://docs.rs/criterion/latest/criterion/)   | 帶信賴區間的掛鐘（wall-clock）時間 | 約 100 ns 以上的操作與經過時間          |
| [iai](https://docs.rs/iai/latest/iai/)                     | Cachegrind 下的退役 CPU 指令        | 小型、確定性的操作與變更偵測            |
| [CodSpeed](https://codspeed.io/docs/instruments/cpu)       | 模擬的 CPU 成本與快取行為           | 確定性 CPU 工作的穩定 pull request 比較 |
| [flamegraph](https://github.com/flamegraph-rs/flamegraph)  | 取樣的呼叫堆疊剖析                  | 在具代表性的慢路徑中定位工作            |

Criterion 報告的是使用者可見的經過時間。iai 對相同的 binary、toolchain 與輸入產生穩定計數，且不需要主機噪音控制。

> Compare iai results only under the same code generation assumptions, and use Criterion when elapsed time is the required result.

只在相同的程式碼生成假設下比較 iai 結果；當需要的是經過時間時，使用 Criterion。

---

## 目錄佈局（Directory layout）

每個 crate 把自己的效能基準放在本地 `benches/` 資料夾：

```text
crates/<crate_name>/
└── benches/
    ├── foo_criterion.rs
    └── foo_iai.rs
```

在 crate 的 `Cargo.toml` 中明確註冊每個效能基準，`cargo bench` 才會發現它：

```toml
[[bench]]
name = "foo_criterion"
path = "benches/foo_criterion.rs"
harness = false

[[bench]]
name = "foo_iai"
path = "benches/foo_iai.rs"
harness = false
```

要使用 nightly CI 效能工作流，先註冊該效能基準。若 workspace `Makefile` 的 `CI_BENCH_CRATES` 未包含所屬 crate，把它加進清單。在 CPU 模擬能保留該效能基準想量測的內容時，把確定性的 Criterion 目標加入 `CODSPEED_BENCH_TARGETS`。不要把 iai、Criterion 的 `iter_custom` 或 `with_filter` API、依賴作業系統的工作，或並行的掛鐘（wall-clock）時間效能基準加入 CodSpeed 子集。

---

## 撰寫 Criterion 效能基準（Writing Criterion benchmarks）

- **設置**：把迭代之間保持不變的所有工作，放在外圍程式碼或 `iter_batched_ref` 的 setup 閉包，置於傳給 `iter` 的主體之外。
- **輸入**：把輸入包進 `black_box`，讓最佳化器無法把它們折疊掉。
- **有變動的 bench**：用 `iter_batched_ref` 把輸入的 `Drop` 排除在計時區之外；否則捨棄大型擁有結構會主宰量測結果。
- **吞吐量**：為尺寸參數化的群組加上 `Throughput::Elements(n)`，讓 Criterion 報告每元素吞吐量。
- **意圖**：註明該效能基準在量什麼（熱路徑（hot path）、最壞情況或冷快取（cache-cold）情況），讓讀者明白它的退化意味著什麼。

```rust
use std::hint::black_box;

use criterion::{BatchSize, BenchmarkId, Criterion, Throughput, criterion_group, criterion_main};

const SIZES: &[usize] = &[10, 100, 1_000];

fn bench_my_op(c: &mut Criterion) {
    let mut group = c.benchmark_group("module/my_op");

    for &n in SIZES {
        group.throughput(Throughput::Elements(n as u64));
        group.bench_with_input(BenchmarkId::from_parameter(n), &n, |b, &n| {
            b.iter_batched_ref(
                || populate(n),
                |state| state.run(black_box(n)),
                BatchSize::SmallInput,
            );
        });
    }

    group.finish();
}

criterion_group!(benches, bench_my_op);
criterion_main!(benches);
```

---

## 撰寫 iai 效能基準（Writing iai benchmarks）

`iai` 要求無參數的函式。用於小型、純粹的操作，讓量得的指令數聚焦在預期的工作上。

```rust
use std::hint::black_box;

fn bench_add() -> i64 {
    let a = black_box(123);
    let b = black_box(456);
    a + b
}

iai::main!(bench_add);
```

記憶體配置、隨機性與系統呼叫會把它們自己的指令加進結果。把變數 setup 放在被量測函式之外，並比較同一 toolchain 與 target 產生的計數。

---

## 在本地執行 bench（Running benches locally）

| 目標                            | 指令                                                                 |
| ------------------------------- | -------------------------------------------------------------------- |
| 單一 crate 的所有 bench         | `cargo bench -p nautilus-execution`                                  |
| 單一核心 bench 模組             | `cargo bench -p nautilus-execution --bench matching_core`            |
| 單一引擎 bench 模組             | `cargo bench -p nautilus-execution --bench matching_engine`          |
| 單一核心 bench 名稱樣式         | `cargo bench -p nautilus-execution --bench matching_core -- iterate` |
| 單一引擎 bench 名稱樣式         | `cargo bench -p nautilus-execution --bench matching_engine -- submit`|
| 快速煙霧測試（smoke run，低取樣數）| `cargo bench ... -- --quick`                                      |
| nightly 已註冊的所有 bench      | `make cargo-ci-benches`                                              |
| 建置 CodSpeed 子集              | `make cargo-codspeed-build`                                           |
| 檢查已建置的 CodSpeed 子集      | `make cargo-codspeed-run`                                             |

Criterion 把 HTML 報告寫到 `target/criterion/`。開啟 `target/criterion/report/index.html`。報告包含每個 bench 的小提琴圖、信賴區間，以及與前次執行保存基準線的比較。

`make install-tools` 會安裝釘選版本的 `cargo-codspeed`。本地執行 CodSpeed 可確認選定的效能基準目標能建置並註冊，但不會上傳量測結果；量測與上傳結果由 `.github/workflows/performance.yml` 的 `codspeed-benchmarks` job 負責。

### 標準回測工作負載（Canonical backtest workloads）

標準的回測案例使用入庫檔案 `test_data/btc-perp-20211231-20220201_1m.csv` 的前 10,000 列。一份共享的夾具（fixture）驅動純重放（replay-only）、排程市價委託（market order）、被動限價委託（limit order）與 bar-EMA 四種情境。正確性測試與兩條計時路徑使用相同的夾具（fixture）載入器與精確的結果指紋（fingerprint）。

先執行語意檢查：

```bash
CARGO_BUILD_JOBS=16 cargo test --locked -p nautilus-backtest \
    --test integration canonical_backtest_workloads::
```

接著以測試模式執行 Criterion，確認每個受影響的效能基準案例都能執行而不收集樣本：

```bash
CARGO_BUILD_JOBS=16 cargo bench --locked -p nautilus-backtest \
    --bench engine -- canonical --test
```

`run_preloaded` 案例在回傳的 `iter_custom` 期間之外載入 CSV 並建置引擎。`load_build_run` 案例則包含 CSV 載入、引擎設置、資料註冊與 `BacktestEngine::run`。兩者都把結果投影與指紋（fingerprint）驗證排除在回報的期間之外，同時仍在每次量測迭代之後檢查結果。

已發布的基準線、量測記錄與目前的剖析（profile）目標，見 [`crates/backtest/benches/BENCHMARKS.md`](../../../crates/backtest/benches/BENCHMARKS.md)。

跨版本的回測比較程序，見 [v2 遷移指南](../../../MIGRATION_V2.md#compare-backtest-performance)。

---

## 為發布量測 Criterion（Measure Criterion for publication）

將被報告或發布的 Criterion 結果，使用 `bench-lto` profile。該 profile 繼承自 `release`，保留完整除錯符號、啟用 fat LTO，並使用單一程式碼生成單元。預設的 `bench` profile 同樣保留完整除錯符號但不做 LTO，較適合本地迭代。

1. 讓機器靜置（quiesce）。在 Linux 上，當你管理該主機且能還原其先前狀態時，把 CPU governor 設為 `performance`：

   ```bash
   sudo cpupower frequency-set -g performance
   ```

1. 在 Linux 上，對效能基準行程停用 ASLR，並以 `bench-lto` 執行選定的效能基準：

   ```bash
   setarch "$(uname -m)" -R cargo bench --profile bench-lto -p <crate> --bench <name>
   ```

1. 執行多個完整 session，並回報各案例使用的是最佳值還是中位數。

1. 隨結果一併記錄 CPU 型號、kernel 或作業系統、Rust toolchain 與建置 profile：

   ```text
   Hardware: <CPU model>, <kernel or operating system>
   Toolchain: <rustc version>
   Profile: bench-lto (release + lto = "fat" + codegen-units = 1, debug = full)
   ```

更深入的分析，可在韌體中控制超執行緒（hyper-threading）與動態頻率調節。發布結果在這些控制與主機平常狀態不同時，必須記錄下來。

iai 在 Cachegrind 的虛擬 CPU 模型下執行，因此主機靜置（quiesce）、頻率調節與 ASLR 都不影響其指令數。執行 iai 不需要 Criterion 的噪音控制。

---

## 產生火焰圖（Generating a flamegraph）

`cargo-flamegraph` 為單一 bench 產生取樣的呼叫堆疊剖析。當效能基準退化、且肇事的內層呼叫不明時使用它。

1. 每台機器安裝一次：

   ```bash
   cargo install flamegraph
   ```

2. 以 `bench` profile 執行特定 bench：

   ```bash
   cargo flamegraph --bench matching -p nautilus-common --profile bench
   ```

3. 在瀏覽器開啟 `flamegraph.svg`，放大熱路徑（hot path）。

### Linux

必須有 `perf` 可用。在 Debian/Ubuntu：

```bash
sudo apt install linux-tools-common linux-tools-$(uname -r)
```

若 `perf_event_paranoid` 阻擋執行：

```bash
sudo sh -c 'echo 1 > /proc/sys/kernel/perf_event_paranoid'
```

值 `1` 通常足夠。之後設回 `2`（預設），或透過 `/etc/sysctl.conf` 持久化。

### macOS

`DTrace` 需要 root，因此 `cargo flamegraph` 必須以 `sudo` 執行。

:::warning
以 `sudo` 執行會在 `target/` 中建立 root 擁有的檔案，導致後續 `cargo` 指令出現權限錯誤。你可能需要手動移除 root 擁有的檔案，或執行 `sudo cargo clean`。
:::

```bash
sudo cargo flamegraph --bench matching -p nautilus-common --profile bench
```

`bench` profile 保留完整除錯符號，因此火焰圖（flamegraph）能以可讀的函式名稱渲染，又不會讓 production binary 膨脹（後者仍使用 `panic = "abort"` 並以 `[profile.release]` 建置）。

> **注意** 效能基準 binary 以 workspace `Cargo.toml` 定義的自訂 `[profile.bench]` 編譯。該 profile 繼承自 `release` 並設 `debug = "full"`，同時保留完整最佳化*與*除錯符號，讓 `cargo flamegraph` 或 `perf` 等工具產生人類可讀的堆疊追蹤。

---

## 範本（Templates）

入門檔案位於 [`docs/dev_templates/`](../../../docs/dev_templates/)：

- **Criterion**：[`criterion_template.rs`](../../../docs/dev_templates/criterion_template.rs)
- **iai**：[`iai_template.rs`](../../../docs/dev_templates/iai_template.rs)

把範本複製進目標 crate 的 `benches/`，調整 import 與群組名稱，在 `Cargo.toml` 註冊，然後開始量測。

## 譯註

1. 「Retired CPU instructions under Cachegrind」的 retired 為 CPU 體系術語（指令退役＝已完成執行的指令），譯作「退役 CPU 指令」——retirement 詞族依 glossary C 表自然化，不加括注。
2. 原文以 `---` 水平線分隔各大節，譯文照原文保留。
3. 「Measure Criterion for publication」清單沿用原文全部以 `1.` 起頭的寫法（markdown 渲染自動編號）。
4. 詞語登錄現況：profile（Cargo profile 語境）與 governor 已列 glossary A 表；wall-clock（掛鐘（wall-clock））、flamegraph（火焰圖（flamegraph））、fingerprint（指紋（fingerprint））、smoke run（煙霧測試（smoke test / smoke run））、fixture（夾具（fixture））已列 glossary B 表，譯文逐處括注；benchmark（效能基準）、retirement（退役，含 retired instructions 詞族）已列 glossary C 表自然化不括注；bench、toolchain、pull request 等 Cargo／量測生態詞（Criterion、iai、CodSpeed、Cachegrind、ASLR、LTO 為專名）保留英文，與 quiesce（靜置）、cache-cold（冷快取）同為 glossary 尚未收錄的詞（建議已列於翻譯報告，待裁決）。
