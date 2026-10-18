# PositionOpened（部位開倉事件）

> 原文：[docs/concepts/events/position_opened.md](../../../../docs/concepts/events/position_opened.md) · 最後對齊 `55c0e82053`
> EN blob: `9cccdd36a682d59a426c9886c89c45cc30affef2`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的部位（position）開倉頁——因果鏈的起點：一筆成交（fill）建立了新部位（position），`ExecutionEngine` 隨即發出此事件附上開倉快照（進場方向、數量、平均進場價）。`NETTING` 部位（position）重開（reopen）時是**新週期**，先前週期的已實現損益（PnL）留在封存快照中，不會帶進本事件。

## 正文

`PositionOpened` 記錄新部位（position）的開倉快照。`ExecutionEngine` 在一筆成交（fill）建立該部位（position）時發出它（見[從成交（fill）到部位（position）](../../../../docs/concepts/events/index.md#from-fill-to-position-the-causal-chain)）。處理器（handler）：`on_position_opened`。

## 欄位

完整欄位矩陣見[部位（position）事件欄位](../../../../docs/concepts/events/index.md#position-event-fields)。`PositionOpened` 包含開倉快照。後續事件才公開額外的聚合與生命週期欄位。其主要狀態欄位有：

| 欄位           | Python 型別       | 說明                                       |
| -------------- | ----------------- | ------------------------------------------- |
| `entry`        | `OrderSide`       | 開立該部位（position）的進場委託（order）方向。 |
| `side`         | `PositionSide`    | 當前部位（position）方向（`LONG` 或 `SHORT`）。 |
| `signed_qty`   | `float`           | 帶符號的部位（position）數量。              |
| `quantity`     | `Quantity`        | 當前開倉數量。                              |
| `last_qty`     | `Quantity`        | 開立該部位（position）的成交（fill）數量。  |
| `last_px`      | `Price`           | 開立該部位（position）的成交（fill）價格。  |
| `currency`     | `Currency`        | 部位（position）計價貨幣（base / quote / cost currency）。                  |
| `avg_px_open`  | `float`           | 平均開倉價格。                              |
| `realized_pnl` | `Money` 或 `None` | 當前週期以成本貨幣（base / quote / cost currency）計的已實現損益（PnL）。   |

開倉時，若開倉成交（fill）的手續費以該金融商品（instrument）的[成本貨幣（base / quote / cost currency）](../../../../docs/concepts/positions.md#currency-considerations)計價，已實現損益（PnL）會先扣除這筆手續費；否則為零。

重新開啟的 `NETTING` 部位（position）展開新週期；先前週期的已實現損益（PnL）留在[已關閉部位（position）快照](../../../../docs/concepts/positions.md#position-snapshotting)中。

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_position_opened(self, event: PositionOpened) -> None:
    self.log.info(
        f"Opened {event.side} {event.quantity} {event.instrument_id} @ {event.avg_px_open}",
    )
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與成交（fill）到部位（position）的因果鏈。
- [Positions](../../../../docs/concepts/positions.md) — 部位（position）生命週期、聚合與損益（PnL）。
- [Orders](../../../../docs/concepts/orders/) — 其成交（fill）開倉與平倉部位（position）的委託（order）。

## 譯註

- 開倉時的 `realized_pnl` 常被誤讀為零——原文明示：當開倉成交（fill）的手續費以成本貨幣（base / quote / cost currency）計價時，它**可以是負值**（先扣掉這筆手續費）。
- 「成本貨幣（cost currency）」「計價貨幣（quote currency）」已登錄 glossary B 表（base / quote / cost currency 詞對家族）。
