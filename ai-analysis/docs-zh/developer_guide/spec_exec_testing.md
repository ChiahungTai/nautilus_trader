# 執行測試 Spec（Execution Testing Spec）

> 原文：[docs/developer_guide/spec_exec_testing.md](../../../docs/developer_guide/spec_exec_testing.md) · 最後對齊 `55c0e82053` · EN blob: `9fdfb8fe9d3fe7b5b93f037ceeecb9d622ce8547`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NT 執行面 spec 測試的完整測試矩陣：以 Rust `ExecTester` strategy（Python 端經 `ExecTesterConfig` 內建暴露）對 adapter 的委託（order）執行功能逐項驗證——從市價／限價／停損與條件單（conditional order）、修改與取消、bracket、旗標，到駁回處理、生命週期與對帳（reconciliation）、選擇權，共 10 個群組、每張測試卡附前置條件、事件序列、通過準則與跳過條件，多數測試卡並附對應 Python／Rust 配置（67 張卡中 32 張未附配置區塊，與 EN 一致；TC-E74 至 TC-E78 合併為一張卡說明），頁尾並附 `ExecTesterConfig` 全參數速查表。與 [testing.md](../../../docs/developer_guide/testing.md)（測試總論）及 [spec_data_testing.md](../../../docs/developer_guide/spec_data_testing.md)（資料面 spec 測試）分工：本頁專注「委託（order）執行路徑」的 adapter 驗收，資料連通性應先由資料測試 Spec 驗證。對學習 NT 開發與測試方法論的讀者，這頁示範了 NT 如何用「可重複的測試卡＋事件序列斷言」把 adapter 行為契約化——每個 venue 差異都被迫顯式記錄在 adapter 自己的指南與能力矩陣中，而不是被測試體系默默正規化掉。

## 正文

使用這套測試矩陣，以 Rust `ExecTester` strategy 驗證 adapter 的執行功能。Python 將它作為內建 strategy 暴露，透過 `nautilus_trader.testkit.ExecTesterConfig` 配置。Rust 程式碼則從 `nautilus_testkit::testers` import。測試案例以帶前綴的 ID（如 TC-E01）識別，並按功能分組。

**每個 adapter 都必須通過與其支援能力相符的測試子集。**

> Each adapter must pass the subset of tests matching its supported capabilities.

測試由簡單（單張市價委託（market order））漸進到複雜（bracket、修改鏈、駁回處理）。通過群組 1-5 的 adapter 視為基線合規。資料連通性應先透過[資料測試 Spec](../../../docs/developer_guide/spec_data_testing.md)驗證。

adapter 專屬行為（venue 如何模擬市價委託（market order）、如何處理 TIF 選項等）記錄在 adapter 自己的指南中，而不是這裡。每份 adapter 指南都應包含一張能力矩陣，列明其支援的委託（order）型別、有效時間（time-in-force）選項、操作與旗標。

> Each adapter guide should include a capability matrix showing which order types, time-in-force options, actions, and flags it supports.

## 前置條件

執行執行測試前：

- 持有有效 API 憑證的 demo／testnet 帳戶（建議，非必要）。
- 帳戶已注入足夠保證金，對應測試金融商品（instrument）與數量。
- 目標金融商品（instrument）可用，且可經由 instrument provider 載入。
- 已設定環境變數：`{VENUE}_API_KEY`、`{VENUE}_API_SECRET`（或 sandbox 變體）。
- 若 venue 提供 demo／testnet 模式，使用為該環境建立的憑證。demo 與 production 的 API key 通常各自獨立、不可互換。用錯憑證會產生認證錯誤（如 HTTP 401）。
- 繞過風控引擎（risk engine）（`LiveRiskEngineConfig(bypass=True)`）以避免干擾。
- 啟用對帳（reconciliation）以驗證狀態一致性。

**Python node 設置**：

使用 `nautilus_trader.live.LiveNode`。需要在 node 建構前註冊 adapter client factory 時，呼叫 `LiveNode.builder(...)`。

```python
from nautilus_trader.common import Environment
from nautilus_trader.config import LiveExecutionEngineConfig
from nautilus_trader.config import LiveRiskEngineConfig
from nautilus_trader.live import LiveNode
from nautilus_trader.model import TraderId
from nautilus_trader.testkit import ExecTesterConfig

node = (
    LiveNode.builder("TESTER-001", TraderId("TESTER-001"), Environment.SANDBOX)
    .with_risk_engine_config(LiveRiskEngineConfig(bypass=True))
    .with_exec_engine_config(LiveExecutionEngineConfig(reconciliation=True))
    .add_exec_client(None, adapter_exec_client_factory, exec_client_config)
    .build()
)

tester_config = ExecTesterConfig(
    instrument_id=instrument_id,
    client_id=client_id,
    order_qty=order_qty,
)
node.add_builtin_strategy("ExecTester", tester_config)
# Register remaining components, then start or run
```

**Rust node 設置**（參考：`crates/adapters/{adapter}/examples/node_exec_tester.rs`）：

```rust
use nautilus_testkit::testers::{ExecTester, ExecTesterConfig};
use nautilus_trading::strategy::StrategyConfig;

let tester_config = ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(order_qty)
    .build()?;
let tester = ExecTester::new(tester_config);
node.add_strategy(tester)?;
node.run().await?;
```

## 時間戳尺度（timestamp scale）

Nautilus 以 Unix 奈秒（nanoseconds，`UnixNanos`）儲存 `ts_event` 與 `ts_init`。每則執行訊息都必須使用這個尺度：委託（order）事件、成交（fill）、帳戶狀態與對帳（reconciliation）回報（`OrderStatusReport`、`FillReport`、`PositionStatusReport`、`ExecutionMassStatus`）。

- 低於 `10^16` 的值不是合理的 Unix 奈秒時間戳（`10^16` ns 約為 1970-01-01 之後 116 天），通常表示 adapter 沒有轉換 venue 的時間尺度。
- 正確轉換的秒級（second-precision）venue 時間會以 `000000000` 結尾且仍然通過：那是粗精度，不是尺度錯誤。
- live 串流的 `ts_event` 應接近該 session 的掛鐘（wall-clock）時間。對帳（reconciliation）回報可能較舊，只要尺度是奈秒就仍有效。
- `ts_init` 是 Nautilus 建立物件時的本地時鐘。當 venue 時鐘較快時，可能出現小的 `ts_event` > `ts_init` 偏斜。

當收到的市場資料或委託（order）事件時間戳未通過尺度檢查時，`ExecTester` 會發出警告。回報的時間戳要在回報本身上檢視。任何執行訊息上出現尺度警告或殘留的秒、毫秒或微秒尺度，都視為失敗。

## 基本煙霧測試（smoke test）

一項隨時可跑的快速健全性（soundness）檢查，例如在修改 adapter 之後或開發迭代之間。tester 啟動時以市價委託（market order）開部位（position），掛出一張 post-only 限價買單與一張限價賣單，等待 30 秒後停止（取消未成交委託（open order）並平掉部位（position））。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.001"),
    open_position_on_start_qty=Decimal("0.001"),
    enable_limit_buys=True,
    enable_limit_sells=True,
    use_post_only=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.001"))
    .open_position_on_start_qty(dec!(0.001))
    .enable_limit_buys(true)
    .enable_limit_sells(true)
    .use_post_only(true)
    .build()?
```

**預期行為**：

1. 啟動時：市價委託（market order）成交（fill），開出部位（position）。
2. 兩張限價委託（order）掛在距最佳 bid／ask `tob_offset_ticks` 處（預設 500 ticks）。
3. strategy 閒置 30 秒。檢查日誌中的錯誤、被駁回的委託（order）或斷線。
4. 停止時：取消未成交限價委託（order），以市價委託（market order）平掉部位（position）。

**通過準則**： 日誌無錯誤、部位（position）乾淨地開立與平掉、限價委託（order）被 venue 確認（acknowledgment）。

---

以下每個群組以一張摘要表開頭，其後是詳細測試卡。測試 ID 採用留空間的編號，以便插入新測試而不需重新編號。

---

## Group 1：市價委託（market order）

測試市價委託（market order）的提交與成交（fill）。市價委託（market order）應立即執行。

| TC     | 名稱                      | 說明                                                | 跳過條件           |
| ------ | ------------------------- | --------------------------------------------------- | ------------------ |
| TC-E01 | 市價 BUY——提交與成交（fill）      | 以市價買進開多頭部位（position）。                              | 無市價委託（market order）。       |
| TC-E02 | 市價 SELL——提交與成交（fill）     | 以市價賣出開空頭部位（position）。                              | 無市價委託（market order）。       |
| TC-E03 | IOC TIF 市價委託（market order）          | 明確使用 IOC 有效時間（time-in-force）的市價委託（market order）。  | 無 IOC。           |
| TC-E04 | FOK TIF 市價委託（market order）          | 明確使用 FOK 有效時間（time-in-force）的市價委託（market order）。  | 無 FOK。           |
| TC-E05 | 報價貨幣數量市價委託（market order）      | 使用報價貨幣數量的市價委託（market order）。                        | 無 quote quantity。|
| TC-E06 | 停止時以市價委託（market order）平倉      | 停止時以市價委託（market order）平掉未平倉部位（position）。                    | 無市價委託（market order）。       |

### TC-E01：市價 BUY——提交與成交（fill）

| 欄位              | 內容                                                                                                    |
| ----------------- | ------------------------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、市場資料流動中、無未平倉部位（position）。                             |
| **操作**          | ExecTester 透過 `open_position_on_start_qty` 開多頭部位（position）。                                               |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。                            |
| **通過準則**      | 部位（position）以 side=LONG 開立、數量與配置一致、成交（fill）價在市場範圍內、`AccountState` 已更新。              |
| **跳過條件**      | adapter 不支援市價委託（market order）。                                                                |

**注意事項**：

- 部分 adapter 會把市價委託（market order）模擬成主動（aggressive）限價 IOC 委託（order）（查閱 adapter 指南）。
- 無論 venue 機制為何，從 strategy 視角看到的事件序列應完全一致。
- 成交（fill）價應落在近期的 bid／ask 價差內。
- 部分成交（fill）有效。驗證累計的成交（fill）數量與委託（order）數量一致。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

### TC-E02：市價 SELL——提交與成交（fill）

| 欄位              | 內容                                                                       |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、市場資料流動中、無未平倉部位（position）。|
| **操作**          | ExecTester 透過負值 `open_position_on_start_qty` 開空頭部位（position）。              |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 部位（position）以 side=SHORT 開立、數量與配置一致、成交（fill）價在市場範圍內。       |
| **跳過條件**      | adapter 不支援市價委託（market order）或放空。                            |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("-0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(-1, 2))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

### TC-E03：IOC TIF 市價委託（market order）

| 欄位              | 內容                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、市場資料流動中。          |
| **操作**          | 以 `open_position_time_in_force=IOC` 開部位（position）。              |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 同 TC-E01。IOC 有效時間（time-in-force）已明確設定在委託（order）上。         |
| **跳過條件**      | 不支援 IOC。                                                            |

**注意事項**：

- 部分 adapter 會把市價委託（market order）模擬成主動（aggressive）限價 IOC 委託（order）。未成交的模擬市價映射到 `OrderCanceled`，而非 `OrderRejected`。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    open_position_time_in_force=TimeInForce.IOC,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .open_position_time_in_force(TimeInForce::Ioc)
    .build()?
```

### TC-E04：FOK TIF 市價委託（market order）

| 欄位              | 內容                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、市場資料流動中。          |
| **操作**          | 以 `open_position_time_in_force=FOK` 開部位（position）。              |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 同 TC-E01。FOK 有效時間（time-in-force）已明確設定在委託（order）上。         |
| **跳過條件**      | 不支援 FOK。                                                            |

**注意事項**：

- FOK 要求全部數量可立即成交（fill），否則委託（order）被取消。
- 使用小的測試數量，讓 book 深度足以完整成交（fill）。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    open_position_time_in_force=TimeInForce.FOK,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .open_position_time_in_force(TimeInForce::Fok)
    .build()?
```

### TC-E05：報價貨幣數量市價委託（market order）

| 欄位              | 內容                                                                   |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、adapter 支援 quote quantity。|
| **操作**          | 以 `use_quote_quantity=True` 開部位（position），數量以報價貨幣計。    |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 委託（order）以報價貨幣數量提交。成交（fill）數量以基準貨幣（base currency）計。        |
| **跳過條件**      | adapter 不支援 quote quantity 委託（order）。                                   |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("100.0"),  # Quote currency amount
    open_position_on_start_qty=Decimal("100.0"),
    use_quote_quantity=True,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("100"))
    .open_position_on_start_qty(Decimal::from(100))
    .use_quote_quantity(true)
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

### TC-E06：停止時以市價委託（market order）平倉

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | 已有 TC-E01 或 TC-E02 開出的部位（position）。                          |
| **操作**          | 停止 strategy。ExecTester 以市價委託（market order）平掉部位（position）。                          |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`（平倉委託（order））。|
| **通過準則**      | 部位（position）已平，或僅剩低於精度的精確殘餘量。無未成交委託（open order）殘留。                |
| **跳過條件**      | adapter 不支援市價委託（market order）。                                |

**注意事項**：

- 本測試自然接續 TC-E01 或 TC-E02，屬同一 session 的一部分。
- `close_positions_on_stop=True` 是預設值。
- 平倉委託（order）應在部位（position）的反側。
- 當 venue 接受的數量小數位少於金融商品（instrument）精度時，設定 `close_positions_qty_precision`。tester 只平掉 venue 可成交（fill）的數量，並記錄任何精確殘餘。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    close_positions_on_stop=True,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .close_positions_on_stop(true)
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

---

## Group 2：限價委託（order）

測試限價委託（order）的提交、接受，以及跨各種有效時間（time-in-force）選項的行為。

| TC     | 名稱                  | 說明                                                            | 跳過條件 |
| ------ | --------------------- | --------------------------------------------------------------- | --------- |
| TC-E10 | 限價 BUY GTC          | 在 TOB（最佳報價層（top of book））下方掛 GTC 限價買單，驗證被接受。| 永不。    |
| TC-E11 | 限價 SELL GTC         | 在 TOB 上方掛 GTC 限價賣單，驗證被接受。                        | 永不。    |
| TC-E12 | 限價 BUY 與 SELL 成對 | 同時掛兩側，驗證兩張都被接受。                                  | 永不。    |
| TC-E13 | 限價 IOC 主動成交（fill）     | 以主動價（aggressive price）掛限價 IOC，預期成交（fill）。                                  | 無 IOC。  |
| TC-E14 | 限價 IOC 被動無成交（fill）   | 限價 IOC 掛離市價處，預期被取消。                               | 無 IOC。  |
| TC-E15 | 限價 FOK 成交（fill）         | 以主動價（aggressive price）掛限價 FOK，預期成交（fill）。                                  | 無 FOK。  |
| TC-E16 | 限價 FOK 無成交（fill）       | 限價 FOK 掛離市價處，預期被取消。                               | 無 FOK。  |
| TC-E17 | 限價 GTD             | 帶到期時間的限價委託（order），驗證被接受。                              | 無 GTD。  |
| TC-E18 | 限價 GTD 到期         | 驗證到期時的文檔化終態事件。                                    | 無 GTD。  |
| TC-E19 | 限價 DAY             | DAY TIF 限價委託（order），驗證被接受。                                  | 無 DAY。  |

### TC-E10：限價 BUY GTC——提交與接受

| 欄位              | 內容                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。            |
| **操作**          | ExecTester 在 `best_bid - tob_offset_ticks` 掛限價買單。                |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。             |
| **通過準則**      | 委託（order）以正確的價格、數量、side=BUY、TIF=GTC 掛在 venue 上。     |
| **跳過條件**      | 永不。                                                                  |

**注意事項**：

- `tob_offset_ticks`（預設 500）把委託（order）掛得離市場夠遠，避免意外成交（fill）。
- 驗證委託（order）以 `OrderStatus.ACCEPTED` 出現在 cache 中。
- 委託（order）應保持未成交，直到被明確取消。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .build()?
```

### TC-E11：限價 SELL GTC——提交與接受

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。             |
| **操作**          | ExecTester 在 `best_ask + tob_offset_ticks` 掛限價賣單。                 |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。              |
| **通過準則**      | 委託（order）以正確的價格、數量、side=SELL、TIF=GTC 掛在 venue 上。     |
| **跳過條件**      | 永不。                                                                   |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(true)
    .build()?
```

### TC-E12：限價 BUY 與 SELL 成對

| 欄位              | 內容                                                                   |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。           |
| **操作**          | ExecTester 同時掛一張限價買單與一張限價賣單。                          |
| **事件序列**      | 兩條獨立序列：各為 `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 兩張委託（order）都掛在 venue 上，買單低於 bid、賣單高於 ask。        |
| **跳過條件**      | 永不。                                                                 |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(true)
    .build()?
```

### TC-E13：限價 IOC 主動成交（fill）

| 欄位              | 內容                                                                    |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。            |
| **操作**          | 以最佳 ask 或以上（主動價（aggressive price））提交限價買 IOC。                             |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 委託（order）立即成交（fill）。部位（position）開立。                  |
| **跳過條件**      | adapter 不支援 IOC TIF。                                                |

**注意事項**：

- 本測試需要手動建立委託（order）或 adapter 專屬配置，因為 ExecTester 預設的限價委託（order）掛單（resting order）使用 GTC TIF。
- 未立即成交（fill）的 IOC 委託（order）會被 venue 取消。

### TC-E14：限價 IOC 被動——無成交（fill）

| 欄位              | 內容                                                                      |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。              |
| **操作**          | 在遠低於市價處（被動價（passive price））提交限價買 IOC。                                  |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderCanceled`。|
| **通過準則**      | 委託（order）被 venue 立即取消，無成交（fill）。                         |
| **跳過條件**      | adapter 不支援 IOC TIF。                                                  |

**注意事項**：

- venue 應取消未成交的 IOC 委託（order）。驗證 `OrderCanceled`（而非 `OrderExpired` 或 `OrderRejected`）。

### TC-E15：限價 FOK 成交（fill）

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中、book 深度充足。|
| **操作**          | 以主動價（aggressive price）提交限價買 FOK，數量在最佳報價層（top of book）深度內。          |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 委託（order）以單次成交（fill）事件完整成交（fill）。                            |
| **跳過條件**      | adapter 不支援 FOK TIF。                                                 |

**注意事項**：

- FOK 要求全部數量可成交（fill）。使用小的數量，讓 book 深度足夠。

### TC-E16：限價 FOK 無成交（fill）

| 欄位              | 內容                                                                      |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。              |
| **操作**          | 以被動價（遠低於市價）提交限價買 FOK。                                    |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderCanceled`。|
| **通過準則**      | 委託（order）被 venue 立即取消，無成交（fill）。                         |
| **跳過條件**      | adapter 不支援 FOK TIF。                                                  |

### TC-E17：限價 GTD——提交與接受

| 欄位              | 內容                                                                       |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。               |
| **操作**          | 掛限價買單並設定 `order_expire_time_delta_mins`（如 60 分鐘）。            |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。                |
| **通過準則**      | 委託（order）以 GTD TIF 與正確的到期時間戳被接受。                        |
| **跳過條件**      | adapter 不支援 GTD TIF。                                                   |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    order_expire_time_delta_mins=60,
    enable_limit_buys=True,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .order_expire_time_delta_mins(60)
    .build()?
```

### TC-E18：限價 GTD 到期

| 欄位              | 內容                                                                      |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有 TC-E17 的未成交 GTD 限價委託（order），使用 venue 支援的最短到期時間。       |
| **操作**          | 等待 GTD 到期時間經過。                                                   |
| **事件序列**      | 預設為 `OrderExpired`，或 adapter 文檔記錄的終態事件。                    |
| **通過準則**      | 委託（order）在 venue 到期時達到 adapter 文檔記錄的終態。                 |
| **跳過條件**      | adapter 不支援 GTD TIF。                                                  |

**注意事項**：

- 使用 venue 接受的最短到期時間。不要假設一、兩分鐘有效。
- 部分 venue 把 GTD 到期回報為取消。保留並驗證 adapter 文檔記錄的映射，而不是把每個 venue 正規化成 `OrderExpired`。

> Some venues report GTD expiry as a cancel. Preserve and verify the documented adapter mapping instead of normalizing every venue to `OrderExpired`.

### TC-E19：限價 DAY——提交與接受

| 欄位              | 內容                                                                       |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、市場處於交易時段。          |
| **操作**          | 提交 DAY TIF 限價買單。                                                    |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。                |
| **通過準則**      | 委託（order）以 DAY TIF 被接受。將在交易日結束時自動取消。                |
| **跳過條件**      | adapter 不支援 DAY TIF。                                                   |

**注意事項**：

- DAY 委託（order）在 24/7 加密 venue 與傳統市場上的行為可能不同。
- （如適用）驗證在交易時段外提交的行為。

---

## Group 3：停損與條件單（conditional order）

測試停損（stop）與條件單（conditional order）型別。這些委託（order）會掛在 venue 上，直到觸發條件滿足。支援 venue 原生條件單（conditional order）的 adapter，還應驗證未成交的觸發單會出現在重啟對帳（reconciliation）中，而不只出現在一般的未成交委託（open order）端點。

| TC     | 名稱                  | 說明                                           | 跳過條件              |
| ------ | --------------------- | ---------------------------------------------- | --------------------- |
| TC-E20 | StopMarket BUY        | 在 ask 上方掛停損買單，驗證被接受。            | 無 `STOP_MARKET`。    |
| TC-E21 | StopMarket SELL       | 在 bid 下方掛停損賣單，驗證被接受。            | 無 `STOP_MARKET`。    |
| TC-E22 | StopLimit BUY         | 帶觸發價＋限價的停損限價買單。                 | 無 `STOP_LIMIT`。     |
| TC-E23 | StopLimit SELL        | 帶觸發價＋限價的停損限價賣單。                 | 無 `STOP_LIMIT`。     |
| TC-E24 | MarketIfTouched BUY   | MIT 買單掛在 bid 下方。                        | 無 `MIT`。            |
| TC-E25 | MarketIfTouched SELL  | MIT 賣單掛在 ask 上方。                        | 無 `MIT`。            |
| TC-E26 | LimitIfTouched BUY    | LIT 買單帶觸發價＋限價。                       | 無 `LIT`。            |
| TC-E27 | LimitIfTouched SELL   | LIT 賣單帶觸發價＋限價。                       | 無 `LIT`。            |

### TC-E20：StopMarket BUY

| 欄位              | 內容                                                       |
| ----------------- | ---------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | ExecTester 在當前 ask 上方掛 StopMarket 買單。             |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 停損單（stop order）以正確的觸發價與 side=BUY 被 venue 接受。            |
| **跳過條件**      | adapter 不支援 `StopMarket` 委託（order）。                |

**注意事項**：

- 觸發價應高於當前 ask `stop_offset_ticks`。
- 委託（order）不應立即觸發（觸發價高於市價）。
- 對觸發簽章長效的 venue，驗證觸發單簽章到期使用 venue 的觸發單時間窗，而不是一般委託（order）的到期時間。
- 驗證觸發與成交（fill）需要市場移動，測試期間未必發生。
- 接受之後，重啟或強制對帳（reconciliation）。當 venue 把觸發單放在獨立端點時，檢查未成交委託（open order）回報，確認該委託（order）仍出現在其中。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
    enable_stop_buys=True,
    enable_stop_sells=False,
    stop_order_type=OrderType.STOP_MARKET,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .enable_stop_buys(true)
    .enable_stop_sells(false)
    .stop_order_type(OrderType::StopMarket)
    .build()?
```

### TC-E21：StopMarket SELL

| 欄位              | 內容                                                       |
| ----------------- | ---------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | ExecTester 在當前 bid 下方掛 StopMarket 賣單。             |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 停損單（stop order）以正確的觸發價與 side=SELL 被 venue 接受。           |
| **跳過條件**      | adapter 不支援 `StopMarket` 委託（order）。                |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
    enable_stop_buys=False,
    enable_stop_sells=True,
    stop_order_type=OrderType.STOP_MARKET,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .enable_stop_buys(false)
    .enable_stop_sells(true)
    .stop_order_type(OrderType::StopMarket)
    .build()?
```

### TC-E22：StopLimit BUY

| 欄位              | 內容                                                            |
| ----------------- | ----------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。    |
| **操作**          | ExecTester 掛 StopLimit 買單，觸發價在 ask 上方並帶限價偏移。   |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。     |
| **通過準則**      | 停損限價委託（stop-limit order）以正確的觸發價、限價與 side=BUY 被接受。              |
| **跳過條件**      | adapter 不支援 `StopLimit` 委託（order）。                      |

**注意事項**：

- 需設定 `stop_limit_offset_ticks`，作為限價相對觸發價的偏移。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
    enable_stop_buys=True,
    enable_stop_sells=False,
    stop_order_type=OrderType.STOP_LIMIT,
    stop_limit_offset_ticks=50,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .enable_stop_buys(true)
    .enable_stop_sells(false)
    .stop_order_type(OrderType::StopLimit)
    .stop_limit_offset_ticks(50)
    .build()?
```

### TC-E23：StopLimit SELL

| 欄位              | 內容                                                            |
| ----------------- | ----------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。    |
| **操作**          | ExecTester 掛 StopLimit 賣單，觸發價在 bid 下方。               |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。     |
| **通過準則**      | 停損限價委託（stop-limit order）以正確的觸發價、限價與 side=SELL 被接受。             |
| **跳過條件**      | adapter 不支援 `StopLimit` 委託（order）。                      |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=False,
    enable_stop_buys=False,
    enable_stop_sells=True,
    stop_order_type=OrderType.STOP_LIMIT,
    stop_limit_offset_ticks=50,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .enable_stop_buys(false)
    .enable_stop_sells(true)
    .stop_order_type(OrderType::StopLimit)
    .stop_limit_offset_ticks(50)
    .build()?
```

### TC-E24：MarketIfTouched BUY

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | 掛 MIT 買單，觸發價低於當前 bid（回檔買進）。               |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。 |
| **通過準則**      | MIT 委託（order）以正確的觸發價被 venue 接受。              |
| **跳過條件**      | adapter 不支援 `MarketIfTouched` 委託（order）。            |

### TC-E25：MarketIfTouched SELL

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | 掛 MIT 賣單，觸發價高於當前 ask（反彈賣出）。               |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。 |
| **通過準則**      | MIT 委託（order）以正確的觸發價被 venue 接受。              |
| **跳過條件**      | adapter 不支援 `MarketIfTouched` 委託（order）。            |

### TC-E26：LimitIfTouched BUY

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | 掛 LIT 買單，觸發價低於 bid 並帶限價偏移。                   |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。 |
| **通過準則**      | LIT 委託（order）以正確的觸發價與限價被接受。               |
| **跳過條件**      | adapter 不支援 `LimitIfTouched` 委託（order）。             |

### TC-E27：LimitIfTouched SELL

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。|
| **操作**          | 掛 LIT 賣單，觸發價高於 ask 並帶限價偏移。                   |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。 |
| **通過準則**      | LIT 委託（order）以正確的觸發價與限價被接受。               |
| **跳過條件**      | adapter 不支援 `LimitIfTouched` 委託（order）。             |

---

## Group 4：委託（order）修改

測試委託（order）修改（amend）與取消重送（cancel-replace）工作流。

| TC     | 名稱                    | 說明                                               | 跳過條件               |
| ------ | ----------------------- | -------------------------------------------------- | ---------------------- |
| TC-E30 | 修改限價 BUY 價格       | 把未成交限價買單改到新價格。                       | 無修改支援。           |
| TC-E31 | 修改限價 SELL 價格      | 把未成交限價賣單改到新價格。                       | 無修改支援。           |
| TC-E32 | 取消重送（cancel-replace）限價 BUY        | 取消並以新價格重新提交限價買單。                   | 永不。                 |
| TC-E33 | 取消重送（cancel-replace）限價 SELL       | 取消並以新價格重新提交限價賣單。                   | 永不。                 |
| TC-E34 | 修改停損觸發價          | 修改停損單（stop order）的觸發價。                               | 無修改或無停損單（stop order）。     |
| TC-E35 | 取消重送（cancel-replace）停損單（stop order）          | 取消並以新觸發價重新提交停損單（stop order）。                   | 無停損單（stop order）。             |
| TC-E36 | 修改被駁回（rejected）  | 在不支援修改的 adapter 上嘗試修改。               | adapter 支援修改。     |

`trigger_limit_order_maintenance_once=True` 要求限價修改與取消重送（cancel-replace）兩種模式恰好啟用其一，且至少啟用一側限價。它與 bracket 進場、`test_modify_rejected` 以及雙側批次限價提交不相容。配置驗證會拒絕這些組合。

### TC-E30：修改限價 BUY 價格

| 欄位              | 內容                                                                    |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | 已有 TC-E10 的未成交 GTC 限價買單。                                      |
| **操作**          | ExecTester 把未成交限價買單改到新價格。                       |
| **事件序列**      | `OrderPendingUpdate` -> `OrderUpdated`。                                 |
| **通過準則**      | `OrderUpdated` 事件帶新價格被記錄。委託（order）脫離 `PendingUpdate`。   |
| **跳過條件**      | adapter 不支援委託（order）修改。                                                 |

**注意事項**：

- `trigger_limit_order_maintenance_once=True` 會在第一次 `OrderAccepted` 後直接把委託（order）改到另一個有效價，優先選擇更被動一檔的價格。book 安靜不會使結果變成結論不明（inconclusive）。
- 一次性（one-shot）工作流啟動後，會停止該側後續的限價維護。因此 tester 不會立即把委託（order）改回 TOB 目標。
- 沒有該旗標時，修改要等待委託（order）價格偏離目標 TOB 偏移。無市場移動且無 `OrderUpdated` 屬結論不明（inconclusive），不是失敗。
- 驗證 `OrderUpdated` 日誌顯示預期價格。若在強制或偏離觸發的修改之後事件始終未到，委託（order）會停留在 `PendingUpdate`，tester 停止修改它。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    modify_orders_to_maintain_tob_offset=True,
    trigger_limit_order_maintenance_once=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .modify_orders_to_maintain_tob_offset(true)
    .trigger_limit_order_maintenance_once(true)
    .build()?
```

### TC-E31：修改限價 SELL 價格

| 欄位              | 內容                                                                   |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | 已有 TC-E11 的未成交 GTC 限價賣單。                                     |
| **操作**          | ExecTester 把未成交限價賣單改到新價格。                         |
| **事件序列**      | `OrderPendingUpdate` -> `OrderUpdated`。                                |
| **通過準則**      | `OrderUpdated` 事件帶新價格被記錄。委託（order）脫離 `PendingUpdate`。  |
| **跳過條件**      | adapter 不支援委託（order）修改。                                                |

**注意事項**：

- 同 TC-E30 的一次性（one-shot）觸發與安靜 book 指引。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=True,
    modify_orders_to_maintain_tob_offset=True,
    trigger_limit_order_maintenance_once=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(true)
    .modify_orders_to_maintain_tob_offset(true)
    .trigger_limit_order_maintenance_once(true)
    .build()?
```

### TC-E32：取消重送（cancel-replace）限價 BUY

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有未成交 GTC 限價買單。                                                 |
| **操作**          | ExecTester 取消限價買單並以新價格重新提交。                              |
| **事件序列**      | `OrderPendingCancel` -> `OrderCanceled` -> `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 原委託（order）被取消、新委託（order）以更新後的價格被接受。                       |
| **跳過條件**      | 永不（取消重送（cancel-replace）永遠可用）。                                                |

**注意事項**：

- 這是 adapter 不支援原生修改時的通用替代方案。
- cache 中有兩張不同的委託（order）：被取消的原單與新的重送單。
- `trigger_limit_order_maintenance_once=True` 會在第一次 `OrderAccepted` 後直接請求一次取消，且只在 `OrderCanceled` 之後提交重送單。
- 沒有一次觸發時，取消重送（cancel-replace）要等待 TOB 偏離。無市場移動且無重送單屬結論不明（inconclusive），不是失敗。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    cancel_replace_orders_to_maintain_tob_offset=True,
    trigger_limit_order_maintenance_once=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .cancel_replace_orders_to_maintain_tob_offset(true)
    .trigger_limit_order_maintenance_once(true)
    .build()?
```

### TC-E33：取消重送（cancel-replace）限價 SELL

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有未成交 GTC 限價賣單。                                                 |
| **操作**          | ExecTester 取消限價賣單並以新價格重新提交。                               |
| **事件序列**      | `OrderPendingCancel` -> `OrderCanceled` -> `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 原委託（order）被取消、新委託（order）以更新後的價格被接受。                       |
| **跳過條件**      | 永不。                                                                    |

**注意事項**：

- 同 TC-E32 的一次性（one-shot）觸發與安靜 book 指引。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=False,
    enable_limit_sells=True,
    cancel_replace_orders_to_maintain_tob_offset=True,
    trigger_limit_order_maintenance_once=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(false)
    .enable_limit_sells(true)
    .cancel_replace_orders_to_maintain_tob_offset(true)
    .trigger_limit_order_maintenance_once(true)
    .build()?
```

### TC-E34：修改停損觸發價

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有 TC-E20 或 TC-E22 的未成交停損單（stop order）。                                   |
| **操作**          | 市場移動時，ExecTester 修改停損觸發價（`modify_stop_orders_to_maintain_offset=True`）。|
| **事件序列**      | `OrderPendingUpdate` -> `OrderUpdated`。                                 |
| **通過準則**      | `OrderUpdated` 事件帶新觸發價被記錄。委託（order）脫離 `PendingUpdate`。 |
| **跳過條件**      | adapter 不支援原生停損修改，或不支援停損單（stop order）。                             |

**注意事項**：

- 部分 venue 允許限價委託（order）修改、但拒絕觸發單重送。對這類 adapter，跳過 TC-E34 並改跑 TC-E35。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_stop_buys=True,
    modify_stop_orders_to_maintain_offset=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_stop_buys(true)
    .modify_stop_orders_to_maintain_offset(true)
    .build()?
```

### TC-E35：取消重送（cancel-replace）停損單（stop order）

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有未成交停損單（stop order）。                                                       |
| **操作**          | ExecTester 取消停損單（stop order）並以新觸發價重新提交。                               |
| **事件序列**      | `OrderPendingCancel` -> `OrderCanceled` -> `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 原停損單（stop order）被取消、新停損單（stop order）以更新後的觸發價被接受。                          |
| **跳過條件**      | 不支援停損單（stop order）。                                                           |

**注意事項**：

- 這是不支援原生觸發單重送的 venue 的必經路徑。
- 新停損單（stop order）被接受後，重啟或強制對帳（reconciliation），驗證只剩恰好一張現行觸發單。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_stop_buys=True,
    cancel_replace_stop_orders_to_maintain_offset=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_stop_buys(true)
    .cancel_replace_stop_orders_to_maintain_offset(true)
    .build()?
```

### TC-E36：修改被駁回（rejected）

| 欄位              | 內容                                                                  |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | 已有未成交限價委託（order），adapter 不支援修改。                     |
| **操作**          | 嘗試修改該委託（以程式方式，而非透過 ExecTester 自動維護）。          |
| **事件序列**      | `OrderModifyRejected`。                                                |
| **通過準則**      | 修改嘗試產生帶原因的 `OrderModifyRejected` 事件。原委託（order）保持不變。     |
| **跳過條件**      | adapter 支援委託（order）修改。                                                 |

**注意事項**：

- 本測試對象是 adapter 的駁回（rejected）路徑，不是 ExecTester 的取消重送（cancel-replace）邏輯。
- 駁回原因應表明不支援修改。

---

## Group 5：委託（order）取消

測試委託（order）取消工作流。

| TC     | 名稱                    | 說明                                                 | 跳過條件         |
| ------ | ----------------------- | ---------------------------------------------------- | ---------------- |
| TC-E40 | 取消單張限價委託（order）        | 取消一張未成交限價委託（order）。                             | 永不。           |
| TC-E41 | 停止時取消全部          | strategy 停止時取消所有未成交委託（open order）（預設）。          | 永不。           |
| TC-E42 | 停止時逐張取消          | 停止時逐張取消委託（order）。                                 | 永不。           |
| TC-E43 | 停止時批次取消          | 停止時透過批次 API 取消委託（order）。                        | 無批次取消。     |
| TC-E44 | 取消已取消的委託（order）        | 驗證文檔化的駁回結果或冪等結果。                     | 永不。           |

### TC-E40：取消單張限價委託（order）

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------|
| **前置條件**      | 已有 TC-E10 或 TC-E11 的未成交 GTC 限價委託（order）。               |
| **操作**          | 停止 strategy。ExecTester 取消未成交限價委託（order）。              |
| **事件序列**      | `OrderPendingCancel` -> `OrderCanceled`。                   |
| **通過準則**      | 委託（order）狀態轉為 CANCELED。無未成交委託（open order）殘留。                   |
| **跳過條件**      | 永不。                                                      |

**注意事項**：

- `cancel_orders_on_stop=True`（預設）會在 strategy 停止時觸發取消。
- 驗證 `OrderCanceled` 事件包含正確的 `venue_order_id`。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    cancel_orders_on_stop=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .cancel_orders_on_stop(true)
    .build()?
```

### TC-E41：停止時取消全部

| 欄位              | 內容                                                         |
| ----------------- | -------------------------------------------------------------|
| **前置條件**      | 多張未成交委託（open order）（TC-E12 的限價買單＋限價賣單）。              |
| **操作**          | 以 `cancel_orders_on_stop=True`（預設）停止 strategy。       |
| **事件序列**      | 每張委託（order）：`OrderPendingCancel` -> `OrderCanceled`。          |
| **通過準則**      | 所有未成交委託（open order）被取消。無未成交委託殘留。            |
| **跳過條件**      | 永不。                                                       |

**注意事項**：

- 預設的停止流程使用 `cancel_all`。部分 venue 把它實作成帳戶級（account-wide）範圍。在與其他未成交委託（open order）並存的環境下跑之前，先確認 adapter 的 `CancelAllOrders` 範圍。需要隔離時，使用 `use_individual_cancels_on_stop` 或 `use_batch_cancel_on_stop`。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=True,
    cancel_orders_on_stop=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(true)
    .cancel_orders_on_stop(true)
    .build()?
```

### TC-E42：停止時逐張取消

| 欄位              | 內容                                                         |
| ----------------- | -------------------------------------------------------------|
| **前置條件**      | 多張未成交委託（open order）。                                             |
| **操作**          | 以 `use_individual_cancels_on_stop=True` 停止。              |
| **事件序列**      | 每張委託（order）各自 `OrderPendingCancel` -> `OrderCanceled`。       |
| **通過準則**      | 每張委託（order）被逐一取消。全部達到 CANCELED 狀態。        |
| **跳過條件**      | 永不。                                                       |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=True,
    use_individual_cancels_on_stop=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(true)
    .use_individual_cancels_on_stop(true)
    .build()?
```

### TC-E43：停止時批次取消

| 欄位              | 內容                                                            |
| ----------------- | ----------------------------------------------------------------|
| **前置條件**      | 多張未成交委託（open order），adapter 支援批次取消。                          |
| **操作**          | 以 `use_batch_cancel_on_stop=True` 停止。                       |
| **事件序列**      | 所有委託（order）批次 `OrderPendingCancel` -> `OrderCanceled`。          |
| **通過準則**      | 所有委託（order）經單次批次請求取消。全部達到 CANCELED 狀態。   |
| **跳過條件**      | adapter 不支援批次取消。                                        |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=True,
    use_batch_cancel_on_stop=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(true)
    .use_batch_cancel_on_stop(true)
    .build()?
```

### TC-E44：取消已取消的委託（order）

| 欄位              | 內容                                                                    |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | 一張先前已取消的委託（來自 TC-E40）。                                   |
| **操作**          | 再次嘗試取消同一張委託（order）。                                                |
| **事件序列**      | 預設為 `OrderCancelRejected`，文檔化為冪等結果時則無新事件。            |
| **通過準則**      | 結果符合 adapter 合約，且不重複出現終態事件。                           |
| **跳過條件**      | 永不。                                                                  |

**注意事項**：

- 預設合約測試 adapter 對無效取消請求的錯誤處理。駁回（rejected）原因應表明委託（order）不處於可取消狀態。
- `Strategy.cancel_order` 與 order manager 會丟棄對本地已終態委託（order）的取消，因此 TC-E40 之後 `ExecTester` 無法再觸達 adapter。第二次從未離開行程（process）的 `cancel_order` 屬結論不明（inconclusive）。
- venue 可能把已終態的取消視為冪等（idempotent）。將該處置記錄進文檔，改用會在委託（order）進入終態後、以 venue order ID 提交 `CancelOrder` 的 adapter 專屬測試。

> A venue may treat an already-terminal cancel as idempotent. Document that disposition and use an adapter-focused test that submits `CancelOrder` with the venue order ID after the order is terminal.

---

## Group 6：bracket 委託（bracket order）

測試 bracket 委託（bracket order）提交（進場＋停利（take-profit）＋停損（stop-loss））。

| TC     | 名稱                        | 說明                                                 | 跳過條件           |
| ------ | --------------------------- | ---------------------------------------------------- | ------------------ |
| TC-E50 | Bracket BUY                 | 進場限價買＋TP 限價賣＋SL 停損賣。                   | 無 bracket 支援。  |
| TC-E51 | Bracket SELL                | 進場限價賣＋TP 限價買＋SL 停損買。                   | 無 bracket 支援。  |
| TC-E52 | Bracket 進場成交（fill）啟動 TP/SL  | 驗證進場成交（fill）後 TP/SL 變為活躍。                     | 無 bracket 支援。  |
| TC-E53 | post-only 進場的 bracket    | 進場委託（order）使用 post-only 旗標。                       | 無 bracket 或 PO。 |

### TC-E50：Bracket BUY

| 欄位              | 內容                                                                       |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。               |
| **操作**          | ExecTester 提交 bracket 委託（bracket order）：限價買進場＋停利賣＋停損賣。|
| **事件序列**      | 進場：`OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。TP 與 SL：`OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。|
| **通過準則**      | 三張委託（order）建立並被接受：進場低於 bid、TP 高於 ask、SL 低於進場價。  |
| **跳過條件**      | adapter 不支援 bracket 委託（bracket order）。                             |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_brackets=True,
    bracket_entry_order_type=OrderType.LIMIT,
    bracket_offset_ticks=500,
    enable_limit_buys=True,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_brackets(true)
    .bracket_entry_order_type(OrderType::Limit)
    .bracket_offset_ticks(500)
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .build()?
```

### TC-E51：Bracket SELL

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。             |
| **操作**          | ExecTester 提交 bracket：限價賣進場＋TP 買＋SL 買。                      |
| **事件序列**      | 同 TC-E50 的模式，但為賣側。                                             |
| **通過準則**      | 三張委託（order）在賣側建立並被接受。                                    |
| **跳過條件**      | adapter 不支援 bracket 委託（bracket order）。                           |

### TC-E52：Bracket 進場成交（fill）啟動 TP/SL

| 欄位              | 內容                                                              |
| ----------------- | ------------------------------------------------------------------ |
| **前置條件**      | TC-E50 的 bracket 委託（order），且進場委託（order）已成交（fill）。                        |
| **操作**          | 進場委託（order）成交（fill）。驗證連動的 TP 與 SL 委託（order）被啟動。                    |
| **事件序列**      | 進場：`OrderFilled`。TP 與 SL 從連動（contingent）轉為活躍。      |
| **通過準則**      | 進場成交（fill）後，TP 與 SL 委託（order）在 venue 上生效。       |
| **跳過條件**      | adapter 不支援 bracket 委託（bracket order）。                    |

**注意事項**：

- 這需要進場委託（order）實際成交（fill），可能需要主動定價。
- TP/SL 啟動機制依 venue 而異（部分立即啟動，部分是 OCA 群組）。

### TC-E53：post-only 進場的 bracket

| 欄位              | 內容                                                                    |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 支援 bracket 與 post-only。                                     |
| **操作**          | 以 `use_post_only=True` 提交 bracket（套用於進場與 TP）。               |
| **事件序列**      | 同 TC-E50，進場帶 post-only 旗標。                                      |
| **通過準則**      | 進場與 TP 委託（order）以 post-only（maker）被接受。SL 不是 post-only。 |
| **跳過條件**      | 無 bracket 支援或無 post-only 支援。                                    |

---

## Group 7：委託（order）旗標

測試委託（order）層級旗標與特殊參數。

| TC     | 名稱               | 說明                                                | 跳過條件           |
| ------ | ------------------ | --------------------------------------------------- | ------------------ |
| TC-E60 | PostOnly 被接受    | post-only 限價單掛在離 TOB 處。                     | 無 post-only。     |
| TC-E61 | 平倉用 ReduceOnly  | 以 reduce-only 旗標平掉部位（position）。                      | 無 reduce-only。   |
| TC-E62 | 顯示量（display quantity） | 冰山單（iceberg），可見量小於總量。        | 無顯示量（display quantity）。         |
| TC-E63 | 自訂委託（order）參數       | 透過 `order_params` 傳遞 adapter 專屬參數。         | 不適用。           |

### TC-E60：PostOnly 被接受

| 欄位              | 內容                                                          |
| ----------------- | ---------------------------------------------------------------|
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。   |
| **操作**          | ExecTester 以 `use_post_only=True` 在被動價（passive price）掛限價買單。        |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。    |
| **通過準則**      | 委託（order）以 maker 委託（order）被接受。post-only 旗標被 venue 確認（acknowledgment）。|
| **跳過條件**      | adapter 不支援 post-only 旗標。                                |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    use_post_only=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .use_post_only(true)
    .build()?
```

### TC-E61：平倉用 ReduceOnly

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | 已有部位（position）（來自 TC-E01）。                                    |
| **操作**          | 以 `reduce_only_on_stop=True` 停止 strategy。平倉委託（order）使用 reduce-only 旗標。|
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`（帶 reduce-only）。|
| **通過準則**      | 平倉委託（order）帶 reduce-only 旗標。部位（position）完全平掉。         |
| **跳過條件**      | adapter 不支援 reduce-only 旗標。                                        |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    reduce_only_on_stop=True,
    close_positions_on_stop=True,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .reduce_only_on_stop(true)
    .close_positions_on_stop(true)
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

### TC-E62：顯示量（display quantity）（冰山單）

| 欄位              | 內容                                                              |
| ----------------- | ------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、adapter 支援顯示量（display quantity）。          |
| **操作**          | 掛限價委託（order），`order_display_qty` < `order_qty`。           |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。        |
| **通過準則**      | 委託（order）以顯示量（display quantity）設定被接受。book 上只看得到顯示量（display quantity）。                   |
| **跳過條件**      | adapter 不支援顯示量（display quantity）／冰山單（iceberg）。                          |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("1.0"),
    order_display_qty=Quantity.from_str("0.1"),
    enable_limit_buys=True,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("1.0"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .order_display_qty(Quantity::from("0.1"))
    .build()?
```

### TC-E63：自訂委託（order）參數

| 欄位              | 內容                                                                  |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、adapter 接受額外參數。                                |
| **操作**          | 以 `order_params` dict 攜帶 adapter 專屬參數下單。                    |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。           |
| **通過準則**      | 委託（order）被接受。adapter 專屬參數透傳到 venue。                   |
| **跳過條件**      | 不適用（adapter 專屬）。                                              |

**注意事項**：

- `order_params` dict 對 ExecTester 是不透明的，直接透傳給 adapter。
- 支援的參數請查閱 adapter 指南。

---

## Group 8：駁回（rejected）處理

測試 adapter 是否正確處理並回報委託（order）駁回。

| TC     | 名稱                   | 說明                                                 | 跳過條件         |
| ------ | ---------------------- | ---------------------------------------------------- | ---------------- |
| TC-E70 | PostOnly 駁回          | 會穿越價差的 post-only 委託（order）。                        | 無 post-only。   |
| TC-E71 | ReduceOnly 駁回        | 無部位（position）可減的 reduce-only 委託（order）。                      | 無 reduce-only。 |
| TC-E72 | 不支援的委託（order）型別       | 提交 adapter 不支援的委託（order）型別。                      | 永不。           |
| TC-E73 | 不支援的 TIF           | 提交不支援的有效時間（time-in-force）。              | 永不。           |
| TC-E74 | 提交結果不明失敗       | 提交時的傳輸、逾時或發送失敗。                       | 無 mock 路徑。   |
| TC-E75 | 取消結果不明失敗       | 取消時的傳輸、逾時或發送失敗。                       | 無取消。         |
| TC-E76 | 修改結果不明失敗       | 修改時的傳輸、逾時或發送失敗。                       | 無修改。         |
| TC-E77 | 批次結果不明失敗       | 整批失敗且無逐筆結果。                               | 無批次。         |
| TC-E78 | 批次逐筆駁回           | 批次回應含明確的逐筆駁回。                           | 無批次。         |

TC-E74 至 TC-E78 在下方合併說明，因為它們通常需要 mock 的 HTTP 或 WebSocket 邊界，而不是 live venue。

### 結果不明的失敗

這些案例證明：當 venue 結果未知時，adapter 的請求失敗不得變成終態駁回（rejected）事件。通過準則同時為本地準備失敗（local prepare failure）定義了例外：命令必須已知未被送出，且失敗必須可歸因於單一取消或修改命令；兩個條件都成立時，adapter 才可以發出對應的駁回事件。

> These cases prove that adapter request failures do not turn into terminal rejection events when the venue outcome is unknown.

**通過準則**：

- 傳輸錯誤、逾時、WebSocket 發送失敗、重試耗盡或回應解析失敗造成的提交失敗，不得發出 `OrderRejected`。
- 傳輸錯誤、逾時、WebSocket 發送失敗、重試耗盡或整體請求伺服器失敗造成的取消失敗，不得發出 `OrderCancelRejected`。
- 傳輸錯誤、逾時、WebSocket 發送失敗、重試耗盡或整體請求伺服器失敗造成的修改失敗，不得發出 `OrderModifyRejected`。
- 能證明命令無法送出的本地取消準備失敗，在 adapter 可將失敗歸因於單一取消命令時，可以發出 `OrderCancelRejected`。
- 能證明命令無法送出的本地修改準備失敗，在 adapter 可將失敗歸因於單一修改命令時，可以發出 `OrderModifyRejected`。
- venue 未回傳逐筆結果的整批請求失敗，不得對每張委託（order）各發出一次駁回。
- venue 明確的逐筆駁回仍須發出對應的駁回事件並附上 venue 原因。

委託（order）維持在適當的在途（inflight）狀態，直到 venue 更新、查詢結果或對帳（reconciliation）輪次解決它。

> The order remains in the appropriate in-flight state until a venue update, query result, or reconciliation pass resolves it.

### TC-E70：PostOnly 駁回（rejected）

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、quote 流動中。             |
| **操作**          | ExecTester 把 post-only 委託（order）掛在 book 錯誤側（`test_reject_post_only=True`），使其穿越價差。|
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderRejected`。               |
| **通過準則**      | venue 駁回委託（order）。`OrderRejected.due_post_only=true`。原因指名 post-only 違規。|
| **跳過條件**      | adapter 不支援 post-only 旗標。                                          |

**注意事項**：

- ExecTester 的 `test_reject_post_only` 模式刻意把委託（order）定價成會穿越價差。
- 部分 venue 可能部分成交（fill）而非駁回。行為依 venue 而異。
- 對 post-only 穿越被駁回而發出 `OrderRejected` 的 adapter，應設定 `due_post_only=true`，讓 strategy 能將其與其他 venue 駁回區分。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    use_post_only=True,
    test_reject_post_only=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .enable_limit_buys(true)
    .enable_limit_sells(false)
    .use_post_only(true)
    .test_reject_post_only(true)
    .build()?
```

### TC-E71：ReduceOnly 駁回（rejected）

| 欄位              | 內容                                                                       |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、該金融商品（instrument）無未平倉部位（position）。                     |
| **操作**          | 在無部位（position）可減時，ExecTester 透過 `test_reject_reduce_only=True` 與 `open_position_on_start_qty` 以 `reduce_only=True` 提交市價開倉委託（order）。|
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderRejected`。                 |
| **通過準則**      | 委託（order）被駁回。`OrderRejected` 事件原因表明 reduce-only 違規。       |
| **跳過條件**      | adapter 不支援 reduce-only 旗標。                                          |

**注意事項**：

- `test_reject_reduce_only` 旗標只作用於經 `open_position_on_start_qty` 提交的開倉市價委託（market order）。
- 跑本測試前，驗證該金融商品（instrument）沒有既有部位（position）。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
    test_reject_reduce_only=True,
    enable_limit_buys=False,
    enable_limit_sells=False,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .test_reject_reduce_only(true)
    .enable_limit_buys(false)
    .enable_limit_sells(false)
    .build()?
```

### TC-E72：不支援的委託（order）型別

| 欄位              | 內容                                                                |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、委託（order）型別不在 adapter 支援集內。                     |
| **操作**          | 提交一種 adapter 不支援的委託（order）型別。                                 |
| **事件序列**      | `OrderDenied`（adapter 在提交前拒絕（denied））。                   |
| **通過準則**      | 委託（order）在到達 venue 前被拒絕。`OrderDenied` 事件附帶原因。             |
| **跳過條件**      | 永不（每個 adapter 都有不支援的委託（order）型別可測）。                     |

**注意事項**：

- `OrderDenied` 發生在 adapter 層、委託（order）到達 venue 之前。
- 這與跟隨 venue 駁回的常規 `OrderRejected` 路徑不同；對帳（reconciliation）也可以合成 `OrderRejected`。見[終態對帳（reconciliation）來源](../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)。
- 透過配置一種 adapter 不支援的停損單（stop order）型別來測試。

### TC-E73：不支援的 TIF

| 欄位              | 內容                                                                |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、TIF 不在 adapter 支援集內。                         |
| **操作**          | 以 adapter 不支援的有效時間（time-in-force）提交委託（order）。     |
| **事件序列**      | `OrderDenied`（adapter 在提交前拒絕（denied））。                   |
| **通過準則**      | 委託（order）在到達 venue 前被拒絕。`OrderDenied` 事件附帶原因。             |
| **跳過條件**      | 永不（每個 adapter 都有不支援的 TIF 選項可測）。                    |

**注意事項**：

- 類似 TC-E72，但對象是有效時間（time-in-force）選項。
- 以 adapter 未映射的 Nautilus enum TIF 值測試。

---

## Group 9：生命週期與對帳（reconciliation）

測試 strategy 生命週期行為，以及啟動、停止與回報失敗時的執行狀態恢復。

TC-E88 與 TC-E89 以離線方式跑：作為確定性的 adapter 單元或整合測試，而不是透過 `ExecTester` 對 venue 跑。

| TC     | 名稱                        | 說明                                                     | 跳過條件                          |
| ------ | --------------------------- | -------------------------------------------------------- | ---------------------------------- |
| TC-E80 | 啟動時開部位（position）                | strategy 一啟動就開部位（position）。                                | 無市價委託（market order）。                      |
| TC-E81 | 停止時取消委託（order）              | strategy 停止時取消所有未成交委託（open order）。                      | 永不。                            |
| TC-E82 | 停止時平部位（position）                | strategy 停止時平掉未平倉部位（position）。                          | 無市價委託（market order）。                      |
| TC-E83 | 停止時退訂                  | strategy 停止時從資料饋送退訂。                          | 無退訂支援。                      |
| TC-E84 | 對帳（reconciliation）未成交委託（open order）              | 對帳（reconciliation）先前 session 留在 venue 的未成交委託。               | 永不。                            |
| TC-E85 | 對帳（reconciliation）已成交（fill）委託（order）              | 對帳（reconciliation）先前 session 的已成交（fill）委託（order）。                          | 永不。                            |
| TC-E86 | 對帳（reconciliation）多頭部位（position）                | 對帳（reconciliation）既有的未平多頭部位（position）。                                 | 永不。                            |
| TC-E87 | 對帳（reconciliation）空頭部位（position）                | 對帳（reconciliation）既有的未平空頭部位（position）。                                 | 永不。                            |
| TC-E88 | 對帳（reconciliation）手續費失敗              | 必要的成交（fill）手續費無法表示。                               | 無成交（fill）手續費邏輯。                |
| TC-E89 | WebSocket 手續費失敗        | 私有流成交（fill）手續費無法表示。                               | 無私有成交（fill）流或無手續費邏輯。      |

### TC-E80：啟動時開部位（position）

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、無既有部位（position）。               |
| **操作**          | strategy 以設定的 `open_position_on_start_qty` 啟動。                    |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 啟動時開出部位（position）。市價委託（market order）在限價委託（order）維護開始前提交並成交（fill）。|
| **跳過條件**      | adapter 不支援市價委託（market order）。                                 |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    open_position_on_start_qty=Decimal("0.01"),
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .open_position_on_start_qty(Decimal::new(1, 2))
    .build()?
```

### TC-E81：停止時取消委託（order）

| 欄位              | 內容                                                             |
| ----------------- | ------------------------------------------------------------------ |
| **前置條件**      | strategy session 留下的未成交限價委託（order）。                           |
| **操作**          | 以 `cancel_orders_on_stop=True`（預設）停止 strategy。            |
| **事件序列**      | 每張未成交委託（open order）：`OrderPendingCancel` -> `OrderCanceled`。         |
| **通過準則**      | 所有 strategy 持有的未成交委託（open order）在停止時被取消。                    |
| **跳過條件**      | 永不。                                                            |

### TC-E82：停止時平部位（position）

| 欄位              | 內容                                                                     |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | strategy session 留下的未平倉部位（position）。                                      |
| **操作**          | 以 `close_positions_on_stop=True`（預設）停止 strategy。                 |
| **事件序列**      | 平倉委託（order）：`OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled`。|
| **通過準則**      | 部位（position）已平，或僅剩低於精度的精確殘餘量。無未成交委託（open order）殘留。                 |
| **跳過條件**      | adapter 不支援市價委託（market order）。                                 |

### TC-E83：停止時退訂

| 欄位              | 內容                                                                 |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | 活躍的資料訂閱（quote、trade、book）。                                |
| **操作**          | 以 `can_unsubscribe=True`（預設）停止 strategy。                      |
| **事件序列**      | 資料訂閱被移除。                                                       |
| **通過準則**      | 停止後不再收到資料事件。乾淨斷線。                                     |
| **跳過條件**      | adapter 不支援退訂。                                                   |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,
    order_qty=Quantity.from_str("0.01"),
    can_unsubscribe=True,
)
```

**Rust 配置**：

```rust
ExecTesterConfig::builder()
    .base(StrategyConfig {
        strategy_id: Some(strategy_id),
        ..Default::default()
    })
    .instrument_id(instrument_id)
    .client_id(client_id)
    .order_qty(Quantity::from("0.01"))
    .can_unsubscribe(true)
    .build()?
```

### TC-E84：對帳（reconciliation）未成交委託（open order）

| 欄位              | 內容                                                                       |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | venue 上有先前 session 留下的一張或多張未成交限價委託（order）。                    |
| **操作**          | 以 `reconciliation=True` 啟動 node。                                       |
| **事件序列**      | 為每張未成交委託（open order）產生 `OrderStatusReport`。                                 |
| **通過準則**      | 每張未成交委託（open order）載入 cache，含正確的 `venue_order_id`、status=ACCEPTED、價格、數量、side 與委託（order）型別。|
| **跳過條件**      | 永不。                                                                     |

**注意事項**：

- 從先前的測試 session 留下未成交限價委託（停止時不要取消）。
- 設定 `external_order_instrument_ids`，讓 strategy 註冊時建立用來指派對帳（reconciliation）委託（order）的活躍認領（active claim）。
- 驗證對帳（reconciliation）後的委託（order）數量與 venue 回報的數量一致。
- 批量狀態（mass-status）可能包含歷史終態委託（order）。未認領的會顯示為 EXTERNAL。以 venue 的未成交委託（open order）端點比對未成交數量，而不是以整個批量狀態的長度比對。
- 回報的 `ts_event` 值必須是 Unix 奈秒，即使 venue 只有秒級精度。

### TC-E85：對帳（reconciliation）已成交（fill）委託（order）

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | venue 上有先前 session 的一張或多張已成交（fill）委託（order）。                             |
| **操作**          | 以 `reconciliation=True` 啟動 node。                                        |
| **事件序列**      | 為每筆歷史成交（fill）產生 `FillReport`。                                   |
| **通過準則**      | 每張已成交（fill）委託（order）載入 cache，含正確的 `venue_order_id`、status=FILLED、成交（fill）價、成交（fill）數量與手續費。|
| **跳過條件**      | 永不。                                                                      |

**注意事項**：

- 需要先前 session 中已成交（fill）的委託（order）。
- 驗證成交（fill）價、數量與手續費與 venue 回報值一致。
- 部分 adapter 可能只回報回看窗口（lookback window）內的成交（fill）。
- 歷史成交（fill）重放可能把 live 的零手續費翻轉成 REST 費用。當串流省略手續費、由對帳（reconciliation）補上時，這種翻轉是預期行為。
- 回報的 `ts_event` 值必須是 Unix 奈秒，即使 venue 只有秒級精度。

### TC-E86：對帳（reconciliation）未平多頭部位（position）

| 欄位              | 內容                                                                      |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | venue 上有先前 session 留下的未平多頭部位（position）。                               |
| **操作**          | 以 `reconciliation=True` 啟動 node。                                      |
| **事件序列**      | 為該多頭部位（position）產生 `PositionStatusReport`。                                 |
| **通過準則**      | 部位（position）載入 cache，含正確的金融商品（instrument）、side=LONG、數量與進場價，與 venue 一致。|
| **跳過條件**      | 永不。                                                                     |

**注意事項**：

- 在先前 session 開多頭部位（position），停止 strategy 時不平倉（`close_positions_on_stop=False`）。
- 驗證對帳（reconciliation）後的部位（position）數量與平均進場價與 venue 一致。
- 對帳（reconciliation）後，strategy 應能管理或平掉該部位（position）。

### TC-E87：對帳（reconciliation）未平空頭部位（position）

| 欄位              | 內容                                                                      |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | venue 上有先前 session 留下的未平空頭部位（position）。                               |
| **操作**          | 以 `reconciliation=True` 啟動 node。                                      |
| **事件序列**      | 為該空頭部位（position）產生 `PositionStatusReport`。                                 |
| **通過準則**      | 部位（position）載入 cache，含正確的金融商品（instrument）、side=SHORT、數量與進場價，與 venue 一致。|
| **跳過條件**      | 永不。                                                                     |

**注意事項**：

- 在先前 session 開空頭部位（position），停止 strategy 時不平倉（`close_positions_on_stop=False`）。
- 驗證對帳（reconciliation）後的部位（position）數量與平均進場價與 venue 一致。
- 對帳（reconciliation）後，strategy 應能管理或平掉該部位（position）。

### TC-E88：對帳（reconciliation）手續費失敗

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | 確定性夾具（fixture）為一筆自有且已確認的成交（fill）產生超出範圍的手續費。 |
| **操作**          | 以該夾具（fixture）演練直接成交（fill）、批量狀態、定向回報與推斷成交（fill）的手續費路徑。            |
| **事件序列**      | 回報請求回傳錯誤。引擎對帳（reconciliation）記錄一個 hook 錯誤，且不發出任何後備的推斷成交（fill）。  |
| **通過準則**      | 錯誤可觀察。啟動失敗或推斷工作延後。之後的有效回應恰好對帳（reconciliation）一次。            |
| **跳過條件**      | adapter 不為成交（fill）回報計算手續費。                                            |

**注意事項**：

- 斷言不得以零值或通用手續費取代失敗的 venue 計算。
- 同時演練推斷成交（fill） hook 與直接的 `FillReport` 建構。
- adapter 未覆寫共享手續費 hook 時，跳過推斷成交（fill）部分。
- 斷言 hook 的數量、價格與流動性輸入與發出的推斷成交（fill）一致。一併涵蓋先前成交（fill）之後增量殘餘量的反解價格。
- 有效的明確成交（fill）可以套用，但殘餘數量與相依的終態轉移保持 pending。
- 沒有 trade 證據、僅針對部位（position）的合成修正，不算手續費計算失敗。

### TC-E89：WebSocket 手續費失敗

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | 私有流成交（fill）夾具（fixture）產生超出範圍的手續費，且有穩定的 venue trade ID。 |
| **操作**          | 投遞無效 trade，將其手續費換成有效值，再以同一個 trade ID 重送。            |
| **事件序列**      | 第一次投遞不發出成交（fill）、也不改變任何成交（fill）／終態／去重狀態。重送恰好發出一筆成交（fill）。|
| **通過準則**      | 無 panic 或後備行為。有效重送恰好套用一次。REST 對帳（reconciliation）可挽回漏掉的重送。|
| **跳過條件**      | adapter 無私有成交（fill）流，或不為私有成交（fill）計算手續費。                            |

**注意事項**：

- 對一筆成交（fill）多張自有委託（order）的 venue trade，讓其中一張回報失敗，並斷言第一次投遞時那些回報一張也不發出。這防止重送時重複建立失敗前已建好的回報。
- 斷言 adapter 只有在所有回報都建構並路由成功之後，才消費去重鍵。
- 斷言失敗的 trade 不會確認其委託（order）或使其進入終態。

---

## Group 10：選擇權（options）交易

測試選擇權專屬的執行行為。選擇權金融商品（instrument）通常有別於線性衍生品的限制：venue 可能限制委託（order）型別、支援替代定價模式、或不允許條件單（conditional order）。確切限制依 venue 而異。查閱 adapter 指南。

這些測試需要 `CryptoOption` 金融商品（instrument）。使用具有合理流動性的價外（OTM）選擇權以利成交（fill）。

| TC      | 名稱                       | 說明                                                            | 跳過條件           |
| ------- | -------------------------- | ---------------------------------------------------------------- | ------------------- |
| TC-E90  | 選擇權限價 BUY            | 對選擇權金融商品（instrument）掛限價買單。                                    | 無選擇權支援。     |
| TC-E91  | 選擇權限價 SELL           | 對選擇權金融商品（instrument）掛限價賣單。                                    | 無選擇權支援。     |
| TC-E92  | 替代定價限價單            | 透過 `order_params` 以 adapter 專屬定價掛限價委託（order）。             | 無替代定價。       |
| TC-E94  | 不支援型別被拒絕（denied） | 提交 adapter 對選擇權會拒絕的委託（order）型別。                         | 無選擇權支援。     |
| TC-E96  | 條件單（conditional order）被駁回（rejected）  | 對選擇權提交停損／條件單（conditional order）。預期被駁回。                          | 無選擇權支援。     |
| TC-E99  | FOK 限價選擇權            | 對選擇權金融商品（instrument）掛 FOK 限價委託（order）。                               | 無選擇權 FOK。     |
| TC-E100 | 取消選擇權委託（order）            | 取消選擇權金融商品（instrument）上的未成交限價委託（order）。                          | 無選擇權支援。     |
| TC-E101 | 對帳（reconciliation）選擇權部位（position）            | 對帳（reconciliation）先前 session 的未平選擇權部位（position）。                             | 無選擇權支援。     |

### TC-E90：選擇權限價 BUY

| 欄位              | 內容                                                                    |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入、quote 流動中。       |
| **操作**          | ExecTester 以被動價（passive price）對選擇權掛限價買單。                                 |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。              |
| **通過準則**      | 委託（order）被 venue 接受，含正確的金融商品（instrument）、side、價格與數量。        |
| **跳過條件**      | adapter 不支援選擇權交易。                                              |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,  # CryptoOption instrument
    order_qty=Quantity.from_str("1"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    tob_offset_ticks=500,
)
```

### TC-E91：選擇權限價 SELL

| 欄位              | 內容                                                                    |
| ----------------- | ------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入、quote 流動中。       |
| **操作**          | ExecTester 以被動價（passive price）對選擇權掛限價賣單。                                 |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。              |
| **通過準則**      | 委託（order）被 venue 接受，含正確的金融商品（instrument）、side、價格與數量。        |
| **跳過條件**      | adapter 不支援選擇權交易。                                              |

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,  # CryptoOption instrument
    order_qty=Quantity.from_str("1"),
    enable_limit_buys=False,
    enable_limit_sells=True,
    tob_offset_ticks=500,
)
```

### TC-E92：替代定價限價單

| 欄位              | 內容                                                                |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入。                  |
| **操作**          | 透過 `order_params` 以 adapter 專屬定價掛限價委託（order）。          |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted`。           |
| **通過準則**      | 委託（order）被接受。venue 確認（acknowledgment）替代定價模式。                                  |
| **跳過條件**      | adapter 不支援選擇權的替代定價模式。                                  |

**注意事項**：

- 替代定價生效時，委託（order）物件上的 `price` 欄位可能是佔位值。支援的參數鍵請查閱 adapter 指南。
- 範例：OKX 支援 `px_usd`（USD 價格）與 `px_vol`（隱含波動度）。
- 在 venue 回應中驗證定價模式被正確反映。

**Python 配置**：

```python
ExecTesterConfig(
    instrument_id=instrument_id,  # CryptoOption instrument
    order_qty=Quantity.from_str("1"),
    enable_limit_buys=True,
    enable_limit_sells=False,
    order_params={"px_usd": "100.5"},  # Adapter-specific pricing key
)
```

### TC-E94：選擇權不支援的委託（order）型別被拒絕（denied）

| 欄位              | 內容                                                                     |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入。                       |
| **操作**          | 提交一種 venue 對選擇權不支援的委託（order）型別（如市價委託（market order））。    |
| **事件序列**      | 依 adapter 而定：`OrderDenied`（提交前）或 `OrderSubmitted` -> `OrderRejected`（提交後）。|
| **通過準則**      | 委託（order）無成交（fill）。拒絕（denied）或駁回（rejected）原因指名不支援的委託（order）型別。    |
| **跳過條件**      | adapter 不支援選擇權。                                                     |

**注意事項**：

- 確切的拒絕點依 adapter 而異。部分 adapter 在提交前於本地拒絕。其他先提交再轉達 venue 駁回。
- ExecTester 可在選擇權金融商品（instrument）上透過 `open_position_on_start_qty` 觸發市價委託（market order）。部分不支援的型別（如 `MarketToLimit`）需要手動或程式化提交。
- 對 adapter 文檔記錄的每種不支援型別各測一次。

### TC-E96：選擇權條件單（conditional order）被駁回（rejected）

| 欄位              | 內容                                                                     |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入。                       |
| **操作**          | 對選擇權金融商品（instrument）提交條件單（conditional order）。                          |
| **事件序列**      | 依 adapter 而定：`OrderDenied`（提交前）或 `OrderSubmitted` -> `OrderRejected`（提交後）。|
| **通過準則**      | 委託（order）無成交（fill）。原因指名不支援的條件單（conditional order）型別。                          |
| **跳過條件**      | adapter 不支援選擇權，或 adapter 支援選擇權條件單（conditional order）。                       |

**注意事項**：

- 對 adapter 文檔記錄為選擇權不支援的每種條件單（conditional order）型別各測一次（如 `STOP_MARKET`、`STOP_LIMIT`、`MARKET_IF_TOUCHED`、`LIMIT_IF_TOUCHED`、`TRAILING_STOP_MARKET`）。
- ExecTester 可在選擇權金融商品（instrument）上透過 `enable_stop_buys`／`enable_stop_sells` 搭配 `stop_order_type` 觸發條件單（conditional order）。

### TC-E99：FOK 限價選擇權

| 欄位              | 內容                                                                     |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入、book 深度充足。        |
| **操作**          | 對選擇權金融商品（instrument）掛 `TimeInForce::Fok` 限價委託（order）。                  |
| **事件序列**      | `OrderInitialized` -> `OrderSubmitted` -> `OrderAccepted` -> `OrderFilled` 或 `OrderCanceled`。|
| **通過準則**      | 委託（order）完整成交（fill）或被取消。不得部分成交（fill）。                              |
| **跳過條件**      | adapter 不支援選擇權 FOK。                                                |

**注意事項**：

- 部分 venue 對選擇權 FOK 使用專屬委託（order）型別（如 OKX 用 `op_fok`）。adapter 透明處理此映射。
- 正向案例使用小數量與主動定價以獲得成交（fill）。

### TC-E100：取消選擇權委託（order）

| 欄位              | 內容                                                           |
| ----------------- | ----------------------------------------------------------------- |
| **前置條件**      | 已有 TC-E90 或 TC-E91 的未成交限價委託（order）。                        |
| **操作**          | 取消該未成交限價委託（order）。                                          |
| **事件序列**      | `OrderPendingCancel` -> `OrderCanceled`。                       |
| **通過準則**      | 委託（order）被取消。不再出現在 venue 的未成交委託（open order）中。                   |
| **跳過條件**      | adapter 不支援選擇權。                                          |

### TC-E101：對帳（reconciliation）選擇權部位（position）

| 欄位              | 內容                                                              |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | 先前 session 留下的未平選擇權部位（position）。                                |
| **操作**          | 以 `reconciliation=True` 啟動 node。                               |
| **事件序列**      | 為該選擇權部位（position）產生 `PositionStatusReport`。                        |
| **通過準則**      | 部位（position）載入 cache，含正確的金融商品（instrument）、side、數量與進場價。|
| **跳過條件**      | adapter 不支援選擇權。                                             |

**注意事項**：

- 在先前 session 開選擇權部位（position），停止時不平倉（`close_positions_on_stop=False`）。
- 驗證對帳（reconciliation）後的部位（position）與 venue 回報狀態一致。

---

## ExecTester 配置參考

Python `ExecTesterConfig` 每個參數的快速參考。預設值為建構後解析的值。Rust builder 使用同等預設。

| 參數                                            | 型別                  | 預設值                 | 影響群組       |
| ------------------------------------------------ | --------------------- | ---------------------- | -------------- |
| `strategy_id`                                   | `StrategyId?`         | `None`                 | 全部           |
| `order_id_tag`                                  | `str?`                | `None`                 | 全部           |
| `use_hyphens_in_client_order_ids`               | `bool`                | `True`                 | 全部           |
| `use_uuid_client_order_ids`                     | `bool`                | `False`                | 全部           |
| `external_order_instrument_ids`                 | `list[InstrumentId]?` | `None`                 | 9              |
| `instrument_id`                                 | `InstrumentId`        | `BTCUSDT-PERP.BINANCE` | 全部           |
| `client_id`                                     | `ClientId?`           | `None`                 | 全部           |
| `order_qty`                                     | `Quantity`            | `0.001`                | 全部           |
| `order_display_qty`                             | `Quantity?`           | `None`                 | 2、7           |
| `order_expire_time_delta_mins`                  | `PositiveInt?`        | `None`                 | 2              |
| `order_params`                                  | `dict?`               | `None`                 | 7、10          |
| `subscribe_book`                                | `bool`                | `False`                |                |
| `subscribe_quotes`                              | `bool`                | `True`                 |                |
| `subscribe_trades`                              | `bool`                | `True`                 |                |
| `book_type`                                     | `BookType`            | `L2_MBP`               |                |
| `book_depth`                                    | `PositiveInt?`        | `None`                 |                |
| `book_interval_ms`                              | `PositiveInt`         | `1000`                 |                |
| `book_levels_to_print`                          | `PositiveInt`         | `10`                   |                |
| `open_position_on_start_qty`                    | `Decimal?`            | `None`                 | 1、9           |
| `open_position_on_first_quote`                  | `bool`                | `False`                | 1              |
| `open_position_time_in_force`                   | `TimeInForce`         | `GTC`                  | 1              |
| `enable_limit_buys`                             | `bool`                | `True`                 | 2、4、5、6     |
| `enable_limit_sells`                            | `bool`                | `True`                 | 2、4、5、6     |
| `enable_stop_buys`                              | `bool`                | `False`                | 3、4           |
| `enable_stop_sells`                             | `bool`                | `False`                | 3、4           |
| `tob_offset_ticks`                              | `PositiveInt`         | `500`                  | 2、4           |
| `limit_time_in_force`                           | `TimeInForce?`        | `None`                 | 2、6           |
| `stop_order_type`                               | `OrderType`           | `STOP_MARKET`          | 3              |
| `stop_offset_ticks`                             | `PositiveInt`         | `100`                  | 3              |
| `stop_limit_offset_ticks`                       | `PositiveInt?`        | `None`                 | 3              |
| `stop_trigger_type`                             | `TriggerType`         | `DEFAULT`              | 3              |
| `stop_time_in_force`                            | `TimeInForce?`        | `None`                 | 3              |
| `trailing_offset`                               | `Decimal?`            | `None`                 | 3              |
| `trailing_offset_type`                          | `TrailingOffsetType`  | `BASIS_POINTS`         | 3              |
| `enable_brackets`                               | `bool`                | `False`                | 6              |
| `batch_submit_limit_pair`                       | `bool`                | `False`                | 2、5           |
| `bracket_entry_order_type`                      | `OrderType`           | `LIMIT`                | 6              |
| `bracket_offset_ticks`                          | `PositiveInt`         | `500`                  | 6              |
| `modify_orders_to_maintain_tob_offset`          | `bool`                | `False`                | 4              |
| `modify_stop_orders_to_maintain_offset`         | `bool`                | `False`                | 4              |
| `cancel_replace_orders_to_maintain_tob_offset`  | `bool`                | `False`                | 4              |
| `cancel_replace_stop_orders_to_maintain_offset` | `bool`                | `False`                | 4              |
| `trigger_limit_order_maintenance_once`          | `bool`                | `False`                | 4              |
| `use_post_only`                                 | `bool`                | `False`                | 2、6、7、8     |
| `limit_aggressive`                              | `bool`                | `False`                | 2              |
| `use_quote_quantity`                            | `bool`                | `False`                | 1、7           |
| `emulation_trigger`                             | `TriggerType?`        | `None`                 | 2、3           |
| `use_individual_cancels_on_stop`                | `bool`                | `False`                | 5              |
| `cancel_orders_on_stop`                         | `bool`                | `True`                 | 5、9           |
| `close_positions_on_stop`                       | `bool`                | `True`                 | 9              |
| `close_positions_qty_precision`                 | `int?`                | `None`                 | 9              |
| `close_positions_time_in_force`                 | `TimeInForce?`        | `None`                 | 9              |
| `reduce_only_on_stop`                           | `bool`                | `True`                 | 7、9           |
| `use_batch_cancel_on_stop`                      | `bool`                | `False`                | 5              |
| `dry_run`                                       | `bool`                | `False`                |                |
| `log_data`                                      | `bool`                | `True`                 |                |
| `test_reject_post_only`                         | `bool`                | `False`                | 8              |
| `test_reject_reduce_only`                       | `bool`                | `False`                | 8              |
| `test_modify_rejected`                          | `bool`                | `False`                | 4              |
| `can_unsubscribe`                               | `bool`                | `True`                 | 9              |
| `clamp_to_instrument_price_range`               | `bool`                | `False`                | 1-8、10        |
| `log_events`                                    | `bool`                | `True`                 | 全部           |
| `log_commands`                                  | `bool`                | `True`                 | 全部           |

## 譯註

1. denied 與 rejected 是兩個不同事件族：`OrderDenied` 是本地（adapter／引擎）拒絕，`OrderRejected`／`OrderCancelRejected`／`OrderModifyRejected` 是 venue 端駁回。譯文依 corpus 既定慣例（見 concepts/execution/index.md 譯註）以「拒絕（denied）」與「駁回（rejected）」區分，讀原文程式碼時請對照事件型別而非中文字面。
2. 測試 ID 的跳號（如 Group 4 用 E30-E36、Group 5 用 E40-E44、Group 10 缺 E93/E95/E97/E98）是原文刻意採用的 spaced numbering——在既有編號間保留插入空間，便於新增測試而不重新編號，非譯文缺漏。
3. 本頁未登錄於 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：post-only／reduce-only／TOB／TIF／bracket／smoke test／mock／fixture 語境保留英文或沿用 corpus 既有譯法；「停損單（stop order）」「觸發價（trigger price）」「條件單（conditional order）」「取消重送（cancel-replace）」「選擇權（options）」「冪等（idempotent）」採自然化或首次括注譯法。
4. 「Ambiguous outcome failures」（結果不明的失敗）一節的通過準則是本頁方法論核心：venue 結果未知時不得發出終態駁回事件——與 concepts/execution/index.md 的「命令結果依證據分類（確定本地失敗／確定結果／未知 live 結果）」同一設計原則，可互相對照閱讀。
