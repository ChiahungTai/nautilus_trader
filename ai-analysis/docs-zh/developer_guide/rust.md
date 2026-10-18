# Rust 開發慣例（Rust）

> 原文：[docs/developer_guide/rust.md](../../../docs/developer_guide/rust.md) · 最後對齊 `55c0e82053`
> EN blob: `7524c831dcd01d434861fe4568a393575c84146a`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader repository 的 Rust 開發慣例——修改手寫 Rust 原始碼、Cargo manifest、PyO3 繫結（binding）與 Rust 測試時的權威參考，涵蓋 Cargo manifest、模組佈局、格式化與屬性、型別限定、錯誤處理與合約（含 panic 政策）、日誌、async 邊界、runtime 所有權（ownership）與存取、建構與轉換模式、識別碼儲存、集合選型、Rustdoc 文件、PyO3 與型別 stub、測試慣例、unsafe Rust，以及 FFI 與 Cap'n Proto 等產生產物。頁中多數慣例由 `.pre-commit-hooks/` 下的檢查腳本機械強制（見「權威依據」表），本頁補充的是審查時容易漏看的 NautilusTrader 特有選擇。與 [concepts/rust.md](../../../docs/concepts/rust.md)（使用者視角的 Rust 支援概觀）及 how_to 系列（Rust 回測／live 交易、actor／strategy 撰寫教學）分工：本頁面對的是「改動 repo 內 Rust 程式碼」的貢獻者。對 rust-study 學習軌而言，這頁是從練習場走向貢獻核心 crate 或 adapter 前的慣例基準線，也是 pre-commit 檢查失敗時的排查手冊。

## 正文

本頁定義 NautilusTrader 對 Rust 原始碼、Cargo manifest、PyO3 繫結（binding）與測試的開發慣例。

NautilusTrader 以 Rust 承擔關鍵任務核心，因為這門語言兼具強型別系統、所有權（ownership）模型與可預測的效能。Safe Rust 在編譯期就能防止資料競爭與多種記憶體錯誤；`unsafe` 程式碼則必須把編譯器無法檢查的不變量（invariant）明確寫出來。

> Safe Rust prevents data races and many memory errors at compile time. `unsafe` code must make explicit the invariants that the compiler cannot check.

一般 Rust 風格的權威是 `rustfmt` 與 workspace lint；以下規則是對它們的補充。

## 權威依據

| 關注事項                 | 權威來源                                          |
| ------------------------ | ------------------------------------------------- |
| 格式化與 import。        | `rustfmt.toml`。                                  |
| Workspace lint。         | `Cargo.toml` 與 `clippy.toml`。                   |
| Cargo 佈局。             | `.pre-commit-hooks/check_cargo_conventions.sh`。  |
| Rust 佈局。              | `.pre-commit-hooks/check_formatting_rs.sh`。      |
| Nautilus 型別慣例。      | `.pre-commit-hooks/check_nautilus_conventions.sh`。|
| Async 邊界。             | `.pre-commit-hooks/check_tokio_usage.sh`。        |
| DST 邊界。               | `.pre-commit-hooks/check_dst_conventions.sh`。    |
| PyO3 繫結（binding）。   | `.pre-commit-hooks/check_pyo3_conventions.sh`。   |
| Anyhow。                 | `.pre-commit-hooks/check_anyhow_usage.sh`。       |
| 錯誤命名。               | `.pre-commit-hooks/check_error_conventions.sh`。  |
| 日誌。                   | `.pre-commit-hooks/check_logging_conventions.sh`。|
| Rustdoc 合約。           | `.pre-commit-hooks/check_docs_conventions.sh`。   |
| 測試風格。               | `.pre-commit-hooks/check_testing_conventions.sh`。|
| Workspace 測試選取。     | `scripts/ci/check-workspace-test-coverage.sh`。   |

當工具無法裁定某個選擇時，比照鄰近程式碼。修改產生器的輸入並重新產生輸出，而不是直接編輯產生的檔案。

> Match nearby code when the tools do not settle a choice. Change generator inputs and regenerate outputs instead of editing generated files directly.

## 模組佈局

安排每個手寫模組時，讓主要行為出現在支援性的實作細節之前。

### 模組根與宣告

新增子模組時，保持周圍的模組根（module root）樣式。在 `mod.rs` 檔案的每個連續宣告區塊中，依以下區段排序行外（out-of-line）模組宣告：

1. `#[macro_use]` 模組。
1. 公開模組。
1. 受限模組，如 `pub(crate)`。
1. 非測試的 `#[cfg(...)]` 閘控模組。
1. 私有模組。
1. 僅測試用模組。

各區段內的宣告按字母排序，區段之間保留一個空行。格式化 hook 會在 `mod.rs` 檔案中強制此順序。

使用能滿足呼叫端的最窄可見性。workspace 對無法觸及的 `pub` 項目設 deny。

### Import

import 放在檔案或模組頂部。只有當局部 import 的窄範圍能實質增進清晰度時才使用。

### 常數與全域狀態

模組層級的常數與全域狀態群組在模組頂部附近。`const` 項目放在 `static` 與 `thread_local!` 宣告之前。用途侷限的常數或 static 則放在其消費者旁。

### 主要型別與實作

主要型別與其 inherent 實作保持在模組頂部附近。

### 列舉

依角色擺放列舉，而不是全部集中到單一模組層級的區塊：

- 主要或公開的列舉與模組的主要型別放在一起。
- 小型的狀態列舉放在它所代表狀態的那個 global 旁。
- 私有的輔助列舉放在其第一個呼叫端之下。

### 支撐定義

私有函式與型別放在其呼叫端之下。在 adapter 中，私有的路由型別、決策列舉與解析函式放在主要 client 實作之下。

### 箱型橫幅註解

不要用箱型橫幅或分隔線註解切分模組內容。用模組與實作區塊來表達結構。標準的版權與授權標頭是唯一例外。

## Cargo manifest

### 依賴與區段

- 共享依賴使用 workspace 繼承，例如 `serde = { workspace = true }`。只有當依賴不由 workspace 管理時，才在單一 crate 內釘住版本。
- 以空行分隔各依賴群組，每個群組內按字母排序。manifest 通常會分組為內部 `nautilus-*` crate、必要的外部 crate 與可選的外部 crate，但請保留 manifest 原本有意義的在地群組。
- 可選的 crate 保持在自成的空行群組中，除非該群組內每個 crate 都是 `nautilus-*` crate。
- 維持標準區段順序：

  1. Package。
  1. Lints。
  1. Library。
  1. Features。
  1. `cargo-machete` metadata。
  1. docs.rs metadata。
  1. Dependencies。
  1. Development dependencies。
  1. Build dependencies。
  1. Benches。
  1. Binaries。
  1. Examples。
  1. Tests。

- 為每個具有 library 或 binary target 的 workspace crate 加上 `[lints] workspace = true`。
- adapter 依賴放在 workspace `Cargo.toml` 的 `# Adapter dependencies` 區段。核心 crate 不得依賴該區段中的條目。
- 保持相關依賴家族彼此相容。Cargo 慣例 hook 會檢查已知約束，包括 `capnp` 與 `capnpc`、`arrow` 與 `parquet`、`dydx-proto` 與 `prost` 及 `tonic`。
- `[package.metadata.cargo-machete] ignored` 之下只列出已宣告的依賴。
- 當沒有任何 crate 使用某個根 `[workspace.dependencies]` 條目時，將其移除。僅為 CI 保留的 Cargo 工具不受此檢查約束。
- 當沒有任何 crate 繼承某個根 `[workspace.package]` 欄位時，將其移除。
- `[workspace] members` 的每個條目都以字面路徑列出。慣例 hook 直接解析各 member 的 manifest，不展開 Cargo 的 glob members。
- adapter crate 透過 `nautilus-live` 取得 `libfuzzer-sys`。不要直接把它加進 adapter manifest。

當 `crates/pyo3/Cargo.toml` 另外分組 adapter 時，讓其 `# Adapters` 區塊維持在核心內部 crate 之下。

### Package 欄位

Crate 的 `[package]` 區段使用以下標準前綴。Cargo 會自動推斷 manifest 旁的 `README.md`，因此省略 `readme`。其餘顯示的欄位皆為必要。

```toml
[package]
name = "nautilus-example"
version.workspace = true
edition.workspace = true
rust-version.workspace = true
authors.workspace = true
license.workspace = true
description = "Example crate for NautilusTrader"
categories.workspace = true
keywords.workspace = true
documentation.workspace = true
repository.workspace = true
homepage.workspace = true
```

將可選的 `publish`、`build` 與 `include` 欄位放在 `homepage.workspace` 之後。

### Feature

- 保留 crate 既有的預設 feature 合約。多數核心 crate 的預設值為空，而許多 adapter crate 預設啟用 `high-precision`。
- 每個會建置 Python 產物的 `extension-module` feature 都要包含 `"python"`，並讓它緊鄰 `"pyo3/extension-module"`。
- 將 `high-precision` 傳播到會儲存或建構定點領域值的相依 Nautilus crate。
- 每個公開的非預設 feature 只記錄一次，按字母排序，同時記在 crate README 的 `## Feature flags` 與 crate 層級 library 文件的 `# Feature Flags` 之下。

### Target

- `bin/` 原始碼使用 snake_case 檔名，可執行檔名稱使用 kebab-case，例如 `path = "bin/ws_data.rs"` 與 `name = "hyperliquid-ws-data"`。
- binary 與 example target 設 `doc = false`；binary target 另外設 `test = false`。
- 當一個 crate 產生多種 crate type 時，library 的 crate type 順序為 `rlib`、`staticlib`、再 `cdylib`。

## 檔案標頭要求

從鄰近的手寫 Rust 檔案複製標準版權與授權標頭。產生的檔案則保留其產生器標頭。版權 hook 會檢查年份。

修改產生器的輸入並重新執行產生器，而不是直接編輯產生的 Rust、C 標頭、Python stub 或包裝器（wrapper）文件註解。

## 格式化與屬性

`rustfmt` 會將標準庫、外部 crate 與本地 import 分組，再對各組按字母排序。執行格式化工具，而不要手工排序 import。

以下情況留一個空行：

- 函式之間，包括測試。
- 每個 `///` 或 `//!` 文件註解之上。
- 獨立的 `if`、`match`、`for`、`while` 與 `loop` 運算式之上。
- task spawn 呼叫之上，包括 `spawn_local` 與 `spawn_blocking`。
- 內含多行大括號運算式的 `let` 之前，除非該運算式開啟一個區塊。
- 多行 struct literal 或直接的限定 `Type::new(...)` 呼叫之前，除非它開啟一個區塊。
- 內含多行大括號運算式的敘述之後、同一區塊中下一個敘述之前。

當該運算式開啟一個區塊、延續前一個操作、或帶有註解或屬性時，控制流程與 spawn 規則不適用。僅是換行的呼叫或方法鏈本身不需要分隔。

建構間距（construction spacing）也適用於指定、明確的 return，以及後接 `?` 或 `.await` 的呼叫。經 `rustfmt` 排版後，建構必須跨多行；單行初始設定保持在一起。

插入分隔時，讓註解與屬性跟著其所屬的敘述。跳過巨集（macro）主體與 `rustfmt::skip` 區域。在變更程式碼的周邊套用多行敘述規則；無關的程式碼保持不動。只加入 `rustfmt` 會保留的空行。

格式化 hook 會：

- 在變更邊界檢查既有的控制流程、spawn 與模組排序規則。
- 將 staged 與 unstaged 的變更對 `HEAD` 比較；設有 `CHANGED_BASE_SHA` 時，改對該 merge base 比較。
- 當 CI base 不可用時，退回檢查所有受追蹤的 Rust 檔案。
- 讀取完整的變更檔案以取得上下文，並在選取診斷時納入豁免檢查所用到的行。
- 不修改檔案。

以下仍屬審查慣例：

- 多行敘述間距。
- 建構間距。
- `spawn_local` 與 `spawn_blocking` 間距。

讓變更後的程式碼對人類讀者保持可讀。若上述分隔之後仍有密集區塊難以閱讀，再加入更多空行。

對既有變數使用行內格式化參數：

```rust
anyhow::bail!("Failed to subtract {n} months from {datetime}");
```

當丟棄回傳值幾乎必然是錯誤時，為以下函式加上 `#[must_use]`：

- 建構子。
- 存取器。
- 純轉換。
- 消耗型的 `with_*` 方法。

`Result` 這類回傳型別本身已自帶 `must_use` 標註。

抑制 `missing_panics_doc` 或 `missing_errors_doc` 時，附上說明該 lint 為何不適用的理由：

```rust
#[allow(
    clippy::missing_errors_doc,
    reason = "result type is retained for API compatibility but no error is returned",
)]
```

標準原子型別使用 `try_update`，不要使用已棄用的 `fetch_update`。pre-commit hook 會拒絕 `fetch_update`。

## 型別限定

| 項目                            | 慣例                                                      |
| ------------------------------- | --------------------------------------------------------- |
| `anyhow`。                      | 只 import `anyhow::Context`。macro 與 `Result` 完整限定。 |
| Nautilus 領域型別。             | import 該型別，之後使用其短名。                           |
| Tokio 的 time、sync 與 task。   | 完整限定路徑。使用 `std::time::Duration`。                |
| `Debug` 與 `Display`。          | import 該 trait。                                         |
| `Formatter` 與 `fmt::Result`。  | 實作處使用 `std::fmt::Formatter` 與 `std::fmt::Result`。  |
| Nautilus macro。                | import `nautilus_actor!` 或 `nautilus_strategy!`，之後不限定地呼叫。 |

手寫 `Debug` 實作中使用 `debug_struct(stringify!(TypeName))`。

`// nautilus-import-ok` 只用於 macro、產生的路徑或條件 import 確實需要完整限定 Nautilus 型別之處。把標記放在受影響的行上，或緊貼窄區塊的正上方。

## 錯誤處理與合約

### 合約式設計（design by contract）

使用能表達該合約的最窄機制：

| 情境                                   | 機制                                          |
| -------------------------------------- | --------------------------------------------- |
| 編譯期狀態或所有權（ownership）規則。  | 型別、生命週期、newtype 與可見性。            |
| 公開輸入前置條件。                     | 來自 `nautilus_core::correctness` 的 `check_*`。|
| 已驗證的值建構。                       | `new_checked()` 搭配 `new()` 包裝。          |
| 可恢復的解析、I/O 或網路失敗。         | `Result<T, E>`。                              |
| 在 release build 中可安全省略的內部不變量（invariant）。 | `debug_assert!`，並由針對性測試覆蓋。 |
| 健全性（soundness）或常開的不變量（invariant）。 | `assert!` 或檢查式錯誤路徑。        |

把斷言放在程式碼首次依賴該不變量（invariant）之處。絕不要用 `debug_assert!` 做公開輸入驗證或健全性（soundness）條件，因為 release build 會將它移除。

> Never use `debug_assert!` for public input validation or a soundness condition because release builds remove it.

除錯斷言訊息以 `Invariant:` 前綴，並以肯定句陳述規則。共享的 `Condition failed: ...` 前綴標記呼叫端的輸入違規；`Invariant: ...` 標記內部合約的 bug。

### 錯誤邊界

在 API 邊界選擇錯誤型別：

| 邊界                            | 回傳型別                          |
| ------------------------------- | --------------------------------- |
| 可重用的 library 或領域 API。   | 型別化的 `Result<T, E>`。         |
| 應用程式或 adapter 編排。       | `anyhow::Result<T>`。             |
| 公開輸入驗證。                  | 適用時使用 `CorrectnessResult<T>`。|

- 當呼叫端會檢查失敗或從中恢復時，用 `thiserror` 定義型別化錯誤。
- 錯誤的 pattern 綁定與閉包命名為 `e`，而不是 `err` 或 `error`。
- 從回傳 `anyhow::Result` 的函式提早返回時使用 `anyhow::bail!`。需要錯誤值時（如 `ok_or_else` 內部）使用 `anyhow::anyhow!`。
- `.context()` 訊息以小寫文字開頭，讓鏈式錯誤讀起來自然。開頭的專有名詞或縮寫則保留其大小寫。
- 錯誤或斷言中不要使用 `", got"`。依語境改用 `", was"`、`", received"` 或 `", found"`。

```rust
parse_timestamp(value).context("failed to parse timestamp")?;
connect().context("Bybit websocket did not become active")?;
```

### Panic 政策

對呼叫端無法合理恢復的內部不變量（invariant）違規，panic 是正當手段。當回傳 `Result` 只是要求呼叫端處理一個程式缺陷時，讓 API 保持不會失敗。對保護健全性（soundness）、或防止 unsafe 程式碼帶著無效狀態繼續執行的不變量（invariant），使用常開斷言。

在接受不可信輸入的邊界回傳 `Result`。在會出現配置、I/O、外部資料、task 取消或資源生命週期失敗的邊界，同樣回傳 `Result`。即使某個特定呼叫點預期這些失敗永遠不會發生，它們仍是營運性失敗。

已驗證的值型別（value type）遵循下方「建構子模式」的 `new()` 與 `new_checked()` 模式。為不可信的值提供可失敗的路徑；便利包裝只在其呼叫端合約允許 panic 之處使用。在公開 Rust API 中記錄可觸發的 panic，並讓每個 panic 訊息指名被違反的不變量（invariant）。

把 `make clippy-strict-audit` 對以下 lint 的發現視為審查提示：

- `clippy::panic`
- `clippy::unwrap_used`
- `clippy::expect_used`

該稽核也會回報 `clippy::panic_in_result_fn`，它已由必要的 workspace Clippy 閘門（gate）強制。失敗可恢復時移除 panic；保留有正當理由的不變量（invariant） panic，必要時附上限定範圍的 lint reason。稽核使用強制警告，因此其總數包含刻意保留、帶局部 lint 豁免的位置，以及來自巨集（macro）展開的診斷。

### 失敗合約示例

帶有書面 panic 合約的 API 在以下情況使用 panic：

- 程式設計師錯誤（logic bug、不正確的 API 用法）。
- 違反基本不變量（invariant）的資料（負時間戳、NaN 價格）。
- 會默默算出錯誤結果的算術。

當呼叫端（包括下游 crate）能處理失敗或缺值時，API 回傳 `Result` 或 `Option`，包括：

- 預期的 runtime 失敗（網路錯誤、檔案 I/O）。
- 業務邏輯驗證（委託（order）約束、風控限額）。
- 使用者輸入驗證。

無效操作如何失敗由 API 決定：

```rust
let later = timestamp + duration_ns; // Panics on overflow.

let price = Price::new_checked(f64::NAN, precision); // Returns Err.

let later = timestamp.checked_add(duration_ns); // Returns None on overflow.
```

此政策貫徹於核心型別（`UnixNanos`、`Price`、`Quantity` 等），協助 NautilusTrader 在生產交易中維持強固的資料正確性。

本 repository 的 release profile 設定 `panic = "abort"`，因此 panic 會終止行程，交由監督器（supervisor）或編排系統處理。下游的 Rust binary 自行控制其 release profile。

## 日誌

- log macro 使用完整限定，例如 `log::debug!` 與 `log::info!`。
- 訊息以大寫單字開頭，結尾不加句號。
- 結尾句號可以是被記錄值的一部分，而非句子標點；此情況在該呼叫上或其上方三行內使用 `// log-period-ok`。
- 連線與 client 生命週期、重連、對帳（reconciliation）與大量狀態（mass status / mass cancel）摘要維持在 `INFO`。
- 訂閱細節、逐筆委託（order）確認、金融商品（instrument）數量、認證與 WebSocket 內部細節維持在 `DEBUG`。
- 當意料之外、使用者可採取行動、或會遺失資料的狀況被就地處理時，記錄 warning 或 error。不要對會繼續透過 `?` 或 `anyhow::bail!` 傳播的錯誤記錄 error。
- log 呼叫的上方留一個空行，除非它是函式的第一行。
- 不要在 production 的 library 程式碼中寫入 stdout 或 stderr，或終止行程。Binaries、examples、benches、tests、adapters、CLI 與 testkit 在控制行程屬於其職責時，可以控制自己的行程。

> Do not write to stdout or stderr or terminate the process from production library code.

## Async 程式碼

同步的核心 crate 不把 Tokio 當作一般依賴。`common` crate 保持 Tokio 為可選。確切的 crate 清單由 Tokio 慣例 hook 擁有。

adapter 的 production 程式碼使用共享 runtime，因為呼叫可能來自不具執行緒區域（thread-local）Tokio context 的 Python 執行緒：

```rust
use nautilus_common::live::get_runtime;

get_runtime().spawn(async move {
    run_client().await;
});
```

- `get_runtime` 透過 `nautilus_common::live` import，而不是 `live::runtime`。
- 當同步的 adapter 程式碼必須呼叫 async 函式時，使用 `get_runtime().block_on()`。
- 測試中使用 `#[tokio::test]` 提供的 runtime。該處 `tokio::spawn()` 是合法的。
- 只有在完整限定形式或共享 runtime 無法滿足該位置時，才在 import 或 spawn 行上放 `// tokio-import-ok`。
- 在 `LiveNode::build()` 或任何 adapter 使用之前安裝自訂 runtime。建置多執行緒 runtime 並啟用所有 driver。
- `set_runtime()` 會繞過預設初始化器，包括 Python 初始化。啟用 `python` feature 時，先初始化 Python 再安裝自訂 runtime，或保留預設 runtime。

確定性模擬路徑上的程式碼遵循 [DST 確定性合約](../../../docs/concepts/dst.md#determinism-contract)。時鐘、隨機值、task spawn 與網路存取都要經由專案的接縫（seam）路由。在該路徑上的 `tokio::select!` 區塊中使用 `biased;`。

## Runtime 所有權與存取

### Cache 委託（order）存取

`Cache` 將其 `SharedCell` 委託（order）儲存藏在生命週期限定的存取器之後。使用這些生命週期限定的存取器：

- **作用域讀取**：`order_ref()` 或 `try_order_ref()`。
- **獨佔寫入借用**：`order_mut()`。
- **跨邊界快照**：`order_owned()` 或 `try_order_owned()`。

委託（order）不存在時，`try_*` 形式回傳 `OrderLookupError`。

`order_mut()` 需要 `&mut Cache`，因此面向 adapter 的 `CacheView` 程式碼無法變動委託（order）。在派發事件或取得可能重入同一筆委託（order）的借用之前，先 drop 掉 `OrderRef` 或 `OrderRefMut`，之後再重新查找該委託（order）以取得事件後狀態。

### Runtime 不變量（invariant）

actor 登錄表（registry）、component 登錄表（registry）與訊息匯流排（message bus）使用 `thread_local!` 儲存。在一個執行緒上註冊的物件，從另一個執行緒看不到。`LiveNodeHandle` 是預期的跨執行緒控制介面（cross-thread control surface）。

`ActorRef` 保持在單一同步範圍內。不要把它存進 struct、跨越 `.await` 持有，或送到另一個執行緒。在長生命週期的回呼（callback）中擷取 actor ID，並在回呼（callback）每次執行時重新查找該 actor。

component 登錄表（registry）以作用域借用防護拒絕別名化的可變存取。不要讓 component 的生命週期操作可重入。

## 建構與轉換

### 建構子模式

已驗證的值型別（value type）將可失敗的 `new_checked()` 與便利的 `new()` 配成一對：

```rust
pub fn new_checked<T: AsRef<str>>(value: T) -> CorrectnessResult<Self> {
    let value = value.as_ref();
    check_valid_string_ascii(value, stringify!(value))?;
    Ok(Self(Ustr::from(value)))
}

pub fn new<T: AsRef<str>>(value: T) -> Self {
    Self::new_checked(value).expect_display(FAILED)
}
```

`CorrectnessResultExt::expect_display` 搭配共享的 `FAILED` 常數，讓 panic 訊息使用標準的 `Condition failed: ...` 前綴。在 `new_checked()` 上記錄錯誤、在 `new()` 上記錄 panic。

如果一個長建構子的欄位大多為可選，使用 `bon` builder。這類型別不要公開位置式的 `new()` 與 `new_checked()` 方法。將 `#[bon::bon]` 放在 inherent 實作上，並讓 builder 的 finish 方法委派給私有的驗證函式，或直接執行驗證。維持單一的驗證與預設路徑。

```rust
#[builder(start_fn = builder, finish_fn = build)]
pub fn build_checked(/* same inputs as new_checked */) -> CorrectnessResult<Self> {
    Self::new_checked(/* forward inputs */)
}
```

必要欄位在 `bon` typestate 中維持必要。可選欄位維持可省略，且 `build()` 回傳與內部驗證路徑相同的 `CorrectnessResult`。

### 轉換模式

- 只有不可失敗的完整轉換才實作 `From`。
- 當來源可能含無效或無法表示的值時，實作 `TryFrom`。
- 字串解析實作 `FromStr`。
- 將會 panic 的泛型 `From<T: AsRef<str>>` 實作視為相容性介面。不要把該 pattern 複製進新 API。
- 讓 venue 的 wire 列舉與 Nautilus 領域列舉保持分離。使用慣用的 Rust 變體名稱，以 `serde` 或 `strum` 屬性表達 wire 拼法，並在邊界明確轉換。
- 先將 adapter 的 payload 反序列化為 wire 模型，再建構領域物件。把解析與驗證放在轉換函式中，而不要把 venue 的 wire 細節嵌入領域型別。

### 領域數值型別（value type）

離散的金融數值從擷取起就以十進位保存：

| 數值                         | 型別與建構方式                                         |
| ---------------------------- | ------------------------------------------------------ |
| 價格或數量。                 | `Price::from_decimal_dp` 或 `Quantity::from_decimal_dp`。|
| 金額、手續費、保證金或餘額。 | `Decimal`，然後 `Money::from_decimal` 或 `Money::zero`。|
| 連續訊號比率或時序曲線。     | 十進位精度沒有領域意義時使用 `f64`。                   |

不要讓 wire 值經過 `f64` 建構子。測試中以 `.as_decimal()` 與 `dec!(value)` 比較。

## 識別碼儲存

### 字串駐留的原理

字串駐留（string interning）在中央快取中為每個相異字串存放一份共享副本。重複出現的值指向同一份被快取的位元組，而不是另外配置一份。小型 handle 讓這些值的複製與比較都很便宜，而預先計算的雜湊避免了雜湊時再次讀取整個字串。

NautilusTrader 的駐留識別碼元件使用 `Ustr`。每個 `Ustr` 都是指標大小的 `Copy` handle，帶有預先計算的雜湊與穩定的直接字串存取。`InstrumentId` 這類複合型別透過儲存這些 handle，保有同樣低廉的複製語意。

### 回收邊界

字串快取在整個行程生命週期中保留每個相異值。這種保留讓複製出的 handle 與回傳的字串切片保持有效，無需參考計數、存取 guard，也無需在識別碼型別上加上明確的生命週期參數。行程的清理（teardown）即是正常的回收邊界。

這些保證排除了對個別條目進行安全回收的可能。Rust 可以在不執行任何程式碼的情況下複製 `Copy` 值，因此原子參考計數無法觀察到每一次複製。加入回收機制的設計會改變識別碼合約：

- 參考計數需要 `Clone` 與 `Drop`，這會移除識別碼及含有它們的型別上的 `Copy`。
- 借用式或受世代（epoch）保護的儲存，需要在字串存取點加上生命週期或存取 guard。
- 世代化 handle 允許回收，但會讓查找變成可失敗，並使過期的 handle 失效。
- 全域快取重置只有在已證明的靜默點（quiescent point）才安全：所有 handle、參照與外部指標都必須先銷毀，屆時不能有任何 task 或執行緒還持有它們。

### 儲存邊界

駐留最適合取自有界、行程範圍集合的識別碼，以及重複率足以受惠於去重的值。相異值會隨每筆委託（order）、交易或訊息增加的識別碼，會讓快取在整個行程生命週期內持續增長。

當外部協定提供合適的上限時，固定容量的行內儲存能保有 `Copy`。例如 `TradeId` 使用 36 字元的 `StackStr`。當回收比 `Copy` 更重要時，持有式或參考計數式儲存提供動態容量。

領域模型中也存在相容性例外：`ClientOrderId`、`VenueOrderId`、`PositionId` 與 `OrderListId` 維持 `Ustr` 支撐，因此保留每個相異值。識別碼儲存參與了所支援的傳值 C ABI，因此更廣泛的重設計，有賴以轉換為基礎的繫結（binding）取代原始的佈局共享。

儲存邊界還包含對每個相異值、以及解析期間駐留之所有中繼字串的事前估算。行程內所有 `Ustr` 的使用共享同一個快取，因此其記憶體成本來自集合總量，而不是每個識別碼型別各有一份預算。

### Polymarket 規模示例

Polymarket 的金融商品（instrument）代號（symbol）由 66 位元組的 condition ID 搭配 77 或 78 位元組的 token ID 組成，形成 144 或 145 位元組的駐留代號（symbol）。以 64 位元 `ustr` 1.1.0 的佈局計算，600,000 個相異 `InstrumentId` 值約需 150 MiB。這涵蓋保留的識別碼值、快取查找表與預留的字串儲存。

Polymarket 的解析路徑還會駐留每個原始 token ID 與每個 condition ID。對來自約 300,000 個市場的 600,000 個金融商品（instrument），在計入商品物件、描述、map 與其他 metadata 之前，這些條目就把估計提高到約 300 MiB。該估計假設商品與 token ID 各自相異，並包含快取之幾何配置器（allocator）預留的容量，因此不是精確的常駐集（resident set）量測。

NautilusTrader 接受這個有界成本，以在整個金融商品（instrument）宇宙中保有 `Copy`、穩定的直接存取與全域去重。無界的外部相異 ID 串流則不在這個儲存模型之內。

## 集合

依迭代語意與信任邊界選擇雜湊集合：

| 需求                                   | 集合                     |
| -------------------------------------- | ------------------------ |
| 可觀察的插入順序迭代。                 | `IndexMap` 或 `IndexSet`。|
| 高頻查找且無需可觀察的迭代順序。       | `AHashMap` 或 `AHashSet`。|
| 金鑰由不可信的第三方選擇。             | `HashMap` 或 `HashSet`。  |
| 外部 API 要求標準集合。                | `HashMap` 或 `HashSet`。  |

預設的 `AHashMap` 與 `AHashSet` 實例會隨機化其雜湊器狀態，因此迭代順序不穩定。當迭代順序影響以下任一結果時，讓該順序成為確定性：

- 發出的事件。
- 送往 venue（交易場所）的指令與流量。
- 持久化的輸出。
- 隨機數的消耗。

沒有任何呼叫端會觀察到順序的迭代，不需要穩定化。

> Default `AHashMap` and `AHashSet` instances randomize their hasher state, so their iteration order is not stable.

當插入順序既是確定性、且本身就是所需序列時，使用 `IndexMap` 或 `IndexSet`；否則保留雜湊集合並在使用點排序。有序遍歷不頻繁、或保序移除是熱點時，優先排序。`shift_remove` 以平均 O(n) 時間保持相對順序；`swap_remove` 平均 O(1)，但可能移動最後一個條目。

`AHash` 並非密碼學安全。在不可信金鑰使雜湊洪水（hash-flooding）抵抗成為安全邊界一部分之處，改用 `HashMap` 或 `HashSet`。

## 文件

### 涵蓋範圍與語氣

- 為公開項目加上文件註解。私有行為只有在不明顯的脈絡可能導致誤讀時，才以一般註解記錄。
- 為公開模組與具有不明顯合約的模組加上模組文件。不要對私有的葉模組添加樣板。
- 使用陳述語氣（indicative mood）："Returns the account ID"，而不是 "Return the account ID"。
- 公開欄位與列舉變體的文件以句號結尾。
- 文件密度與鄰近項目一致。不要為了讓裸區塊看起來整齊而添加充數註解。
- 私有欄位的重要脈絡放在型別層級文件中，而不是逐一記錄每個欄位。

當公開函式的合約無法從型別與名稱完全看清時，為其撰寫文件。涵蓋可失敗條件、panic 條件、安全義務與不明顯的輸入語意。

### Rustdoc 區段

Rustdoc 區段標題使用 Title Case（每個主要單字字首大寫）：

- `# Examples`
- `# Errors`
- `# Panics`
- `# Safety`
- `# Notes`
- `# Thread Safety`
- `# Feature Flags`

`# Errors` 描述以 `Returns an error if` 開頭；回傳 `Option` 時改用 ``Returns `None` if``。`# Panics` 描述以 `Panics if` 開頭。描述失敗條件時，不要重複簽名中具體的錯誤型別。保留會影響呼叫端行為的區別，例如可重試與永久性失敗。

單一條件用一句以句號結尾的話：

```rust
/// # Errors
///
/// Returns an error if the currency conversion fails.
```

多個條件時，使用同一個引導語（lead-in）並緊接冒號：`Returns an error if:`、``Returns `None` if:`` 或 `Panics if:`。每個條件放在一個以大寫字母開頭、以句號結尾的項目符號中。換行的項目符號，句號放在最後一行的結尾。

```rust
/// # Errors
///
/// Returns an error if:
/// - The market price cannot be found.
/// - The conversion rate calculation fails.
```

```rust
/// # Panics
///
/// Panics if:
/// - The quantity is zero.
/// - The quantity exceeds the supported range.
```

文件 hook 會檢查 `# Errors` 與 `# Panics` 區段中的這些引導語與項目符號句號。它跳過 fenced code block，並在下一個區段標題或文件區塊結尾停止。下方的抑制標記只豁免合約檢查，不豁免措辭與標點檢查。

`# Errors` 只用於回傳 `Result`、`PyResult` 或 `Option` 的函式。`# Panics` 只在函式可能 panic 時使用；函式不會 panic 時，直接移除該區段，不要聲明它不會 panic。

文件 hook 能辨識回傳 `Result` 之函式中的直接 panic 點。當是被呼叫函式提供了已記錄的 panic 時，在文件區塊正上方放 `// panics-doc-ok`。`// errors-doc-ok` 放同一位置，僅用於簽名檢查無法辨識的特殊錯誤合約。

### 文件範例

`make cargo-test-doc` 會編譯並執行文件範例。為每個 fence 加註：

| Fence          | 行為             | 用途                                |
| -------------- | ---------------- | ----------------------------------- |
| `rust`         | 編譯並執行。     | 無外部依賴的自包含範例。            |
| `rust,no_run`  | 編譯但不執行。   | 需要 catalog、網路或 venue 的範例。 |
| `ignore`       | 不編譯也不執行。 | 虛擬碼。說明為何無法編譯。          |
| `compile_fail` | 必須編譯失敗。   | 示範被拒絕的用法。                  |
| `text`         | 非程式碼。       | 目錄樹、輸出或圖表。                |
| `bash`、`json` | 非 Rust。        | 指令或 payload。                    |

當僅是 runtime 依賴不可用時，優先 `no_run` 而非 `ignore`。設定行必須編譯、但會遮蔽渲染後的範例時，以 `#` 前綴隱藏。

範例放在公開項目上。Rustdoc 也會收集私有項目文件中的 fence，但那些範例無法 import 它們所記錄的項目。

## Python 繫結（bindings）

### PyO3 命名與錯誤

- 以 `#[pyo3(name = "...")]` 改名的 Rust 函式，加上 `py_` 前綴。
- 當繫結（binding）需要 Rust 專用的包裝型別時，加上 `Py` 前綴，並在暴露 Python 名稱時去掉該前綴。
- 公開的 adapter stub metadata 使用 `nautilus_trader.adapters.<adapter_name>`。runtime 模組路徑使用 `nautilus_trader._libnautilus.<adapter_name>`。
- 以 `nautilus_core::python` 的 `to_pyvalue_err`、`to_pytype_err`、`to_pyruntime_err`、`to_pykey_err`、`to_pyexception` 或 `to_pynotimplemented_err` 轉換標準 Python 例外。

`crates/pyo3/src/lib.rs` 註冊的子模組是公開 API。不要在重構的副作用中把內部 crate 加為新的 Python 子模組。當能維持公開套件結構時，將有意為之的 class 註冊進既有子模組。刻意的子模組變更也要更新 `check_nautilus_conventions.sh` 中的白名單。

每個子模組註冊保持為 `let n = "<name>"` 加上一個 `pyo3::wrap_pymodule!(<path>)` 呼叫。名稱必須與目標路徑的最後一個組成部分一致。

### PyO3 列舉

Nautilus 領域的整數列舉使用 `frozen`、`eq`、`eq_int`、`from_py_object` 與 `rename_all = "SCREAMING_SNAKE_CASE"`。

不要為 `eq_int` 列舉加上 PyO3 的 `hash` 屬性。其產生的 hash 與 Python 對相等整數判別值（discriminant）的 hash 不同，會破壞「相等的值必有相等的 hash」這條規則。改為直接回傳判別值（discriminant）：

```rust
#[pymethods]
impl MyEnum {
    const fn __hash__(&self) -> isize {
        *self as isize
    }
}
```

### 型別 stub 註解

每個暴露給 Python 的型別與函式都需要對應的 `pyo3-stub-gen` 註解：

| PyO3 構件        | Stub 註解                                        |
| ---------------- | ------------------------------------------------ |
| `#[pyclass]`     | `pyo3_stub_gen::derive::gen_stub_pyclass`。      |
| 列舉 `#[pyclass]` | `pyo3_stub_gen::derive::gen_stub_pyclass_enum`。 |
| `#[pymethods]`   | `pyo3_stub_gen::derive::gen_stub_pymethods`。    |
| `#[pyfunction]`  | `pyo3_stub_gen::derive::gen_stub_pyfunction`。   |

- class 與 enum 的 stub 註解放在 `#[cfg_attr(feature = "python", ...)]` 中，緊貼在 runtime 的 `pyo3::pyclass` 屬性之下。
- `gen_stub_pymethods` 緊貼在 `#[pymethods]` 之下。
- `gen_stub_pyfunction` 放在文件註解之後、`#[pyfunction]` 的正上方。
- stub 的 `module` 設為 Python import 該物件時的來源套件。
- 將 `pyo3-stub-gen` 加為可選依賴，並納入 `python` feature。

### 產生的 Python 產物

Python 對外介面會將產生的 `.pyi` 檔案提交在 `python/nautilus_trader/` 之下，產生的包裝器（wrapper）文件註解提交在 `crates/**/src/python/` 之下。兩者都以以下指令重新產生：

```bash
make py-stubs
```

在變更任何暴露給 Python 的 Rust 項目、其 stub 註解、其核心文件註解或 adapter feature 接線之後，執行該 target。將每個變更過的產生產物隨原始變更一起提交。

stub 產生器會在呼叫 Cargo 前移除 `extension-module`。僅透過 `extension-module` 才會啟用的 feature，必須明確加進 `python/generate_stubs.py` 的 `cargo_features`；否則其匯出的型別會從產生的 stub 中消失。Interactive Brokers 的 `gateway` feature 是範本。

Python target 接受 `python/pyproject.toml` 中 `required-version` 定義的 uv minor 版本系列。當安裝的版本落在該範圍外，`make sync`、`make py-stubs` 與 `make build-debug` 會停止。執行 `make update-uv` 以安裝 `.nautilus-engineering/tools.toml` 中精確的專案版本。

不要編輯 `crates/**/src/python/` 中的包裝器（wrapper） `///` 註解。編輯核心 Rust 項目的文件並重新產生。文件同步會：

- 保留 `# Errors` 與 `# Safety`。
- 丟棄 `# Panics`，讓 panic 合約不跨過 Python API 邊界。
- 移除 Rust 的 intra-doc 連結。
- 將 Rust 的 `::` 路徑轉為 Python 的 `.` 路徑。

### Rust-Python 物件所有權（ownership）

`Py<T>` 持有 Python 物件的參照。依附在直譯器上時以 `Py::clone_ref` 克隆，或使用 `nautilus_core::python::clone_py_object`。額外的 `Arc<Py<T>>` 通常不必要，因為 `Py<T>` 已提供共享所有權（ownership）。

克隆 Python 參照無法打破循環。當反向參照不應讓其目標繼續存活時，使用 Python 弱參照。

## 測試慣例

- 一般行內測試使用 `mod tests`。
- 以 `#[rstest]` 取代 `#[test]`，非參數化測試也一樣。
- 非參數化的 async 測試使用 `#[tokio::test]`。
- 測試模組與僅測試用檔案保持 `#[cfg(test)]`。不要在 production 程式碼中添加測試行為或介面。
- JSON 夾具（fixture）存放在 crate 的 `test_data/` 目錄下，以 `include_str!` 載入。
- 使用相異且非預設的輸入與精確的期望值。對每個穩定欄位做斷言。
- 除非測試檢查的是逐步的狀態變化，否則把斷言群組放在 setup 與操作之後。
- 不要使用 Arrange、Act、Assert 分隔註解。

每個 workspace 成員在 `Makefile` 的 `CORE_CRATES`、`ADAPTER_CRATES` 或 `NO_TEST_CRATES` 中恰好出現一次。只有當 crate 同時滿足以下兩個條件時，才將其加入 `NO_TEST_CRATES`：

- 未定義任何 Rust 測試 target。
- 不含 `#[test]`、`#[rstest]` 或 `#[test_case]` 函式。

當同一行為適用於多個輸入時，進行參數化：

```rust
#[rstest]
#[case("AUDUSD", false)]
#[case("CL.FUT", true)]
fn test_symbol_is_composite(#[case] input: &str, #[case] expected: bool) {
    assert_eq!(Symbol::new(input).is_composite(), expected);
}
```

### 測試 spec

建構子參數眾多的事件，在 `events/order/spec/` 之下、事件旁，使用流暢（fluent）的 `bon` spec。以 `#[cfg(any(test, feature = "test-support"))]` 閘控該模組，讓下游測試可以選擇加入，而不會把 spec 加進 production 建置。

- 以 `finish_fn = into_spec` derive `bon::Builder`。
- 必要欄位給予確定的有效預設值。可選欄位保持 `Option<T>`。
- 事件 ID 以 `crate::stubs` 的 `test_uuid()` 為預設。
- 藉由轉發 production 建構子來實作 `build()`。
- 直接回傳事件，因為 spec 的預設值依建構即有效。
- 在 spec 模組中用一個測試釘住每個預設值。

只覆寫與呼叫端相關的欄位：

```rust
let fill = OrderFilledSpec::builder()
    .last_qty(Quantity::from(50_000))
    .trade_id(TradeId::from("TRADE-1"))
    .build();
```

在 plain `cargo test` 之下，比較 UUID 序列的測試之前要呼叫 `reset_test_uuid_rng()`。`cargo nextest` 在全新行程中啟動每個測試，序列會自動重置。

### 屬性測試（property-based tests）

當某個不變量（invariant）橫跨示例無法覆蓋的輸入類別時，使用 `proptest`。將 strategy 保持在屬性測試（property test）套件附近，並以明確的邊界情況組合各範圍。

屬性測試（property test）的名稱以 `prop_` 前綴，並在 `proptest!` 內的測試保留 `#[rstest]`。大型套件可以使用 `property_tests` 模組或專屬檔案，但本 repository 也將聚焦的屬性測試（property test）放在其單元測試旁。

## Unsafe Rust

unsafe 程式碼必須讓其證明義務可審查：

- 每個 unsafe 函式都要有 `# Safety` 區段，完整陳述呼叫端的義務。
- 每個 unsafe 操作的正上方放 `SAFETY:` 註解，說明其前置條件為何在該處成立。
- 每個 unsafe 操作包進自己的 `unsafe { ... }` 區塊。workspace crate 對 `unsafe_op_in_unsafe_fn` 設 deny。
- null、對齊、溯源（provenance）與其他健全性（soundness）條件使用常開檢查。
- 為 unsafe 程式碼周圍的可觀察行為添加針對性測試。測試支持證明，但不建立健全性（soundness）。
- unsafe 的 `Send` 或 `Sync` 實作需要一份涵蓋所有可達行為的證明：

  - 狀態。
  - 別名。
  - 回呼（callback）。
  - 泛型參數。
  - 安全方法。
  - 克隆。
  - 銷毀。

對跨 FFI 的原始 vector，遵循 [FFI 記憶體合約](../../../docs/developer_guide/ffi.md)。移交之後，配置的記憶體由外部程式碼擁有，且必須恰好呼叫一次對應的 `vec_drop_*` 函式。

## 其他產生的產物

### FFI 繫結（bindings）與精度

只有 `nautilus-core` 與 `nautilus-model` 暴露 `ffi` feature。變更它們的 C ABI 時，直接檢查這兩個 crate：

```bash
cargo check -q -p nautilus-core --features ffi
cargo check -q -p nautilus-model --features ffi,python,high-precision
```

crate 本地的 `cbindgen.toml` 檔案定義供原生消費者使用的標頭佈局。不要對其他 workspace crate 添加 `ffi` feature 或 `src/ffi` 模組。

執行 `make check-cbindgen-abi`。它會產生兩份標頭並檢查其公開名稱與相容性列舉值，也會對照編譯一份 C11 消費者。排程的夜間測試會執行此檢查。

### Cap'n Proto schema

schema 檔案位於 `crates/serialization/schemas/capnp/`，產生的 Rust 位於 `crates/serialization/generated/capnp/`。

- 欄位加在最後。
- 不要移除欄位或重用欄位編號。過時的欄位在註解中標記為棄用。
- 以 `make regen-capnp` 重新產生。
- 檢視 `git diff crates/serialization/generated/capnp`。
- 執行 `make check-capnp-schemas` 驗證已提交的輸出。
- 以 `make cargo-test-crate-nautilus-serialization` 測試 serialization crate。

依照[環境設定](../../../docs/developer_guide/environment_setup.md#capn-proto)安裝釘選版本的編譯器。產生的繫結（binding）維持提交在 repo 中，讓 docs.rs 無需該編譯器也能建置。

## 譯註

1. 「涵蓋範圍與語氣」中「使用陳述語氣（indicative mood）」（"Returns the account ID" 而非 "Return the account ID"）與「公開欄位與列舉變體文件以句號結尾」等規則，規範的對象是 repo 內以英文撰寫的 rustdoc 文件註解；中文貢獻者撰寫 doc comment 時仍依英文規則。
2. 本頁多處慣例的機械強制來源是「權威依據」表中的 `.pre-commit-hooks/` 檢查腳本與 `scripts/ci/check-workspace-test-coverage.sh`——對應區域的修改若違反慣例，pre-commit 會直接擋下，可將本頁當作那些腳本的說明書。
3. wire（venue 線路表示的列舉／模型／值）、spec（`*Spec` 的 bon builder 產物）、builder、stub（`.pyi` 型別 stub）、client（adapter 的協定 client）、metadata、payload、production、fence、typestate 等已群組登錄於 [glossary](../../glossary.md)「A. 保留英文」的框架與生態詞行（glossary.md:34，保留英文）；soundness／provenance／design by contract／seam／fixture／hash-flooding／discriminant 等採中譯加括注。
4. 本次對齊（`55c0e82053`）新增的詞均已入 glossary：字串駐留（string interning）、常駐集（resident set）、靜默點（quiescent point）、行外（out-of-line）、模組根（module root）為 B 表（每次括注）；引導語（lead-in）、建構間距（construction spacing）為 C 表。
