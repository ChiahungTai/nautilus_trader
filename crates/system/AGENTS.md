# nautilus_system — 系統編排：Kernel、Trader、Controller

> Python 對應：**沒有** `python/nautilus_trader/system/` 目錄——`PyController` 以 `nautilus_trader.trading.Controller` 掛載（system 依賴 trading、不能反向自掛；見 `crates/pyo3/src/lib.rs`）

## 模組職責

把 data / risk / execution 引擎、portfolio、trader、event store 編排成完整系統。

## 關鍵型別

- `NautilusKernel`（`kernel.rs`）——擁有 clock / cache / portfolio / trader / order-emulator + data / risk / execution engines，圍繞 in-process MessageBus；內部以 `Rc<RefCell<_>>` 共享、不跨 FFI 邊界；**不直接暴露給 Python**
- `Trader`（`trader.rs`）——同樣不暴露 Python；v2 的 Python API 沒有 Trader，節點層由 `LiveNode` / `BacktestEngine` 取代
- `Controller`（`controller.rs`，Rust struct）+ `PyController`（`python/controller.rs`，`#[pyclass(subclass, extends=PyDataActor)]`）——Python 可繼承寫 controller
- `builder.rs`、`registration.rs`（factory 註冊 / FactoryRegistry）、`event_store.rs`（接入 `nautilus_event_store` 的 replay 路徑）、`messages/`

## Kernel 生命週期

build → start engines → start trader →（live：connect data → connect exec → `start_trader`）→ `stop_trader` → `finalize_stop`（存狀態、seal event-store run）

## 架構定位

上層編排（依賴 common、data、execution、model、persistence、portfolio、risk、trading）；backtest、live、event_store 建立在 system 之上。

## Module Boundaries

- Depends on: common、data、execution、model、persistence、portfolio、risk、trading
- Consumed by: backtest、live、event_store、pyo3
- Does NOT depend on: 任何 adapter crate——adapter 經 factory registry 注入（依賴反轉）
