# nautilus_trading — 策略機制與 Python 擴充點

> 對應 Python shell：`python/nautilus_trader/trading/`（純 re-export，無 Python 邏輯）

## 模組職責

策略（Strategy）、執行演算法（ExecAlgorithm）、交易 sessions、內建策略。

## Python 使用者的核心擴充點

- `PyStrategy`（`src/python/strategy.rs`，`#[pyclass(name="Strategy", unsendable, subclass, weakref)]`）——**使用者 Python subclass 的 `nautilus_trader.trading.Strategy` 就是這個**；內部 `PyStrategyInner` 持有 `StrategyCore` 共享狀態
- Rust 側 `trait Strategy: DataActor`（`strategy/mod.rs`）+ `StrategyCore` / `StrategyNative`（`strategy/core.rs`）
- ExecAlgorithm 同模式（`python/algorithm.rs` 的 `ExecutionAlgorithm`）

## 其他結構

- `strategy/`（api / config / core）、`algorithm/`、`controller.rs`、`sessions.rs`、`examples/`（內建策略，如 EmaCross 系列 config）
- `OrderFactory` 不在此——在 `nautilus_common`（見 [common/AGENTS.md](../common/AGENTS.md)）

## 架構定位

中上層（依賴 analysis、common、execution、indicators、model、portfolio）；被 system 消費。`PyController`（來自 nautilus_system）掛到本 crate 的 python domain（見 [system/AGENTS.md](../system/AGENTS.md)）。

## Module Boundaries

- Depends on: analysis、common、execution、indicators、model、portfolio
- Consumed by: system、testkit
- Does NOT depend on: data、system、任何 adapter
