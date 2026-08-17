# adapters（Python 側）— 純 re-export shells

**adapter 邏輯的真實所在是 `crates/adapters/<name>/`**（crate 解剖、憑證處理、清單見 [crates/adapters/AGENTS.md](../../../crates/adapters/AGENTS.md)）。

## Shell anatomy（每個 adapter 固定模式）

每個 adapter 目錄只有 `__init__.py`（數十行）+ 生成的 `__init__.pyi`：
star-import `nautilus_trader._libnautilus.<name>` → `__all__` 列 `<VENUE>` 常數、`<VENUE>_CLIENT_ID`、`<Name>DataClientConfig` / `DataClientFactory`、`<Name>ExecClientConfig` / `ExecutionClientFactory`、enums → `fixup_module_names`。

## 例外

- `binance/instruments.py`：`load_binance_instruments()` 以 `asyncio.to_thread` 包 Rust 函數（v1 instrument provider 的 v2 替代）

## 使用者視角

寫 config（Rust pyclass：憑證欄位、environment enum）→ 傳 factory 給 `LiveNode` builder。不在此層改行為。

## Fork 活躍 adapter

polymarket / lighter / derive——行為修改在 `crates/adapters/<name>`（憑證 redact、proxy、簽章、WS 重連都在 Rust 側）。
