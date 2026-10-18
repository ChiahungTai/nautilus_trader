# 測試（Testing）

> 原文：[docs/developer_guide/testing.md](../../../docs/developer_guide/testing.md) · 最後對齊 `55c0e82053` · EN blob: `eac2fdeca8f3039c98646622792f13d1cb541d24`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 的測試總論——整套測試方法論的入口：測試政策（機制階梯與投影規則，決定哪種技術適用於哪種模組）、屬性測試（property-based testing）與模糊測試（fuzzing）、Python／Rust 測試的執行方式與風格、覆蓋率政策、對 Rust／Python 除錯，以及資料型別測試的層級矩陣。想學 NT 測試體系（單元／整合／驗收／nightly）的讀者從本頁出發，再依連結深入 [Rust 開發慣例](../../../docs/developer_guide/rust.md)與 spec 測試兩份文件。

## 正文

自動化測試是這個交易平台的可執行規格：記錄預期行為、支撐有信心的重構，並在回歸到達 production 之前攔截。測試同時提供複雜流程的範例與快速的 CI 回饋，讓問題提早浮現。

> They document intended behavior, support confident refactoring, and catch regressions before production.

套件涵蓋以下類別：

- 單元測試
- 整合測試
- 驗收測試
- 效能測試
- 屬性測試（property-based tests）
- 模糊測試（fuzzing）
- 記憶體洩漏（memory leak）測試

## 測試政策（Testing policy）

測試與 runtime 合約構成同一套設計體系。[合約式設計（design by contract）](../../../docs/developer_guide/rust.md#design-by-contract)階梯盡可能把不變量（invariant）推進型別系統；下面的測試階梯則透過更大的輸入空間與更豐富的執行模型，逐級處理剩餘的未知。每一層都把覆蓋延伸到下一層觸及不到的輸入或執行狀態。

不是每個模組都需要每種技術。在新增測試或 `debug_assert!` 敘述之前，先用本節決定哪些層適用。

### 機制階梯（Mechanism ladder）

runtime 合約在 [Rust 指南](../../../docs/developer_guide/rust.md#design-by-contract)說明。偏好順序如下：

1. 型別系統。
1. API 邊界用 `nautilus_core::correctness` 的 `check_*`。
1. 內部不變量（invariant）用 `debug_assert!`。
1. 健全性（soundness）關鍵或常開的檢查用 `assert!`。

測試層級遵循平行的升階。從能證明重點的最低層開始；只有當該層不再能偵測回歸、或輸入空間成長到超過人工挑選的案例時，才往上爬。

| 層級                       | 觸發條件                                                        |
| -------------------------- | --------------------------------------------------------------- |
| 單元測試（unit test）      | 單一函式或狀態轉移有一組小而可枚舉的案例。                      |
| 參數化測試（parametrized） | 同一形狀在離散輸入（委託（order）方向、狀態、金融商品（instrument））間重複出現。 |
| 屬性測試（property-based test） | 某個不變量（invariant）必須對心智無法枚舉的整類輸入成立。  |
| 整合測試（integration test） | 多個模組透過真實（非 mock）的引擎或 runtime 互動。            |
| 模糊測試（fuzz test）      | 不受信任或對抗性的位元組進入解析器、解碼器或 wire 格式處理器（handler）。 |
| Spec 驗收測試（spec acceptance test） | 行為取決於 live venue（交易場所）合約（見 `spec_exec_testing.md`）。 |
| 確定性模擬                 | 正確性取決於 task 排程、逾時或掛鐘（wall-clock）順序。         |
| 形式驗證（formal verification） | 純函式有明確的不變量（invariant）與值得證明的有界輸入空間。 |

形式驗證這一階是願景性質：workspace 尚未引入任何 Kani 或 Prusti harness。該列記錄的是未來採用驗證器時的升階條件，不是現行義務。

### 投影規則（Projection rule）

模組形狀決定哪些層值得投入。不是每個模組都需要完整階梯。以模組粒度套用本規則，而非 crate 粒度：一個 adapter crate 同時含有純解析器與 I/O 密集的 client 迴圈，每一列各適用於不同部分。

| 模組形狀                             | 適用層級                                   | 範例                                    |
| ------------------------------------ | ------------------------------------------ | --------------------------------------- |
| 純函式、有明確不變量（invariant）    | 單元、參數化、屬性、模糊                    | 對帳（reconciliation）核心、投資組合（portfolio）數學 |
| 純函式、未宣示不變量（invariant）    | 單元、參數化、屬性、模糊                    | codec、adapter 解析器、格式化器         |
| 有狀態、同步                         | 單元、參數化、對轉移做屬性測試（property test） | cache、order book                    |
| 有狀態、非同步                       | 單元、整合、確定性模擬                      | live 引擎、execution manager           |
| I/O 密集、venue（交易場所）合約      | 整合、spec 驗收、邊界模糊測試（fuzz）       | adapter client 迴圈                    |

### 何時不該加覆蓋（When not to add coverage）

- 只有在測試搆得到的地方才加 `debug_assert!`。release build 會剝除該檢查，因此從未被執行到的斷言沒有訊號。一個針對性單元測試即可算作 harness；proptest 或模糊測試（fuzz）harness 能放大訊號。
- 當不變量（invariant）橫跨整類輸入時，優先 proptest 而非手寫邊界案例測試。針對性單元測試對已知的 venue（交易場所）異常行為、以及作為縮減後反例的回歸重現器，仍然有效。
- 不要把 live spec 驗收卡重複寫成整合測試，改用連結指向它。
- 不要用斷言語言或框架本身保證的測試墊高覆蓋率（如 `Some(..)` 之後的 `Option::is_some`、`push` 之後的 `Vec::len`）。

### DST 準備（DST readiness）

確定性模擬測試（DST）要求 runtime 不含環境性非確定性（ambient non-determinism）。將模組升級到在 DST 下執行之前，先驗證以下各項：

- 時間、task、runtime 與訊號原語都經由 `nautilus_common::live::dst` 路由，而不是直接使用 `tokio`。掛鐘（wall-clock）讀取經由 `nautilus_core::time` 的接縫（seam），而不是在呼叫點直接呼叫 `SystemTime::now()`。
- 迭代順序會影響行為的狀態映射使用 `IndexMap` 或 `IndexSet`，而非預設雜湊集合。
- 控制平面（control plane）路徑上的每個 `tokio::select!` 都設定 `biased`，讓輪詢順序固定。
- 沒有任何 `Instant::now()`、`SystemTime::now()`、`tokio::signal::ctrl_c`、`std::thread::spawn` 或 `tokio::task::spawn_blocking` 呼叫逃出接縫（seam）。阻塞執行緒與 OS 執行緒原語會像 ambient 時鐘讀取一樣破壞 madsim 的確定性。
- 對重放（replay）敏感的 ID（`trade_id`、`venue_order_id`）是其輸入的純函式；見 `crates/execution/src/reconciliation/ids.rs`。其他對帳（reconciliation）路徑上的暫時性事件 UUID 不需要是確定性的。

`crates/common/src/live/dst.rs` 的 `surface` 探針只釘住重新匯出的形狀；它不檢查呼叫端是否真的使用接縫（seam）。強制靠審查。每當新的 async 模組進入 workspace、或既有模組加入新的控制平面（control plane）排程時，就跑一次稽核。

## 屬性測試（Property-based testing）

屬性測試（property test）驗證邏輯對*所有*有效輸入成立，而不只是人工挑選的範例。我們在 Rust 中使用 [`proptest`](https://altsysrq.github.io/proptest-book/intro.html) 來強制不變量（invariant）。

- **適用場景：** 核心領域型別（`Price`、`Quantity`、`UnixNanos`）、會計引擎、撮合引擎（matching engine）與狀態機。
- **範例不變量（invariant）：**
  - 往返序列化：`parse(to_string(value)) == value`
  - 反運算：`(A + B) - B == A`
  - 遞移性：`If A < B and B < C, then A < C`

## 模糊測試（Fuzzing）

模糊測試（fuzzing）向系統注入非結構化或惡意資料，驗證系統能優雅地失敗。

- **適用場景：** 網路邊界、交易所資料解析器（JSON、FIX、WebSocket feed）、複雜狀態機。
- **目標：** 系統遇到畸形資料時回傳 `Result::Err`，絕不 panic、懸掛或洩漏記憶體。

adapter 的 fuzz binary 註冊在各 adapter 套件內，由其 `fuzz` feature 閘控。從 repo 根目錄執行單一 adapter 的所有已註冊 target：

```bash
scripts/fuzz-adapter.sh derive
```

workspace 釘住 `libfuzzer-sys`，共享的 libFuzzer 整合由 `nautilus-live` 持有。另有一個獨立的 `publish = false` 套件，僅保留給「其依賴不得進入已發布 adapter 依賴圖」的 fuzz target。Lighter 以 git 釘住的 Pornin 差分 oracle 就是這樣一個依賴。

建構或修改核心型別時，撰寫屬性測試（property test）涵蓋數學邊界。

效能測試協助效能關鍵元件演化。

以 [pytest](https://docs.pytest.org) 執行測試，這是我們的主要測試執行器。使用參數化測試與夾具（fixture）（如 `@pytest.mark.parametrize`）避免重複程式碼並增進清晰度。

## 執行測試（Running tests）

CI 透過 `make test-scripts` 執行 `scripts/ci/check_test_network.py`，標記使用非本地字面位址的直接網路呼叫、明確的 live 測試開關，以及 fork-RPC 選項。它檢查測試目錄，以及 Rust 檔案中自具名測試模組起的內容。回送（loopback）位址與保留的夾具（fixture）網域是允許的。

**檢查限制**：此啟發式不解析變數目的地、不跟進對其他程式碼的呼叫，也不強制網路隔離。

### Python 測試

Python 測試套件位於 `python/tests/`，測試 Rust 支撐的 PyO3 套件。它需要已建置的 extension module，並使用 `python/` 下的 Python 專案。從 repo 根目錄執行：

```bash
make pytest
```

該 Makefile target 會把某些測試模組隔離在個別的 pytest 行程中，避免全域 Rust 狀態衝突。請使用 `make pytest`，而不要直接叫用 pytest。

`make pytest` 以 pytest-xdist 平行執行測試，每 CPU 一個 worker、上限 32。設定 `PYTEST_XDIST_AUTO_NUM_WORKERS` 可改變 worker 數，例如 `make pytest PYTEST_XDIST_AUTO_NUM_WORKERS=8`。

本地 `make pytest` 使用來自 `make build-debug` 的 debug extension；CI 測的是 release wheel。不要在 `python/tests/` 寫用 `pytest.raises(BaseException)` 或類似寬捕捉、在行程內探測 Rust panic 路徑的案例。

> These tests can appear to pass against the debug build and abort the interpreter against the release wheel.

對容易 abort 的 PyO3 或 FFI 方法，驗證 Python 簽名與參數名，或把呼叫隔離在子行程中。

對已註冊的 Rust 效能基準集：

```bash
make cargo-ci-benches
```

CI 未接入任何標準的 Python 效能套件。聚焦的 Criterion 與 iai 指令、效能剖析（profiling）與量測政策，見[效能基準指南](../../../docs/developer_guide/benchmarking.md)。效能基準要與單元測試分開執行，以避免干擾。

### Rust 測試

執行完整套件前，先[準備大型測試夾具（fixture）](../../../docs/developer_guide/test_datasets.md#dataset-categories)。

```bash
make cargo-test
# or
cargo nextest run --workspace --features "$(bash scripts/cargo-features.bash)" --cargo-profile nextest --lib --tests
```

:::info
`cargo nextest` 是完整 Rust 單元與整合套件受支援的執行器。套件依賴每測試行程隔離，來處理行程全域與執行緒區域（thread-local）狀態，包括日誌、訊息匯流排（message bus）與確定性測試狀態。

純 `cargo test --workspace` 會在共享行程中執行一個測試 binary 的各案例，因此不是受支援的全套件閘門（gate），也不保證通過。純 `cargo test` 對 doctest 與已知能與 libtest 執行器搭配的聚焦測試仍然合適。
:::

#### Rust doctests

`cargo nextest` 無法執行 doctest，因此 doctest 走另一個 target：

```bash
make cargo-test-doc
# or
cargo test --doc --workspace --features "$(bash scripts/cargo-features.bash)" --profile nextest
```

文件範例是受維護的測試面。排程的 `nightly-tests` workflow 會以 Python 3.13 與 3.14 執行該 target。如何為 fence 加註讓它編譯，見 [Rust 指南](../../../docs/developer_guide/rust.md#doc-examples)。

#### 以可選 feature 測試

用 `EXTRA_FEATURES` 納入 `capnp` 或 `hypersync` 等可選 feature：

```bash
# Test with capnp feature
make cargo-test EXTRA_FEATURES="capnp"

# Test with multiple features
make cargo-test EXTRA_FEATURES="capnp hypersync"

# Legacy shorthand for hypersync
make cargo-test HYPERSYNC=true

# Test specific crate with features
make cargo-test-crate-nautilus-serialization FEATURES="capnp"
```

### IDE 整合

- **PyCharm**：對測試資料夾或檔案按右鍵 → 「Run pytest」。
- **VS Code**：使用 Python Test Explorer 擴充套件。

## 測試風格（Test style）

### 一般

- 依測試所鍛鍊的行為為測試函式命名；不需要把預期斷言編碼進名稱裡。
- 當 docstring 能釐清 setup、情境或預期時才加上。
- 儘可能**群組斷言**：先完成所有 setup／act 步驟，再一起斷言，避免 act-assert-act 壞味道。
- 測試內使用 `unwrap`、`expect` 或直接的 `panic!`／`assert` 呼叫；此處清晰與簡潔比防禦性錯誤處理更重要。
- 行為測試請對回傳值、狀態變化或副作用做斷言，而不是日誌訊息。擷取日誌涉及全域狀態、依賴測試執行順序，且會在措辭變動時失效。
- 只有當日誌本身是合約時才擷取日誌，例如排除機密與保留公開的診斷脈絡。釋放擷取前，先將存取序列化並 join 所有發射 task。對相關記錄與「機密不存在」做斷言；避免對整份 transcript 的斷言。

### Python 測試（`python/tests/`）

使用 **pytest 風格的自由函式（free function）與夾具（fixture）**。不要使用測試類別。

- 每個測試寫成獨立的 `def test_*()` 函式。
- 共享 setup（金融商品（instrument）、引擎實例、資料）用 `@pytest.fixture`。需要清理（teardown）時優先 `yield` 夾具（fixture）（如 `engine.dispose()`）。
- 用 `@pytest.mark.parametrize` 涵蓋多個輸入而不重複測試主體。
- 從 `nautilus_trader.model` import 型別，不要從 `nautilus_trader._libnautilus` import。
- 測試供應器位於 `python/tests/providers.py`。常見的金融商品（instrument）與資料使用 `TestInstrumentProvider` 與 `TestDataProvider`。
- 依賴未完成功能的測試標記 `@pytest.mark.skip(reason="WIP: <description>")`，而不要刪除。

### Rust

Rust 專屬的測試慣例（模組結構、`#[rstest]`、參數化）見 [Rust 指南](../../../docs/developer_guide/rust.md#testing-conventions)。

## 等待非同步效果

Rust 測試中，優先使用通知 channel 或其他由測試擁有的事件，而非反覆求值條件：

1. 先訂閱，再讀取權威狀態。
1. 每次收到通知後重新檢查，才不會錯過讀取與等待之間發生的轉移。

沒有合適訊號時，改用 `nautilus_common::testing` 的 `wait_until_async(...)`。它會在條件成立時立即停止，並套用有界逾時。只有當時間窗口本身是被測對象時，才使用固定 sleep。

## mock

優先使用回傳固定值的手寫 stub，而非模擬（mock）框架。只有需要斷言呼叫次數／參數、或重現複雜狀態變化時才使用 `MagicMock`。避免去模擬（mock）你實際在測試的物件。

## 程式碼覆蓋率（Code coverage）

追求高覆蓋率，但不要犧牲錯誤處理，也不要只為了測試而改變架構。有些分支在不修改 production 行為的前提下無法測試。例如防禦性 if-else 區塊的最後條件可能只在非預期值出現時觸發；保留這些檢查，讓未來的變更需要時能執行到它們。

設計期的例外同樣可能難以測試，因此 100% 覆蓋率不是目標。

## 排除於覆蓋率之外（Excluded code coverage）

當測試會顯得冗餘時，我們用 `pragma: no cover` 註解[將程式碼排除於覆蓋率之外](https://coverage.readthedocs.io/en/coverage-4.3.3/excluding.html)。典型例子包括：

- 斷言抽象方法被呼叫時拋出 `NotImplementedError`。
- 斷言 if-else 區塊無法測試的最後條件檢查（如上）。

這類測試維護成本高——必須跟著重構走卻提供很少價值。抽象方法的具體實作保持完全覆蓋。`pragma: no cover` 不再適用時就移除，且其使用限於上述情況。

## 對 Rust 測試除錯（Debugging Rust tests）

使用預設測試配置對 Rust 測試除錯。

要帶著除錯符號跑完整套件供日後使用時，改跑 `make cargo-test-debug` 而非 `make cargo-test`。

在 IntelliJ IDEA 中，調整參數化 `#[rstest]` 案例的執行配置，使其讀作 `test --package nautilus-model --lib data::bar::tests::test_get_time_bar_start::case_1`（移除 `-- --exact` 並附加上 `::case_n`，`n` 從 1 開始）。此 workaround 對應 [rust-analyzer issue 8964](https://github.com/rust-lang/rust-analyzer/issues/8964#issuecomment-871592851) 所說明的行為。

在 VS Code 中可以直接挑選特定測試案例來除錯。

## 對 Python 與 Rust 除錯（Debugging Python and Rust）

當原生除錯器需要 Rust 符號時，以 workspace 的 `debug-pyo3` Cargo profile 建置 PyO3 extension：

```bash
make sync
(
  cd python
  CARGO_TARGET_DIR=../target \
    uv run --no-sync maturin develop --profile debug-pyo3
)
```

1. 以 Python 除錯器啟動 Python 程式或 notebook。
1. 將 LLDB 或 GDB 附接到該 Python 行程以設定 Rust 中斷點。

本 repo 不產生編輯器啟動配置，請在你使用的編輯器中配置兩個除錯 session。

## 資料型別測試（Data type testing）

每個資料型別流經平台的多個層。下表顯示既有型別在哪裡被測試，讓新型別可以依循相同模式。

### 測試層矩陣（Test layer matrix）

| 層                    | 位置                                        | 涵蓋內容                                       |
| --------------------- | ------------------------------------------- | ---------------------------------------------- |
| DataEngine 訂閱       | `crates/data/tests/integration/engine/`     | 引擎正確處理訂閱／退訂指令。                   |
| DataEngine 發布       | `crates/data/tests/integration/engine/`     | 引擎將發布的資料路由到訊息匯流排（message bus）。|
| DataActor 訂閱        | `crates/common/src/actor/tests.rs`          | actor 訂閱並透過型別化發布（typed publish）接收資料。 |
| DataActor 退訂        | `crates/common/src/actor/tests.rs`          | actor 退訂後不再收到資料。                     |
| PyO3 actor 派發       | `crates/common/src/python/actor.rs`         | Rust 處理器（handler）派發到 Python `on_*` 方法。 |
| Python Actor 訂閱     | `python/tests/unit/common/test_actor.py`    | Python actor 訂閱；指令計數遞增。              |
| Python Actor 退訂     | `python/tests/unit/common/test_actor.py`    | Python actor 退訂；訂閱清單清空。              |
| Adapter live 測試     | `docs/developer_guide/spec_data_testing.md` | live 資料驗收測試（DataTester）。              |

### 每個資料型別的覆蓋（Coverage per data type）

下表顯示每個資料型別在哪些層有測試覆蓋。新增型別時以此作為檢查清單。

| 資料型別            | 引擎 | Actor（Rust） | PyO3 派發 | Actor（Python） | Adapter spec |
| ------------------- | ---- | ------------- | --------- | --------------- | ------------ |
| `InstrumentAny`     | ✓    | ✓             | ✓         | ✓               | ✓            |
| `OrderBookDeltas`   | ✓    | ✓             | ✓         | ✓               | ✓            |
| `OrderBook`         | ✓    | ✓             | ✓         | ✓               | ✓            |
| `QuoteTick`         | ✓    | ✓             | ✓         | ✓               | ✓            |
| `TradeTick`         | ✓    | ✓             | ✓         | ✓               | ✓            |
| `Bar`               | ✓    | ✓             | ✓         | ✓               | ✓            |
| `MarkPriceUpdate`   | ✓    | ✓             | ✓         | ✓               | ✓            |
| `IndexPriceUpdate`  | ✓    | ✓             | ✓         | ✓               | ✓            |
| `FundingRateUpdate` | ✓    | ✓             | ✓         | ✓               | ✓            |
| `InstrumentStatus`  | ✓    | ✓             | ✓         | ✓               | ✓            |
| `InstrumentClose`   | ✓    | ✓             | ✓         | ✓               | ✓            |
| `OptionGreeks`      | ✓    | ✓             | ✓         | ✓               | ✓            |
| `OptionChainSlice`  | -    | ✓             | ✓         | ✓               | ✓            |
| `CustomData`        | ✓    | ✓             | ✓         | ✓               | -            |

`OptionChainSlice` 由 DataEngine 的 `OptionChainManager` 從每個金融商品（instrument）的 greeks 與 quote 訂閱組裝而成。它沒有自己的引擎訂閱指令。

### 新增資料型別（Adding a new data type）

引入新資料型別時，在每一層加上測試：

1. **DataEngine**（`crates/data/tests/integration/engine/`）：加上 `test_execute_subscribe_<type>` 與 `test_execute_unsubscribe_<type>` 測試。依既有訂閱測試的模式：註冊 client、建構指令、呼叫 `engine.execute`、斷言訂閱清單。

1. **DataActor Rust**（`crates/common/src/actor/tests.rs`）：
   - 在 `TestDataActor` 加上 `received_<type>: Vec<Type>` 欄位。
   - 在 `DataActor` trait 實作中實作 `on_<type>` 處理器（handler）。
   - 加上 `test_subscribe_and_receive_<type>` 與 `test_unsubscribe_<type>` 測試。
   - 對使用 `TypedHandler` 路由的型別，使用型別化發布（typed publish）函式（`msgbus::publish_<type>`），而不是 `publish_any`。

1. **PyO3 actor 派發**（`crates/common/src/python/actor.rs`）：
   - 加上呼叫 `py_self.call_method1("on_<type>", ...)` 的 `dispatch_on_<type>` 方法。
   - 在 `DataActor` trait 實作中加上呼叫派發方法的 `on_<type>`。
   - 在 `#[pymethods]` 區塊加上 `#[pyo3(name = "on_<type>")]` 方法。
   - 把 `on_<type>` 加進 `RustTestDataActor` 包裝器（wrapper）與內嵌 Python 測試類別。
   - 加上處理器（handler）測試與派發測試。

1. **Python Actor**（`python/tests/unit/common/test_actor.py`）：
   - 加上 `test_subscribe_<type>` 與 `test_unsubscribe_<type>` 測試。
   - 斷言訂閱後 `actor.subscribed_<type>()` 回傳預期項目、退訂後為空。

1. **文件**：在 `actors.md` 回呼（callback）表、`strategies.md` 處理器（handler）簽名、`adapters.md` 訂閱方法 stub、以及 `spec_data_testing.md` 測試卡加入條目。

:::tip
跨這五層搜尋既有的型別（如 `instrument_close` 或 `funding_rate`），可以找到上述器具體範例。
:::

## 譯註

1. 原文「Adding a new data type」清單五個項目、「Mechanism ladder」偏好順序、「Waiting for asynchronous effects」兩步驟與「Debugging Python and Rust」兩步驟皆以 `1.` 起頭（靠 markdown 渲染自動編號），譯文照原文保留 `1.` 標記。
2. 本頁為 v2 原生頁面，無 v1 殘留（rg `nautilus_trader\.(model|common)\.` 深 import：文中的 `nautilus_trader.model`／`nautilus_trader._libnautilus` 為正確的頂層 import 指引，非深 import）。
3. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：harness、fuzz target、fence、codec、feed、oracle、doctest、bench／profile（Cargo profile 語境）、worker／pytest-xdist、channel（通知 channel 語境）、transcript（日誌逐字記錄語境）等保留英文，理由是與 Cargo／Rust／pytest 生態詞或指令直接綁定；fuzzing（模糊測試（fuzzing / differential fuzzing））、memory leak（記憶體洩漏（memory leak））、mock（模擬）、wall-clock（掛鐘（wall-clock））、typed publish（型別化發布（typed publish））、teardown（清理）、gate（閘門（gate））、ambient non-determinism（環境性非確定性（ambient non-determinism））採中譯加括注（每次）；regression（回歸）、benchmark（效能基準）採自然化中譯不括注。
