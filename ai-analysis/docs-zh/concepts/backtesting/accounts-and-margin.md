# 回測帳戶與保證金（Backtest Accounts and Margin）

> 原文：[docs/concepts/backtesting/accounts-and-margin.md](../../../../docs/concepts/backtesting/accounts-and-margin.md) · 最後對齊 `55c0e82053` · EN blob: `284dcc86953bbfb541a88422481e2c5409126c25`
> 譯名依據：[glossary](../../../glossary.md) · [目錄](../../../README.md)

## 導讀

本頁涵蓋回測 venue 模擬帳戶的三個主題：資金費用（funding）結算（永續合約的 `FundingRateUpdate` → `FundingSettlement` 事件鏈）、三種 `account_type`（`CASH`／`MARGIN`／`BETTING`）在低階與高階 API 的寫法差異，以及保證金模型選擇（預設 `LeveragedMarginModel`，固定百分比場景改用 `StandardMarginModel`）；三個程式碼範例同時示範以 `MakerTakerFeeModel` 傳入手續費模型（fee model）。完整的帳戶模型與保證金公式在 concepts 根目錄的 Accounting 頁；本頁只談回測 venue 的配置面。

## 正文

回測 venue 使用模擬帳戶處理餘額、保證金與資金費用（funding）結算。完整的帳戶模型與保證金公式見
[Accounting](../../../../docs/concepts/accounting.md)。

## 資金費用（funding）

回測依 `FundingRateUpdate` 資料在資金費用（funding）邊界結算永續合約的資金費用（funding）：

- 帶有 `next_funding_ns` 時，模擬交易所會儲存最新費率，且回測時鐘會在該時間戳發出一次
  `FundingSettlement`。
- 沒有 `next_funding_ns` 時，只有當 `ts_event` 落在 `interval` 邊界上，交易所才會結算。
- 不帶邊界的更新僅作為 strategy 資料，不會產生資金費用（funding）支付。

```mermaid
flowchart LR
    A[FundingRateUpdate] --> B[SimulatedExchange stores latest rate]
    B --> C[Backtest clock reaches funding boundary]
    C --> D[FundingSettlement]
    D --> E[Open positions]
    E --> F[PositionAdjusted: Funding]
    E --> G[AccountState]
    F --> H[Portfolio]
    G --> H
```

結算會在投資組合（portfolio）觀察到新狀態之前，先調整未平倉部位（position）與對應的帳戶餘額。

> The settlement adjusts the open position and the matching account balance before the portfolio
> observes the new state.

`PositionAdjusted` 仍是部位（position）的會計事件。**正的資金費率（funding rate）**會借記多頭
部位（position）、貸記空頭部位（position）。這筆調整會改變已實現損益（PnL），對應的帳戶餘額更新
則記錄這筆現金流動。

## 帳戶

每個回測 venue 使用三種 `account_type` 值之一：`CASH`、`MARGIN` 或 `BETTING`。低階 API 直接接受
model 型別：

```python
from decimal import Decimal

from nautilus_trader.backtest import BacktestEngine
from nautilus_trader.config import BacktestEngineConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import Money
from nautilus_trader.model import OmsType
from nautilus_trader.model import Venue

engine = BacktestEngine(BacktestEngineConfig())
engine.add_venue(
    venue=Venue("BINANCE"),
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    starting_balances=[Money.from_str("10_000 USDT")],
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0.001"),
        taker_rate=Decimal("0.001"),
    ),
)
```

高階 API 接受相同的 enum 值，但以字串表示起始餘額：

```python
from decimal import Decimal

from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import OmsType

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.CASH,
    book_type=BookType.L1_MBP,
    starting_balances=["10_000 USDT"],
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

## 保證金模型

保證金帳戶預設使用 `LeveragedMarginModel`。若要保留金融商品（instrument）固定的初始與維持保證金
百分比、而不依帳戶槓桿折減，改傳入 `StandardMarginModel`。

```python
from decimal import Decimal

from nautilus_trader.config import BacktestVenueConfig
from nautilus_trader.execution import MakerTakerFeeModel
from nautilus_trader.model import AccountType
from nautilus_trader.model import BookType
from nautilus_trader.model import OmsType
from nautilus_trader.model import StandardMarginModel

venue = BacktestVenueConfig(
    name="SIM",
    oms_type=OmsType.NETTING,
    account_type=AccountType.MARGIN,
    book_type=BookType.L1_MBP,
    starting_balances=["1_000_000 USD"],
    margin_model=StandardMarginModel(),
    fee_model=MakerTakerFeeModel(
        maker_rate=Decimal("0"),
        taker_rate=Decimal("0"),
    ),
)
```

`BacktestVenueConfig` 直接接受內建的 `StandardMarginModel` 與 `LeveragedMarginModel` 物件。高階
配置不會從 class-path 字串載入自訂保證金模型。

## 譯註

- 資金費用（funding）結算的事件鏈為 `FundingSettlement` → `PositionAdjusted: Funding` / `AccountState` → `Portfolio`（見頁內 mermaid）；個別事件型別的說明在 events/ 子目錄。
- 自訂保證金模型目前只能走低階 `BacktestEngine.add_venue()`（高階 `BacktestVenueConfig` 不從 class-path 載入）——與成交（fill）模型（fill model）的限制相同（見 fill-models 頁譯註）。
- EN @ `55c0e82053` 起三個範例皆傳入 `fee_model=MakerTakerFeeModel(...)`（自 `nautilus_trader.execution` 頂層 import）：低階範例帶 `0.001` 費率、兩個高階範例為 `0`，僅示範參數位置而非建議值；手續費模型（fee model）的費率歸屬語境（回測由模型計算、live 來自 venue 成交（fill））見 glossary 條目。
