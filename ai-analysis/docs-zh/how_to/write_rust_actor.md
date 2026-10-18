# 撰寫 Actor（Rust）（Write an Actor (Rust)）

> 原文：[docs/how_to/write_rust_actor.md](../../../docs/how_to/write_rust_actor.md) · 最後對齊 `acda73b3e2` · EN blob: `5e0c6abdcd0cfc52000d098996bbedd3426f9d76`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 Rust authoring 學習軌的起點：在純 Rust 中撰寫一個不管理委託（order）的最小 actor。全文走一遍自訂 actor 的標準套路——定義持有 `DataActorCore` 的 struct、用 `nautilus_actor!` macro 接上 runtime、實作 `DataActor` trait 的處理器（handler），以及門面（facade）方法與原生 runtime 存取的分際、guard 安全規則。概念背景（actor 模型、trait、處理器（handler）派發）在 [Actors](../../../docs/concepts/actors.md) 與 [Rust](../../../docs/concepts/rust.md) 兩頁；下一步是 [Write a Strategy (Rust)](../../../docs/how_to/write_rust_strategy.md)（在 actor 上加委託（order）管理），最後用回測與即時交易（live trading）兩頁把元件跑起來。

## 正文

actor 接收市場資料、自訂資料/訊號與系統事件，但不管理委託（order）。本指南帶你實作一個
`SpreadMonitor`：訂閱 quote 並記錄買賣價差（bid-ask spread）。

關於 actor、trait 與處理器（handler）派發的背景知識，請參閱
[Actors](../../../docs/concepts/actors.md) 與 [Rust](../../../docs/concepts/rust.md) 概念指南。

## 定義 struct

actor 持有一個 `DataActorCore`，以及自身需要的任何狀態。core 為 actor 儲存 runtime
狀態，使用者程式碼通常透過 `DataActor` 門面（facade）方法取得這些狀態，例如：

- `clock()`
- `cache()`
- `config()`
- `actor_id()`
- `trader_id()`
- 訂閱方法

```rust
use nautilus_common::{nautilus_actor, actor::{DataActor, DataActorConfig, DataActorCore}};
use nautilus_model::{data::QuoteTick, identifiers::{ActorId, InstrumentId}};

pub struct SpreadMonitor {
    core: DataActorCore,
    instrument_id: InstrumentId,
}
```

## 實作建構子

建立帶有 actor ID 的 `DataActorConfig`，再將它傳給 `DataActorCore::new`。config
欄位使用帶預設值的 `Option`，因此 `..Default::default()` 可以涵蓋 actor ID 以外的
所有欄位。

```rust
impl SpreadMonitor {
    pub fn new(instrument_id: InstrumentId) -> Self {
        let config = DataActorConfig {
            actor_id: Some(ActorId::from("SPREAD_MON-001")),
            ..Default::default()
        };
        Self {
            core: DataActorCore::new(config),
            instrument_id,
        }
    }
}
```

## 接上 core 並實作 Debug

`nautilus_actor!` macro 把 actor 的 `DataActorCore` 欄位接上 runtime 合約。預設它
委派給名為 `core` 的欄位；若欄位名不同，請傳入第二個引數。一般回呼（callback）不會
呼叫產生的原生存取器；請在 `self` 上使用 `DataActor` 門面（facade）方法。

> Normal callbacks do not call the generated native accessors; use the `DataActor` facade
> methods on `self`.

runtime 註冊使用 blanket 的 `Actor` 與 `Component` 實作。macro 提供原生 runtime
接線；`Debug` 則請手動實作或 derive。

```rust
nautilus_actor!(SpreadMonitor);

impl std::fmt::Debug for SpreadMonitor {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("SpreadMonitor").finish()
    }
}
```

## 實作 DataActor trait

覆寫處理器（handler）方法來接收資料。所有處理器（handler）都有預設的 no-op 實作，
所以只需覆寫需要的部分。每個處理器（handler）都回傳 `anyhow::Result<()>`。

```rust
impl DataActor for SpreadMonitor {
    fn on_start(&mut self) -> anyhow::Result<()> {
        self.subscribe_quotes(self.instrument_id, None, None);
        Ok(())
    }

    fn on_quote(&mut self, quote: &QuoteTick) -> anyhow::Result<()> {
        let spread = quote.ask_price.as_f64() - quote.bid_price.as_f64();
        log::info!("Spread: {spread:.5}");
        Ok(())
    }
}
```

`subscribe_quotes` 透過 `DataActor` trait 直接可用於 `self`。所有可用的處理器（handler）
請見[處理器（handler）表](../../../docs/concepts/rust.md#handler-methods)。

## 原生 runtime 存取

預設使用公開的 `DataActor` 門面（facade）。只有當門面（facade）方法無法滿足、你
需要一條明確的原生專用存取路徑時，才加上 `DataActorNative`。門面（facade）上提供
唯讀屬性：

- `config()`
- `actor_id()`
- `trader_id()`
- `is_registered()`

[Rust native traits](../../../docs/concepts/rust.md#native-traits) 一節涵蓋原生
trait 的適用性矩陣與此方法表：

- [`DataActorNative` methods](../../../docs/concepts/rust.md#dataactornative-methods)

這些型別不會跨過 Python 邊界，因此可攜的 actor 應使用門面（facade）方法，例如：

- `clock()`
- `cache()`

> Those types do not cross the Python boundary, so portable actors should use facade methods
> such as:

## 註冊 actor

搭配 `BacktestEngine`：

```rust
let actor = SpreadMonitor::new(instrument_id);
engine.add_actor(actor)?;
```

搭配 `LiveNode`：

```rust
let actor = SpreadMonitor::new(instrument_id);
node.add_actor(actor)?;
```

## guard 安全性

系統向你的 actor 派發訊息時，會從登錄表（registry）取得一個短生命週期的 `ActorRef`
guard。你不必直接管理這些 guard。如果你在回呼（callback）裡撰寫存取其他 actor 的
程式碼，請遵守以下規則：

- 每次都以 ID 查找 actor；不要快取 `ActorRef`。
- 在作用域結束前 drop guard；絕不把它存進欄位。
- 絕不讓 guard 跨過 `.await` 點。

`DataActorCore` 上的訂閱方法已正確處理這件事：擷取 actor ID，並在回呼（callback）
閉包內執行查找。完整的執行緒與登錄表（registry）模型請見
[Runtime invariants](../../../docs/developer_guide/rust.md#runtime-invariants)。

## 完整範例

請參閱
[`BookImbalanceActor`](https://github.com/nautechsystems/nautilus_trader/tree/develop/crates/trading/src/examples/actors/imbalance)：
一個更完整的 actor，會追蹤每個金融商品（instrument）的狀態，並在停止時印出摘要。

## 譯註

- 「guard」保留原文：`ActorRef` guard 屬 Rust 併發生態詞（同 A 類 handle 族），指
  持有期間保證存取權的短期控制代碼；三條規則對應
  [Runtime invariants](../../../docs/developer_guide/rust.md#runtime-invariants) 的執行緒與登錄表（registry）模型。
- 本頁的三層分工——使用者 struct（自有狀態）/ `DataActorCore`（runtime 狀態）/
  `nautilus_actor!`（接線）——是 v2 的 actor authoring 模型；門面（facade）與原生
  trait 的完整適用性矩陣在 [concepts/rust](../../../docs/concepts/rust.md)。
