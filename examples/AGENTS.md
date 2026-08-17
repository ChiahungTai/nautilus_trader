# examples/ — 範例腳本

- `backtest/`：依 venue / 主題的策略回測腳本（如 `crypto_ema_cross_ethusdt_trade_ticks.py`、`databento_cme_quoter.py`）
- `live/<adapter>/`：各 adapter 的即時範例；**Rust-native adapter 的測試入口是統一命名的 `data_tester.py` / `exec_tester.py`**（例：`.venv/bin/python examples/live/lighter/data_tester.py --lighter-environment testnet`）
- `sandbox/`：即時資料 + 模擬成交（README 標 legacy）
- `quickstarts/`、`tutorials/`、`other/`、`utils/`

跑之前需先 `make build`（或 pip 安裝 `nautilus_trader`）；adapter 前綴舊命名的腳本是 legacy API。
