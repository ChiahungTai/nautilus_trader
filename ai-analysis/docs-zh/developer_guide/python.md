# Python 開發慣例（Python）

> 原文：[docs/developer_guide/python.md](../../../docs/developer_guide/python.md) · 最後對齊 `4a842ceb46`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 的 Python 開發慣例——[rust.md](../../../docs/developer_guide/rust.md) 的 Python 對版：PEP-8 的遵循與偏離（`is None` 檢查而非真值判定（truthiness））、型別提示（type hint）與 docstring 規格（NumPy 格式＋祈使語氣）、PyO3 繫結（binding）下 property 與方法的取捨、Python live 節點的回呼（callback）路由——其 runtime 不變量（invariant）是 Tokio worker 執行緒不執行 Python 程式碼——以及測試命名與 Ruff lint。與 coding_standards.md 的分工：那頁是跨語言基準，本頁是 Python 特有的慣例與邊界。

## 正文

[Python](https://www.python.org/) 程式語言用於 NautilusTrader 大多數面向使用者的程式碼。Python 提供豐富的函式庫與框架生態系，非常適合 strategy 開發、資料分析與系統整合。

## 程式碼風格

### PEP-8

程式碼庫大致遵循 PEP-8 風格指南。一個顯著的偏離是：對於集合以外的一切，並不總是利用 Python 真值判定（truthiness）來檢查參數是否為 `None`。

依 [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)，當有可能傳入預期外的物件、導致非預期的真值判定（truthiness）求值（可能造成邏輯錯誤類的 bug）時，不鼓勵以真值判定（truthiness）檢查參數是否為／不是 `None`。

> *"Always use if foo is None: (or is not None) to check for a None value. E.g., when testing whether a variable or argument that defaults to None was set to some other value. The other value might be a value that's false in a boolean context!"*

:::note
使用真值判定（truthiness）檢查空集合（例如 `if not my_list:`），而不是明確與 `None` 或空值比較。
:::

對於程式碼庫在沒有明顯理由之處偏離 PEP-8，我們歡迎所有回饋。

### 型別提示（type hints）

所有函式與方法簽名*必須*包含型別註解：

```python
def __init__(self, config: EMACrossConfig) -> None:
def on_bar(self, bar: Bar) -> None:
def on_save(self) -> dict[str, bytes]:
def on_load(self, state: dict[str, bytes]) -> None:
```

**Union 語法**：可選型別使用 PEP 604 union 語法：

```python
# Preferred
def get_instrument(self, id: InstrumentId) -> Instrument | None:

# Avoid
def get_instrument(self, id: InstrumentId) -> Optional[Instrument]:
```

**泛型型別**：可重用的函式與 class 使用 Python 3.12 型別參數語法：

```python
def first[T](values: list[T]) -> T:
    return values[0]
```

### Docstring

整個程式碼庫使用 [NumPy docstring 規格](https://numpydoc.readthedocs.io/en/latest/format.html)。必須一致遵循，文檔才能正確建置。

**Python** docstring 應以**祈使語氣（imperative mood）**撰寫——例如 *"Return a cached client."*

此慣例與 Python 生態系的主流風格一致，讓產生的文件對終端使用者而言自然。

#### 私有方法

不要為私有方法（以 `_` 為前綴）加上 docstring：

- docstring 會產生面向公眾的 API 文件。
- 私有方法上的 docstring 會錯誤暗示它們屬於公開 API。
- 私有方法是實作細節，本就不打算提供給終端使用者。

可接受 docstring 的例外：

- 邏輯非平凡、多步驟或含重要邊界情況的非常複雜的方法。
- 因複雜度而需要詳細參數或回傳值文件的方法。

私有方法需要脈絡時（如棘手的前置條件或副作用），偏好在相關邏輯附近用簡短的行內註解（`#`），而不是 docstring。

### Property 與方法（PyO3 繫結（binding））

透過 PyO3 將 Rust 型別暴露給 Python 時，依呼叫端所傳達的語意選擇 `#[getter]`（property）或普通方法，而不是依值是否會變化：

- **Property（`#[getter]`）**：對當前狀態的廉價、無副作用、屬性式視圖。純量欄位、判斷述詞（predicate）與輕量衍生值屬於此類——即使它們在物件生命週期中會變化。
  範例：`status`、`side`、`quantity`、`price`、`is_open`、`has_inputs`、`realized_pnl`、`venue_order_id`。
- **方法（不加 `#[getter]`）**：動作、變動、非平凡工作、配置（allocation）／複製、I/O，或任何需要參數的呼叫。
  範例：`apply(fill)`、`unrealized_pnl(price)`、`calculate_pnl(...)`。
- **灰色地帶（偏好方法）**：每次呼叫都會克隆或配置（allocate）一個集合的 getter。使用方法向呼叫端示意其成本。
  範例：`events()`、`adjustments()`、`client_order_ids()`、`trade_ids()`。

## Python live 回呼（callback）路由

Python live 節點維持一條 runtime 不變量（invariant）：Tokio worker 執行緒在即時交易（live trading）期間不執行 Python 程式碼。

> Tokio worker threads do not run Python code during live trading.

`LiveNode::py_run` 在 Rust async runtime 運行期間釋放 GIL。必須觸發 Python 的 worker 端工作，使用既有的 live runner 事件 channel，而不是在 worker 上呼叫 `Python::attach`。計時器回呼（callback）使用時間事件 channel。runner 在啟動緩衝與主 select 迴圈期間排空該 channel，之後在 live 事件迴圈執行緒上執行回呼（callback）。

這條路徑是無法避免的使用者 Python 回呼（callback）工作的邊界，不是把 adapter、供應商、資料或執行邏輯搬進 Python 的地方。Python adapter 模組配置 Rust adapter 並註冊 factory；Rust 擁有 adapter 的操作。若 worker 端的 Rust 工作需要 Python 回呼（callback），透過隸屬 live runner 的特定事件型別路由。

> It is not a place to move adapter, provider, data, or execution logic into Python.

新增涉及 Python 的 live 程式碼時：

- 偏好既有的 runner 事件 channel。
- 回呼（callback）主體保持簡短，因為它們在 live 事件迴圈上同步執行。
- 在 Python 即時交易（live trading）中，不要從 Tokio worker task 呼叫 `Python::attach`。
- 不要為了配合回呼（callback）路由而在 Python 中加入 adapter 業務邏輯。

### 測試命名

使用能說明情境的描述性名稱。測試保持為帶型別註解的 pytest 自由函式（free function）：

```python
def test_write_and_query_option_greeks_round_trip() -> None: ...


def test_catalog_loaded_greeks_reach_on_option_greeks() -> None: ...


def test_backend_session_rejects_zero_chunk_size() -> None: ...
```

### Ruff

[Ruff](https://astral.sh/ruff) 用於對程式碼庫做 lint。其規則配置在 `python/pyproject.toml`，ignore 的理由通常以註解說（Tutorial / How-to guide / Explanation / Reference）明。

## 譯註

1. 語氣對比：Rust 文件註解依 [rust.md](../../../docs/developer_guide/rust.md) 採陳述語氣（indicative mood，"Returns..."），Python docstring 依本頁採祈使語氣（imperative mood，"Return..."）——兩者各自對齊所在生態系的主流風格，非矛盾。
2. 本頁無 v1 殘留（rg `nautilus_trader\.(model|common)\.` 無命中）。
3. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：truthiness 譯「真值判定（truthiness）」、type hint 譯「型別提示（type hint）」、free function 譯「自由函式（free function）」建議 B 類；docstring、stub、factory、channel、worker、runner、GIL、predicate 依機械規則或生態慣例保留英文；allocation／allocate 譯「配置（allocation）」；live runner／live 事件迴圈中的 live 依 glossary A 類保留。
