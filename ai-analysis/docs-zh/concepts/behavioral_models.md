# 行為模型（Behavioral Models）

> 原文：[docs/concepts/behavioral_models.md](../../../docs/concepts/behavioral_models.md) · 最後對齊 `55c0e82053`
> EN blob: `fd7066bd275d3d0802d2e01e04e5b34a31aae513`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁總覽改變或擴充 NautilusTrader 行為的可插拔（pluggable）模型：四大模型家族——成交（fill）模型（fill
model）（模擬限價成交（fill）資格、滑價與可選合成流動性）、手續費模型（fee model）（由委託（order）、成交（fill）、金融商品（instrument）與可選定價情境計算手續費）、延遲模型與保證金模型——的內建範例與適用邊界；模型物件如何經配置與 runtime API 供給（含 Python 兩條配置路徑的家族支援矩陣）；模型家族在 Rust 端的統一結構（`<Family>Model` trait → `<Family>ModelAny` enum → `<Family>ModelHandle`）；enum 派發與 trait 物件動態派發的派發邊界；以及原生模型的編譯期組合邊界——開源插件 crate 定義產物 ABI，但模型註冊與 runtime 載入不在此列。互補頁：fill-models（內建成交（fill）模型（fill model）清單與 book 型別影響）、accounts-and-margin（保證金模型）、simulation-modules（模擬模組）。

## 正文

本頁說明改變或擴充 NautilusTrader 行為的可插拔（pluggable）模型。

**行為模型（Behavioral models）**為系統所做的特定計算或決策供給規則。例如，成交（fill）模型（fill
model）決定模擬成交（fill）資格與流動性，而手續費模型（fee model）計算一筆成交（fill）的手續費。引擎透過定義的介面呼叫所配置的模型，因此使用者可以在不修改引擎或自己 strategy 的情況下變更這些規則。

模型以物件形式在配置中、或透過 runtime API 供給。使用者可以選用內建實作、配置其參數，或在模型家族與
API 支援之處供給自訂實作。此處「可插拔（pluggable）」指的是：使用者透過這些介面替換行為；[原生函式庫的
runtime 載入](#原生擴充邊界)是另一項獨立的能力。

## 模型家族

| 家族          | 控制內容                                                                     | 內建範例                                                   |
| ------------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------- |
| 成交（fill）  | 模擬限價成交（fill）資格、滑價與可選合成流動性。                                   | `DefaultFillModel`、`BestPriceFillModel`、`TwoTierFillModel`。 |
| 手續費        | 由委託（order）、成交（fill）、金融商品（instrument）與可選定價情境計算出的手續費。 | `MakerTakerFeeModel`、`FixedFeeModel`、`PerContractFeeModel`。 |
| 延遲          | 委託（order）提交、修改與取消的模擬延遲。                                           | `StaticLatencyModel`。                                     |
| 保證金        | 初始委託（order）保證金與維持部位（position）保證金。                               | `StandardMarginModel`、`LeveragedMarginModel`。            |

成交（fill）模型（fill model）的範圍，涵蓋從使用錄製的 book，到供給帶分層、部分成交（fill）、規模感知、
競爭感知、成交量敏感或市場時段行為的合成流動性。完整內建清單與 book 型別對成交（fill）模擬的影響，見
[成交（fill）模型（fill model）](../../../docs/concepts/backtesting/fill-models.md)頁。

手續費模型（fee model）還包括 `ProbabilityPriceFeeModel`、`CappedOptionFeeModel` 與
`TieredNotionalOptionFeeModel`，用於機率定價的金融商品（instrument）與選擇權手續費表。

`StaticLatencyModel` 會在各自配置的 insert、update 與 cancel 延遲之外，另加一個基礎延遲。[保證金模型](../../../docs/concepts/backtesting/accounts-and-margin.md#margin-models)決定金融商品（instrument）的保證金要求是否依帳戶槓桿折減。

成交（fill）模型與延遲模型控制的是模擬執行；它們並不決定 live venue 是否、或何時成交（fill）一張委託
（order）。模型行為作用於取用該模型的引擎或帳戶邊界；更換模型不會取代委託（order）狀態驗證、執行路由或
runtime 的其餘部分。

## 模擬模組

[模擬模組](../../../docs/concepts/backtesting/simulation-modules.md)為橫跨模擬交易所生命週期的行為，提供一個相關的擴充點。模組並不回答成交（fill）、手續費、延遲或保證金的計算，而是處理交易所狀態並回傳帳戶調整。內建的 FX 展期（rollover）與 CFD swap 模組使用此介面；自訂模組可透過相同的生命週期與確認（acknowledgement）合約擴充模擬行為。

## 供給實作

Rust 呼叫端可以實作模型家族的 trait，並透過其 runtime handle 傳入實作。Python 支援同時取決於**家族與配置
API**：

| 家族          | Python 端 `BacktestVenueConfig`                   | Python 端 `BacktestEngine.add_venue()`                   |
| ------------- | -------------------------------------------------- | --------------------------------------------------------- |
| 成交（fill）  | 內建模型物件。                                     | 內建模型或自訂 Python 成交（fill）模型（fill model）物件。     |
| 手續費        | 內建模型或自訂 Python 手續費物件。                     | 內建模型或自訂 Python 手續費物件。                            |
| 延遲          | `StaticLatencyModel`。                             | `StaticLatencyModel`。                                     |
| 保證金        | `StandardMarginModel` 或 `LeveragedMarginModel`。  | `StandardMarginModel` 或 `LeveragedMarginModel`。          |

自訂 Python 成交（fill）模型（fill model）實作[成交（fill）模型（fill model）協定](../../../docs/concepts/backtesting/fill-models.md#configuration)；自訂 Python 手續費模型（fee model）供給 `get_commission`，當其計算需要標的價格時，還可以提供 `get_commission_with_context`。引擎會在需要對應的決策或計算時呼叫這些方法。

## 模型家族結構

行為模型（Behavioral models）家族在模擬與執行兩側使用共同的表示：

- Rust `<Family>Model` trait 定義行為合約。
- 具體的 Rust 型別實作內建模型。
- `<Family>ModelAny` enum 列出核心內建模型與任何需要 enum 儲存的語言橋接，再透過明確的 enum 派發實作該
  trait。
- `<Family>ModelHandle` 儲存共享 trait 物件，runtime 元件據此接受 enum 變體之外、經連結的 Rust 實作。

受支援的具體內建模型以 PyO3 類別暴露，其[型別 stub 註解](../../../docs/developer_guide/rust.md#type-stub-annotations)是[產生的 Python 產物](../../../docs/developer_guide/rust.md#generated-python-artifacts)的輸入。回測配置直接接受這些具體模型物件，而不使用分離的模型配置與 factory 包裝器（wrapper）。

當核心 enum 變體會造成反向依賴時，adapter 專屬的模型改放在所屬的 adapter crate 中，低階 Rust 程式碼透過
對應的 handle 傳遞這些模型。

每個模型家族對 Python 的暴露都使用明確的橋接；依儲存邊界而定，這可以是一個 enum 變體，或一個經 handle
傳遞的 trait 實作。延遲與保證金配置在 Python 端僅接受內建模型。

## 派發邊界

| 形式                  | 接受的實作                   | 派發        | 角色                            |
| --------------------- | ---------------------------- | ----------- | ------------------------------- |
| 具體型別或泛型        | 單一具體實作                 | 靜態        | 模型內部與專門的呼叫端。        |
| `<Family>ModelAny`    | 宣告的內建模型與橋接變體     | enum 匹配  | 內建與橋接的配置或儲存。        |
| `<Family>ModelHandle` | 任何被接受的 Rust trait 實作 | trait 物件 | 共享 runtime 儲存與自訂型別。  |

`<Family>ModelAny` 使用 enum 派發；`<Family>ModelHandle` 透過 trait 物件使用動態派發，因此一個由 enum 轉換為 handle 的內建模型，在其 enum 匹配之前會先跨過一次 vtable。在避免 trait 物件派發有其效益之處，僅含內建模型的儲存會保持為 `<Family>ModelAny` 型別。

handle 沒有為內建模型另闢快速路徑；handle 採用較簡單的單一表示，因為沒有任何量測到的效能案例能正當化額外的變體與派發複雜度。

## 原生擴充邊界

開源[插件 crate](../../../docs/developer_guide/plugins.md)定義了產物 ABI，但模型註冊與載入宿主（host）不屬於本 repo。開源發布不提供 runtime 的原生模型插件；原生模型是在編譯期組合，並透過對應的 enum 或 handle 傳遞。

[模擬模組](../../../docs/concepts/backtesting/simulation-modules.md)在回測配置與 runtime 邊界使用這些表示。

## 譯註

- 「可插拔（pluggable）」已列入 glossary C 表——架構高頻詞自然化，本頁首現括注為許可的輔助。
- 「模擬模組」（simulation modules）譯名已定案：simulation-modules 頁已翻譯，並沿用「模擬模組」譯名。
- 原文同頁錨點 `[runtime loading of native libraries](#native-extension-boundary)` 已改指本文譯文標題錨點 `#原生擴充邊界`（譯文標題為中文、GitHub 式英文錨點不匹配；採 live/greeks 頁的中文錨點慣例）。
- 「CFD swap」的 swap 未入 glossary，且為模組家族名，保留英文不譯。
- 「錄製的 book」（recorded book）沿 fill-models 頁用語；「確認（acknowledgement）」括注跟隨原文英式拼法（glossary 拼法註記）。
- 「產物」（artifact）為 term_gate 碰撞詞（SKIP_ZH），機械 gate 跳過；本頁沿 plugins.md 先例自然化不逐次括注。
