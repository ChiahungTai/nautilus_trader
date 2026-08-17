# crates/ — Rust Workspace（domain truth 所在）

NautilusTrader v2 是 **Rust-native 引擎**：引擎、領域模型、adapter 通訊邏輯的 truth 都在這個 workspace；`../python/nautilus_trader/` 是薄 PyO3 shell。理解與修改程式碼以這裡為起點。

> 上游關係：本 repo 是 fork（origin=ChiahungTai/nautilus_trader，upstream=nautechsystems/nautilus_trader），追蹤 upstream v2 系列（版號權威在 root `version.json`）；v1（Cython）線在上游 `develop_v1`，本 repo 不含 Cython。

## 怎麼讀這個 codebase（建議順序）

行為契約（capability）以 [../docs/](../docs/AGENTS.md) 的 concepts 為準——docs 決定 capability、source 顯示 implementation；實作導航從下面開始：

1. [model](model/AGENTS.md)——認識共同語彙（Order / Data / Instrument / 事件）
2. [common](common/AGENTS.md)——actor 系統、MessageBus、Cache
3. [system](system/AGENTS.md)——Kernel 如何編排一切
4. 沿 data（資料引擎）與 [execution](execution/AGENTS.md)（下單生命週期）深入
5. [adapters](adapters/AGENTS.md)——周邊 venue 整合；[trading](trading/AGENTS.md)——策略擴充點

## 分層依賴（單向向下；依各 crate Cargo.toml 的 nautilus-* 內部依賴）

```
L0  core
L1  model（core）・serialization・indicators・cryptography・plugin
L2  common・network
L3  execution・analysis・persistence・infrastructure
L4  portfolio・data
L5  risk・trading
L6  system
L7  backtest・live・event_store
旁支  testkit・cli（獨立 binary）
頂  pyo3（聚合全部綁定 + 全部 adapter crates）
```

## Python↔Rust 對應

- 每個 crate 的 `src/python/` 是 PyO3 綁定層（可選 feature `python`）；**改 Python API 行為 = 改這裡或底層 Rust，不是 `python/` 目錄**
- `crates/pyo3/src/lib.rs` 聚合：`#[pymodule] _libnautilus` 以 `wrap_pymodule!` + `sys.modules` 別名掛出 `_libnautilus.<domain>`；Python 各 domain `__init__.py` star-import（機制細節見 [python/nautilus_trader/AGENTS.md](../python/nautilus_trader/AGENTS.md)）
- **無 Python 綁定的純 Rust crate**：`cli`（獨立 binary）、`event_store`、`plugin`、`persistence/macros`（proc-macro）
- **名稱不對齊**：`nautilus_system` 無對應 python 目錄（`PyController` 掛到 `nautilus_trader.trading`）；python `config/` 是純 Python 聚合模組（無對應 crate）

## Crate 導航

| crate | 職責 | 深入 |
|---|---|---|
| core | 基礎型別（datetime / string / uuid / serialization） | — |
| model | 交易領域模型（orders / events / data / orderbook / instruments） | [model/AGENTS.md](model/AGENTS.md) |
| common | actor 系統、msgbus、cache、clock、logging | [common/AGENTS.md](common/AGENTS.md) |
| data | 資料引擎（ingestion / 處理 / 聚合 / option chains） | — |
| execution | 下單生命週期（engine / matching / emulator / reconciliation） | [execution/AGENTS.md](execution/AGENTS.md) |
| system | Kernel / Trader / Controller 編排 | [system/AGENTS.md](system/AGENTS.md) |
| trading | Strategy / ExecAlgorithm（Python 擴充點） | [trading/AGENTS.md](trading/AGENTS.md) |
| live | LiveNode 即時節點（builder / queue / plugin / state） | — |
| backtest | 回測引擎（matching core 重用 execution） | — |
| portfolio | 持倉追蹤 / 績效 / 風險 | — |
| risk | 下單前驗證 / sizing / controls | — |
| persistence | Parquet 儲存 / catalog / wranglers | — |
| event_store | append-only 事件權威日誌（純 Rust） | — |
| network | HTTP / WS / TCP client + rate-limit / retry / TLS | — |
| infrastructure | Redis / SQL 後端 | — |
| serialization | Arrow / Cap'n Proto / SBE | — |
| indicators | 技術指標（trait `Indicator`） | — |
| analysis | 投組分析 / 績效統計 | — |
| cryptography | 簽章 / TLS / provider 安全工具 | — |
| plugin | cdylib 插件邊界契約（純 Rust） | — |
| cli | DB 管理等 CLI binary（純 Rust） | — |
| testkit | 測試工具 | — |
| adapters/* | venue adapter（見下） | [adapters/AGENTS.md](adapters/AGENTS.md) |

## 測試與驗證

- Rust 測試走 **cargo-nextest**（不是裸 cargo test）：`make cargo-test`、`make cargo-test-core`（快速本機）、`make cargo-test-adapters`、`make cargo-test-sim`（madsim）、`make cargo-miri*`（UB 檢測）
- 高風險變更遵循 root `AGENTS.md`（live 交易系統的正確性標準：不弱化測試、不改生成物、exact arithmetic）
