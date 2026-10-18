# OrderRejected（委託駁回事件）

> 原文：[docs/concepts/events/order_rejected.md](../../../../docs/concepts/events/order_rejected.md) · 最後對齊 `55c0e82053` · EN blob: `3d7ee32b5e117bb54bb0434ad25a61bc3971999b`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

events/ 群的駁回（rejected）事件頁——委託（order）進入終態 `REJECTED` 的事件：通常來自 venue（交易場所）的明確駁回（rejected），對帳（reconciliation）也能從 venue 回報、或在本機逾時或失蹤委託（order）政策到期後建立。與本地風控在提交前就擋下的 `OrderDenied`（拒絕（denied））是刻意區分的兩條路徑（典型時序：`SUBMITTED` 之後——提交已進入執行）。

## 正文

`OrderRejected` 記錄一張委託（order）抵達終態 `REJECTED`。`ExecutionEngine` 將它套用到委託（order）上、更新 `Cache`，並在 `MessageBus` 上發布。它通常來自明確的 venue 駁回（rejection）；對帳（reconciliation）也可以從 venue 回報建立它，或在本機逾時或失蹤委託（order）政策到期後建立它。

典型轉移：`SUBMITTED` -> `REJECTED`。外部與對帳（reconciliation）路徑也允許 `INITIALIZED`、`ACCEPTED`、`PENDING_UPDATE`、`PENDING_CANCEL` 或 `TRIGGERED` -> `REJECTED`。處理器（handler）：`on_order_rejected`。

## 欄位

除了[共通的 Python 委託（order）事件欄位](../../../../docs/concepts/events/index.md#common-python-order-event-fields)之外，`OrderRejected` 還攜帶：

| 欄位             | Python 型別 | 必填/預設        | 說明                                                                 |
| ---------------- | ----------- | ---------------- | --------------------------------------------------------------------- |
| `account_id`     | `AccountId` | 必填             | 與該委託（order）關聯的帳戶。                                         |
| `reason`         | `str`       | 必填             | venue 端原因，或本機對帳（reconciliation）政策的原因。                |
| `due_post_only`  | `bool`      | `False`          | 是否因 post-only 委託（order）本會立即以 taker 身分成交（fill）而遭駁回（rejected）。 |
| `reconciliation` | `bool`      | 必填             | 是否由對帳（reconciliation）產生此事件；這不代表 venue 已確認。       |

## 範例

在 strategy 的處理器（handler）中讀取此事件：

```python
def on_order_rejected(self, event: OrderRejected) -> None:
    self.log.warning(f"Order {event.client_order_id} rejected: {event.reason}")
```

## 相關指南

- [Events](../../../../docs/concepts/events/index.md) — 事件分類、派發與共通的委託（order）事件欄位。
- [Orders](../../../../docs/concepts/orders/) — 委託（order）型別與狀態機。
- [執行政策（execution policy）](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance) — venue 證據與合成的終態政策。

## 譯註

- `due_post_only` 語意：只有當 venue 證據證明 post-only 委託（order）會交叉或立即撮合時才為 `true`（見 execution 頁[已證明失敗](../../../../docs/concepts/execution/index.md)的說明）；其他駁回（rejection）原因保持 `false`。
- 上游（55c0e82053）擴充了進入 `REJECTED` 的路徑：外部與對帳（reconciliation）也允許 `INITIALIZED`、`ACCEPTED`、`PENDING_UPDATE`、`PENDING_CANCEL`、`TRIGGERED` 轉入（與 orders 狀態表的「`REJECTED` 已進入終態：駁回（rejected）」一致）；[Events 索引](../../../../docs/concepts/events/index.md)轉移表僅列主要轉移（Submitted -> Rejected），並以「部分成交（fill）、外部與已觸發的委託（order）還支援額外轉移」一句涵蓋此擴充。`reconciliation` 欄位為 `true` 只表示事件由對帳（reconciliation）產生，不區分 venue 回報或本地政策解析——完整證據路徑表見[終態對帳（reconciliation）來源](../../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)。
