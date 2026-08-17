# nautilus_common — 系統地基：actor 系統、msgbus、cache、clock

> 對應 Python shell：`python/nautilus_trader/common/`（純 re-export，無 Python 邏輯）

## 模組職責

框架的系統地基：actor 系統、in-process MessageBus、Cache（狀態快取）、Clock、logging、messages、factories、live runtime 生命週期（`live/runtime` 的 `shutdown_runtime`——Python atexit 時的 graceful shutdown 入口）。

## 架構定位

中層地基（依賴 core / indicators / model / serialization）；被 data、execution、system、live、backtest 等中上層消費。

## 關鍵型別與機制

### Actor 系統（`src/actor/`）
- `trait Actor`（`actor/mod.rs`）——Rust 原生 trait
- `DataActor`（`actor/data_actor.rs`）——v2 的 Python 可繼承基類；`PyDataActor`（`src/python/actor.rs`，pyclass `subclass`）掛到 `nautilus_trader.common`
- v2 已移除舊的泛用 `Actor` Python 基類——Python 端客製元件繼承 `DataActor`（`Strategy` / `Controller` 也都 extends `DataActor`）
- `indicators.rs`、`registry.rs`——actor 的指標註冊與 registry

### 其他核心
- `Cache`、`MessageBus`、`OrderFactory`——全 Rust，經 `nautilus_trader.common` 暴露
- `OrderFactory` 掛在 common 而非 trading：Strategy 透過 `order_factory` property 取用

## Module Boundaries

- Depends on: core、indicators、model、serialization
- Consumed by: execution、data、portfolio、risk、trading、system、live、backtest、adapters
- Does NOT depend on: 引擎類 crate（execution、data、system…）
