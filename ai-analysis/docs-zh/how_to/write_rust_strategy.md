# 撰寫 Strategy（Rust）（Write a Strategy (Rust)）

> 原文：[docs/how_to/write_rust_strategy.md](../../../docs/how_to/write_rust_strategy.md) · 最後對齊 `acda73b3e2` · EN blob: `f66d301e4004bf155519aee925b3c4d498b244fd`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁承接 [Write an Actor (Rust)](../../../docs/how_to/write_rust_actor.md)：strategy 等於 actor 加上委託（order）管理。核心內容是 `nautilus_strategy!` macro（產生原生 runtime 接線與 `Strategy` trait impl，並掛上 hook 覆寫 block）、`order_id_tag` 的連字號限制，以及 `Strategy` 門面（facade）提供的整套委託（order）管理方法表。在 Rust authoring 學習軸上位於 actor 之後、回測之前——寫好的 strategy 接著用 [Run a Backtest (Rust)](../../../docs/how_to/run_rust_backtest.md) 驗證；概念背景見 [Strategies](../../../docs/concepts/strategies.md) 與 [Rust](../../../docs/concepts/rust.md)。

## 正文

strategy 在 actor 之上擴充了委託（order）管理。本指南帶你實作一個最小可運作的
strategy：訂閱 quote 並送出市價委託（market order）。請先閱讀
[Write an Actor (Rust)](../../../docs/how_to/write_rust_actor.md)。

關於 strategy 概念與委託（order）管理的背景知識，請參閱
[Strategies](../../../docs/concepts/strategies.md) 與 [Rust](../../../docs/concepts/rust.md)
概念指南。

## 定義 struct

strategy 儲存一個 `StrategyCore` 欄位，用於 runtime 接線。一般 strategy 邏輯不會
直接使用這個欄位；請在 `self` 上使用門面（facade）方法。

```rust
use nautilus_common::actor::DataActor;
use nautilus_model::{
    data::QuoteTick,
    enums::OrderSide,
    identifiers::{InstrumentId, StrategyId},
    types::Quantity,
};
use nautilus_trading::{nautilus_strategy, strategy::{Strategy, StrategyConfig, StrategyCore}};

pub struct MyStrategy {
    core: StrategyCore,
    instrument_id: InstrumentId,
    trade_size: Quantity,
}
```

## 實作建構子

`StrategyConfig` 接受 `strategy_id` 與 `order_id_tag`。這個 tag 會附加到該
strategy 發出的所有客戶端委託（order） ID（client order ID），避免多個 strategy 交易同一
個金融商品（instrument）時發生碰撞。

tag 不能包含連字號，因為 runtime 之後會從 strategy ID 中以連字號分隔的最後一段把
它讀回來。無效的 tag 會讓 `StrategyCore::new` panic；若想把它當作錯誤處理，請改用
`StrategyCore::new_checked`。

```rust
impl MyStrategy {
    pub fn new(instrument_id: InstrumentId) -> Self {
        let config = StrategyConfig {
            strategy_id: Some(StrategyId::from("MY_STRAT-001")),
            order_id_tag: Some("001".to_string()),
            ..Default::default()
        };
        Self {
            core: StrategyCore::new(config),
            instrument_id,
            trade_size: Quantity::from("1.0"),
        }
    }
}
```

## 接上 core 並實作 Debug

`nautilus_strategy!` macro 產生註冊與 `Strategy` trait impl 所使用的原生 runtime
接線。預設它委派給名為 `core` 的欄位；若欄位名不同，請傳入第二個引數。這個 macro
不會讓你的 strategy 或其 `StrategyCore` deref 到 runtime 內部。它還會加上
`config()`，回傳傳給 `StrategyCore::new` 的那份 `StrategyConfig`。

runtime 註冊使用需要原生接線與 `Debug` 的 blanket `Actor` 與 `Component` 實作。
macro 提供原生接線；`Debug` 則請手動實作或 derive。

```rust
nautilus_strategy!(MyStrategy);

impl std::fmt::Debug for MyStrategy {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("MyStrategy").finish()
    }
}
```

## 實作 DataActor trait

資料處理與 actor 完全相同：在 `on_start` 訂閱，在處理器（handler）中回應。

```rust
impl DataActor for MyStrategy {
    fn on_start(&mut self) -> anyhow::Result<()> {
        self.subscribe_quotes(self.instrument_id, None, None);
        Ok(())
    }

    fn on_quote(&mut self, quote: &QuoteTick) -> anyhow::Result<()> {
        let order = self.order().market(
            self.instrument_id,
            OrderSide::Buy,
            self.trade_size,
            None, None, None, None, None, None, None,
        );
        self.submit_order(order, None, None, None)?;
        Ok(())
    }
}
```

`self.order()` 用來建立委託（order）與委託（order）清單。可用方法：

- `market`
- `limit`
- `stop_market`
- `stop_limit`
- `market_to_limit`
- `market_if_touched`
- `limit_if_touched`
- `trailing_stop_market`
- `trailing_stop_limit`
- `bracket`
- `create_list`
- `generate_client_order_id`
- `generate_order_list_id`

`submit_order` 透過 macro 產生的 `Strategy` trait impl，可直接用於 `self`。

## 原生 runtime 存取

在 strategy 邏輯中使用公開門面（facade）：

- `clock()`
- `cache()`
- `order()`
- `portfolio()`
- `strategy_id()`
- `Strategy` 上的委託（order）管理方法

一般 strategy 程式碼不會匯入 `DataActorNative` 或 `StrategyNative`，也不會呼叫原生
handle，例如：

- `core()`
- `core_mut()`
- `strategy_core()`
- `strategy_core_mut()`
- `order_factory()`
- `order_factory_rc()`
- `portfolio_rc()`

> Normal strategy code does not import `DataActorNative` or `StrategyNative`, and does not
> call native handles such as:

這些原生 handle 暴露的是借用的 runtime 狀態，只留在 engine、runtime、註冊、PyO3、
testkit 或明確對延遲敏感的原生程式碼中。[Rust native
traits](../../../docs/concepts/rust.md#native-traits) 一節涵蓋原生 trait 的適用性
矩陣與這些方法表：

- [`DataActorNative` methods](../../../docs/concepts/rust.md#dataactornative-methods)
- [`StrategyNative` methods](../../../docs/concepts/rust.md#strategynative-methods)

## 覆寫 Strategy hook

要覆寫 `Strategy` trait 的方法（例如委託（order）或部位（position）事件的處理器（handler）
），請以一個 block 傳入。macro 會自動產生內部管線；`DataActor` 的處理器（handler）
請留在另一個獨立的 `impl DataActor` block 中。

```rust
nautilus_strategy!(MyStrategy, {
    fn on_order_rejected(&mut self, event: OrderRejected) {
        log::warn!("Order rejected: {}", event.reason);
    }
});
```

## 委託（order）管理方法

`Strategy` trait 提供這些門面（facade）方法：

| 方法                 | 動作                                           |
| -------------------- | ---------------------------------------------- |
| `submit_order`       | 向 venue（交易場所）送出一筆新委託（order）。    |
| `submit_order_list`  | 送出一組連動委託（contingency order）清單。     |
| `modify_order`       | 修改價格、數量或觸發價。                        |
| `modify_orders`      | 修改同一金融商品（instrument）的多筆委託（order）。 |
| `cancel_order`       | 取消特定委託（order）。                        |
| `cancel_orders`      | 取消一組經篩選的委託（order）。                 |
| `cancel_all_orders`  | 取消某金融商品（instrument）的所有委託（order）。 |
| `close_position`     | 以市價委託（market order）平掉部位（position）。 |
| `close_all_positions` | 平掉所有未平倉部位（position）。               |

## 完整範例

- [`EmaCross`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/strategies/ema_cross)：
  雙 EMA 交叉，含指標整合。
- [`GridMarketMaker`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/strategies/grid_mm)：
  網格造市（market making），層數與重新報價（requote）皆可配置。

## 譯註

- `order_id_tag` 不可含連字號的原因：runtime 要從 strategy ID 最後一段（連字號分隔）
  把 tag 讀回來，tag 本身含連字號會破壞這個解析。無效 tag 在 `StrategyCore::new` 會
  直接 panic，需要優雅處理時改用 `new_checked`。
- macro 不提供 deref 是刻意設計：讓 strategy 邏輯無法直接觸及 runtime 內部，強制走
  門面（facade）方法，以保住可攜性（不跨 Python 邊界的型別）。
