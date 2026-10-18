# Upstream findings（候選回饋——user 對外 GitHub 互動自控）

> 來源：2026-10-18 CR-16 gap 收斂調查（`.agent-tmp/cr16-gap-analysis.md`）。
> 依 AGENTS.md「Git and public interaction」——對外 issue/PR 由 user 決定與執行；本檔僅記錄證據。

## 1. `crates/adapters/bybit/bin/ws_exec.rs` 未宣告 `[[bin]]`（疑漏）

- **證據**：`cargo metadata` universe 不含此 target（rust-analyzer scip 因此不產此文檔）；檔案存在且非空（WebSocket 執行測試工具 bin）。
- **對照**：`crates/adapters/hyperliquid/Cargo.toml:154` 與 `crates/adapters/okx/Cargo.toml:155` 皆宣告了各自的 bin target——bybit 疑漏。
- **影響**：cargo 不編譯該檔；任何以 cargo target 為宇宙的工具（rust-analyzer/SCIP/clippy 全 target 模式）看不到它。
- **建議修法**（upstream PR）：`crates/adapters/bybit/Cargo.toml` 補 `[[bin]] name = "ws_exec" path = "bin/ws_exec.rs"`（照 hyperliquid/okx 同形）；或若已棄用則刪檔。
- **我方現況**：`.code-reality.toml` 已帶理由 exclude（死檔面）；upstream 修正後可移除該條。

## 2. `crates/network/tests/integration/common/client_logging.rs` 零引用（死檔）

- **證據**：crates/network 全域 rg 無任何 `mod client_logging`/`use ...client_logging`。
- **建議**：upstream 清理或接線；我方已 exclude（死檔面）。
