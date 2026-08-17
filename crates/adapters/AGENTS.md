# crates/adapters — venue adapter crates（adapter 邏輯的真實所在）

> Python 側 `python/nautilus_trader/adapters/<name>/` 全部是純 re-export shell——**改 adapter 行為來這裡，不是 Python 側**

## Adapter 清單（與 Python 側目錄 1:1）

architect_ax、betfair、binance、bitmex、blockchain、bybit、coinbase、databento、deribit、derive、dydx、hyperliquid、interactive_brokers、kraken、lighter、okx、polymarket、sandbox、tardis

## 標準 crate 解剖

`crates/adapters/<name>/src/`：
- `config.rs` + `python/config.rs`——客戶端 config（pyclass；**憑證欄位在此**，Debug 手動實作以 redact secrets）
- `factories.rs` + `python/factories.rs`——`<Name>DataClientFactory` / `<Name>ExecutionClientFactory`（trait 有 create / create_client / name / config_type；含 proxy 傳播與錯誤訊息憑證 redact）
- `data/`、`execution(.rs)`——DataClient / ExecutionClient 實作
- `http/`、`websocket/`、`signing/`——通訊與簽章（EIP-712 / ED25519 等）
- providers（instrument provider）、`common/`、models、tests

## Fork 活躍 adapter（維護者近期工作區）

- **polymarket**：多 `resolve/`、`rtds.rs`（RTDS 價格來源）、`PolymarketUpDownEventSlugConfig`、`SignatureType`；憑證含 private_key / funder / signature_type / proxy_url（`python/config.rs`）
- **lighter**：config 走 `environment` + `api_key_index`（非明文 secret）；`LighterEnvironment` enum
- **derive**：多 `DeriveExecFactoryConfig`（exec factory 本身可配置）；`DeriveEnvironment`；providers.rs

## 模組邊界

- Depends on: common、core、model（+ network 等）——adapter 依賴核心，**核心不 import 任何 adapter**（adapter 經 factories 注入系統）
- Python 側 shell 的固定 anatomy：star-import `_libnautilus.<name>` → `__all__`（`<VENUE>` 常數、CLIENT_ID、configs、factories、enums）→ `fixup_module_names`。唯一例外見 [Python 側 adapters](../../python/nautilus_trader/adapters/AGENTS.md)

## 測試

`make cargo-test-adapters`（cargo-nextest）；憑證 redact 有專門測試（例：polymarket `factories.rs`）
