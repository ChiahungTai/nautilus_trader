# nautilus_execution — 下單全生命週期引擎

> 對應 Python shell：`python/nautilus_trader/execution/`（純 re-export）

## 模組職責

訂單管理與下單全生命週期：執行引擎、撮合引擎、訂單管理、訂單模擬器、對帳。

## 內部結構

- `engine/`——ExecutionEngine（命令/事件流轉）
- `matching_engine/`——撮合核心；**backtest 的模擬撮合重用這套 matching core**（live 與 backtest 共用撮合程式碼的關鍵——行為一致性的基礎）
- `order_manager/`——訂單狀態管理
- `order_emulator/`——OrderEmulator（touch liquidity 模擬下單）
- `reconciliation/`——與 venue 的對帳（crash 後恢復機制的核心）
- `models/`、`client/`——client 介面；adapter 的 ExecutionClient 實作對接處

## 架構定位

中層（依賴 common、model）。被 risk、trading、system、event_store 消費；adapter 的 execution clients 實作 `client/` 介面。

## Module Boundaries

- Depends on: common、model
- Consumed by: risk、trading、system、event_store；live / backtest 經 system 使用
- Does NOT depend on: data、portfolio、任何 adapter——依賴方向單向，execution 不認識上層
