# Upstream findings（候選回饋——2026-10-18 user 授權對外寄送）

> 來源：2026-10-18 CR-16 gap 收斂調查（`.agent-tmp/cr16-gap-analysis.md`）。
> 2026-10-18 複核：兩項均對 upstream `develop`（fetch 後）重驗成立，並已以 GitHub issues 寄達 nautechsystems/nautilus_trader（user 授權）。

## 1. `crates/adapters/bybit/bin/ws_exec.rs` 空殼 stub（僅 license banner、零碼、無 `[[bin]]`）

- **證據（2026-10-18 對 upstream develop 重驗）**：檔案僅 14 行＝license banner，無任何程式碼、無 `fn main`；`cargo metadata` universe 不含此 target；bybit `Cargo.toml` 只宣告 `bybit-http`/`bybit-ws-data`/`bybit-flatten` 三個 bin（:130-146）＋examples/stress。
- **初判更正**：CR-16 調查初判「非空 WebSocket 工具 bin 漏宣告」**不準**——複核為空殼 leftover。處置建議＝刪檔或補完。
- **我方現況**：`.code-reality.toml` 已帶理由 exclude（死檔面）；upstream 修正後可移除該條。

## 2. `crates/network/tests/integration/common/client_logging.rs` 零引用（死檔）

- **證據（2026-10-18 對 upstream develop 重驗）**：檔案在 upstream develop 存在；`git grep client_logging upstream/develop -- crates/network` 零命中（無 mod/use 引用）。
- **建議**：upstream 清理或接線；我方已 exclude（死檔面）。
