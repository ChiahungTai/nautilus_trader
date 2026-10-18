# value types 算術邊界（mech-4）

> **讀者**：排查「算術結果怪／精度不符／溢出崩潰」、或評估「改 core 型別誰受影響」的人。
> **定位**：callstack-plan mech-4——精度／溢出行為的底層不變量（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours value-types tour](../../../.tours/archived/value-types.tour)（Findings #17 來源）、[docs/concepts/value_types.md](../../../docs/concepts/value_types.md)（行為契約；import 路徑仍 v1）、[crates/model/AGENTS.md](../../../crates/model/AGENTS.md)（fixed-point 所在 crate）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `Price::py_new()`／`Money`／`Quantity` 同構 | Python 建構 | 策略層／adapter 解析 venue 資料（Err 轉 PyErr 可捕捉） |
| `Price::new()`（Rust panic 版） | 程式碼直構 | 引擎內部建值——驗證失敗直接 panic |
| `Price::from_raw()` 家族 | raw 直構 | Arrow decode／FFI／序列化回填——spurious-bits 檢查被註解 |
| `Price::from_decimal_dp()`／`from_mantissa_exponent()` | Decimal／整數邊界 | venue 科學記號字串、`FromStr`、fee 計算 |
| `+`／`-` 運算子（Add/Sub impl） | 算術消費 | matching engine 填單累加、portfolio 聚合——**溢出即 panic** |
| `checked_add()`／`checked_sub()` | Option 算術 | portfolio／accounts／Python `__add__`——溢出返 None |
| `Position::handle_*_order_fill()` | f64 裡世界 | PnL 計算——fixed→f64→fixed 穿越邊界 |

**環境警語**：
- ⚠ **fixed-point 不在 crates/core**——真身在 `crates/model/src/types/fixed.rs`（plan 錨點寫 crates/core 是偏差）；`nautilus_core` 只貢獻 correctness 驗證函式（`check_in_range_inclusive_f64`）。
- ⚠ 預設 build＝標準精度（`FIXED_PRECISION=9`、raw 為 i64/u64、`PRICE_MAX`≈9.2e9）；`high-precision` feature 切成 16 位／i128-u128（defi feature 隱含開啟）——**同一份程式碼兩種可表示範圍**（Arrow catalog 已統一存 Decimal128(38,16)：標準精度 build decode 縮回時殘位即 Err，見場景 7）。
- ⚠ 兩種 rounding 並存：f64 邊界 `f64::round()`＝**half-away-from-zero**（fixed.rs 測試 1464-1472 實證）；Decimal 邊界 `bankers_round()`＝**half-to-even**。同一值走不同構造路徑可差一個最小刻度。
- ⚠ Position 內部是 f64（`signed_qty`／`avg_px_open` position.rs:78/95）——「算不準」先確認在哪一層：Money 邊界內才是 fixed-point 保證。
- ⚠ `from_raw` 家族的 spurious-bits 驗證整段被註解（`TODO: Enforce ... in v2`，price.rs:245／quantity.rs:245／money.rs:240）——上游需自知防腐（帳戶層 `normalized()` 補償，見場景 3）。

## 2. 主 call stack

### 場景 1：f64 構造入口——Price 從 Python 層誕生

```
Price::py_new() crates/model/src/python/types/price.rs:51  # Python __new__→new_checked；Err 轉 PyErr（策略層可捕捉）
└── Price::new_checked() crates/model/src/types/price.rs:188  # 三段驗證：值域→精度上限→f64 轉 raw
    ├── check_in_range_inclusive_f64() crates/core/src/correctness.rs:627  # [PRICE_MIN,PRICE_MAX] 夾擊（隱含 finite 檢查）
    ├── check_fixed_precision() crates/model/src/types/fixed.rs:201  # precision 上限（defi=18／標準=9；Err 面）
    └── f64_to_fixed_i64() crates/model/src/types/fixed.rs:788  # .round()=half-away-from-zero；縮放溢出走 expect panic
```

（Rust 側 `Price::new()` price.rs:218 只是 `new_checked().expect_display(FAILED)` 的 panic 包裝；Money/Quantity 同構：money.rs:174／quantity.rs:155。）

### 場景 2：from_raw 直構——spurious-bits 驗證被註解的入口

```
Price::from_raw() crates/model/src/types/price.rs:229  # raw 直構：range assert＋精度 panic；spurious-bits 檢查整段註解
├── check_fixed_precision() crates/model/src/types/fixed.rs:201  # precision 超限在此展開為 panic（expect_display）
└── check_fixed_raw_i64() crates/model/src/types/fixed.rs:467  # spurious-bits 檢查——from_raw 未接線（TODO: Enforce in v2）
    └── should_skip_validation() crates/model/src/types/fixed.rs:306  # precision≥FIXED_PRECISION 一律跳過（無位可驗）
```

（Money::from_raw money.rs:217 反向委託 from_raw_checked:229；三型別的 TODO 註解位置：price.rs:245／quantity.rs:245／money.rs:240。）

### 場景 3：帳戶層的 normalized 防禦——上游補償驗證缺口

```
Account::try_update_commissions() crates/model/src/accounts/base.rs:193  # commission 累加——因 from_raw 不強制 canonical 而防禦
├── Money::normalized() crates/model/src/types/money.rs:301  # 剝 sub-scale bits 回合法倍數（TODO 明言 v2 才移除）
│   └── correct_raw_i64() crates/model/src/types/fixed.rs:588  # 修至最近合法倍數（half-away-from-zero）
└── Money::checked_add() crates/model/src/types/money.rs:336  # Option 面（None=溢位／混 scale）；currency 不合走 assert panic
```

### 場景 4：Decimal 邊界——banker's rounding 與 commission 計算

```
PerContractFeeModel::get_commission() crates/execution/src/models/fee.rs:318  # per-contract commission：三乘全在 Decimal 世界
├── Money::as_decimal() crates/model/src/types/money.rs:421  # raw 縮至 currency precision→Decimal
│   └── scaled_raw_to_decimal() crates/model/src/types/fixed.rs:253  # 96-bit mantissa 溢位→拆 whole+fraction 防 panic
├── Quantity::as_decimal() crates/model/src/types/quantity.rs:410  # quantity 側同構轉換
└── Money::from_decimal() crates/model/src/types/money.rs:462  # Decimal 回填 raw（此邊界起恢復 fixed 保證）
    └── mantissa_exponent_to_fixed_i128() crates/model/src/types/fixed.rs:694  # 純整數核心（Money/Price/Quantity 三型別共用）
        └── bankers_round() crates/model/src/types/fixed.rs:658  # round-half-to-even——與 f64 邊界 .round() 並存點
```

### 場景 5：引擎填單算術——崩潰面三型並存

```
OrderMatchingEngine::apply_fills() crates/execution/src/matching_engine/mod.rs:4559  # 市價單逐檔填單迴圈（leaves 上限）
├── Quantity::saturating_sub() crates/model/src/types/quantity.rs:334  # quantity−total_filled：負→鉗 0＋log::warn
├── Quantity::from_raw() crates/model/src/types/quantity.rs:231  # reduce-only 目標量 raw 直構回包
└── Quantity::add() crates/model/src/types/quantity.rs:700  # total_filled.add() 累加：impl Add for Quantity（非 :789 的 Add<f64>）——溢位 expect panic
```

（同函式內 matching_engine/mod.rs:4686-4687、4704-4705 有兩處 inline `raw.checked_add(...).expect("Overflow ...")`——panic 面直寫在引擎層。）

### 場景 6：Position 的 f64 裡世界——PnL 計算邊界

```
Position::handle_buy_order_fill() crates/model/src/position.rs:503  # fill 進場：fixed→f64→fixed 完整穿越
├── Price::as_f64() crates/model/src/types/price.rs:428  # raw/FIXED_SCALAR（標準版 428；high-precision 雙胞胎 411；defi 精度>16 panic）
├── Position::calculate_pnl_raw() crates/model/src/position.rs:1081  # qty×multiplier×points——純 f64（無精確保證層）
├── Position::calculate_pnl() crates/model/src/position.rs:1120  # Err→log::error＋Money::zero（靜默 fallback）
└── Money::new() crates/model/src/types/money.rs:207  # f64 PnL 包回 fixed-point——重入邊界
```

（賣向對稱 `handle_sell_order_fill` position.rs:555；`avg_px_open` 計算錯誤 fallback 到 `last_px`：position.rs:1013-1019。）

### 場景 7：Arrow decode——Decimal128(38,16) 精確儲存與 build 精度邊界

```
decode_required_decimal_price() crates/serialization/src/arrow/mod.rs:800  # required 版入口：null 即 Err（EncodingError Err 面）
└── decode_decimal_price() crates/serialization/src/arrow/mod.rs:779  # nullable 版：null→PRICE_UNDEF sentinel（precision 0）原樣回
    ├── decimal_to_price_raw() crates/serialization/src/arrow/mod.rs:730  # Decimal128 i128→PriceRaw 轉接（field/row 錯誤訊息包裝）
    │   └── decimal_to_raw() crates/serialization/src/arrow/mod.rs:746  # 標準精度 build：scale-16 除以 10^7 縮回 raw——殘位即 ParseError（fail-closed，無修正）
    └── Price::from_raw_checked() crates/model/src/types/price.rs:273  # raw bounds 檢查（Err 非 panic）
```

（儲存已從 FixedSizeBinary(8/16) raw 換代為統一 Decimal128(38,16)——`FIXED_DECIMAL_PRECISION=38`／`FIXED_DECIMAL_SCALE=16`（arrow/mod.rs:127-128），encode 側 `validate_encode_precisions`（:240）擋超量綱精度。前代的髒 raw「修正」鏈（`get_corrected_raw_price`→`correct_price_raw`→`correct_raw_i64`）已退出 Arrow decode——decimal 精確縮放無浮點誤差可修，殘位直接 Err；`correct_*` 家族仍存於 fixed.rs 供上游自衛（帳戶層 `normalized()`，見場景 3）。）

### 場景 8：顯示層——Display 格式化與 precision 語義

```
Price::fmt() crates/model/src/types/price.rs:845  # Display impl（`impl Display for Price` price.rs:844）：precision>16 印 raw；否則走 Decimal 字串
└── Price::as_decimal() crates/model/src/types/price.rs:439  # raw 縮至 precision——顯示層的真相來源
    └── scaled_raw_to_decimal() crates/model/src/types/fixed.rs:253  # 96-bit 邊界 fallback（whole+fraction 拆算）
```

（`PartialEq::eq()` price.rs:628 只比 raw——precision 不參與相等；Hash price.rs:621 同只 hash raw。Money 的 Display 帶 currency：money.rs:718。）

## 3. 分層敘事

- **構造層**：一顆 Price 的誕生有三條路，驗證強度不同——`new_checked`（f64 入口，值域＋精度＋有限性全驗）、`from_raw`（raw 直構，range assert 但 spurious-bits 檢查被註解）、`from_decimal` 家族（banker's rounding 純整數路徑）。同一個「1.005」經 f64 路徑（half-away→1.01）與 Decimal 路徑（banker's→1.00）可差一個刻度——**排查精度異常先問資料走哪條路進來**。
- **fixed.rs 層**：所有路徑收斂到「raw＝值×10^FIXED_PRECISION 的整數」。`FIXED_PRECISION` 由 feature 決定（9 或 16），`POWERS_OF_10` 查表免 runtime 次方。`check_fixed_raw_*` 是唯一驗 raw 合法性的函式，但 `from_raw` 家族沒接（TODO v2）——目前只有測試與上游自製防禦在用。
- **算術層**：raw 對 raw 整數運算（無精度損耗），precision 取兩運算元最大值。三種崩潰面並存：運算子 `+`/`-` 溢出 panic（fail-loud 主面）、`checked_*` 返 None（可恢復面）、`saturating_sub` 鉗 0＋warn（靜默面）。跨型別運算（Price+Decimal、Price+f64）**離開 fixed 世界**——結果是 Decimal/f64，精度保證就此斷線。
- **Position 層**：fill 進場時 `last_px.as_f64()` 把 fixed 降級成 f64，PnL 全程 f64 計算後才 `Money::new()` 包回 fixed——**中間過程無精確保證**（docs 明言）。此設計換速度；對帳差一分錢時優先查這層的 rounding 累積。
- **Python 縫**：py 面建構走 `new_checked`（ValueError 可捕捉）；`__add__` 走 `checked_add` 回 `ArithmeticError::Overflow`（python/types/price.rs:98-109）——**Python 面不會因算術溢出崩進程**，與 Rust `+` 的 panic 形成語言面斷層。
- **序列化層**：Arrow catalog 統一存 Decimal128(38,16)（`FIXED_DECIMAL_PRECISION`／`FIXED_DECIMAL_SCALE`，arrow/mod.rs:127-128）；encode 前精度上限由 `validate_encode_precisions`（arrow/mod.rs:240）擋（>16 即 Err），decode 走精確 decimal 縮放——標準精度 build 的殘位（scale-16 尾 7 位非零）直接 ParseError，不修正、fail-closed；sentinel（PRICE_UNDEF）以 precision 0 走 `from_raw_checked` 回填。注意 Display/serde 走字串（`to_string()` round-trip 經 FromStr→Decimal 邊界）。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | rounding | 位置 |
|---|---|---|---|
| f64→raw（構造） | `.round()`×10^p，checked_mul 補零 | half-away-from-zero | crates/model/src/types/fixed.rs:788（i64）／:813（i128） |
| Decimal→raw（from_decimal 家族） | mantissa 純整數縮放 | **banker's**（half-to-even） | crates/model/src/types/fixed.rs:694→:658 |
| raw→f64（as_f64） | raw/FIXED_SCALAR（>2^53 有損） | 無（截斷） | crates/model/src/types/price.rs:411／:428 |
| raw→Decimal（as_decimal） | 縮 scale→from_i128_with_scale | 無（96-bit 溢位拆 whole+fraction） | crates/model/src/types/fixed.rs:253 |
| Price±Decimal／f64 | widening 離開 fixed 世界 | —（結果非 value type） | crates/model/src/types/price.rs:709-763 |
| Position PnL | fixed→f64 計算→Money::new 回 fixed | f64 浮點誤差累積 | crates/model/src/position.rs:515-543 |
| Arrow Decimal128→raw | scale-16 i128 精確縮放（標準 build 除 10^7）；殘位即 Err | 無（exact decimal，不修正） | crates/serialization/src/arrow/mod.rs:746 起；常數 :127-128 |
| serde 字串往返 | Display→FromStr（經 Decimal 邊界） | banker's（回程） | crates/model/src/types/price.rs:785-802 |

## 5. 不變量與陷阱

- 🟡 **兩種 rounding 並存且 doc 與 code 矛盾**：`f64_to_fixed_i64` 的 doc comment 宣稱「IEEE 754 round half to even」（fixed.rs:770），實作 `.round()` 是 half-away-from-zero——fixed.rs:1464-1472 測試實證（1.45→1.5、1.445→1.45，banker's 應得 1.4/1.44）。混用兩邊界的同一值可差一個最小刻度。
- 🟡 **spurious-bits 驗證全面註解**（price.rs:245／quantity.rs:245／money.rs:240 三處 `TODO: Enforce ... in v2`）：非法 raw（非 scale 倍數）可無聲進入系統；帳戶層被迫自帶 `normalized()` 防禦（base.rs:194 TODO 明言因果）。上游新消費端不知此缺口會直接吃髒值。
- 🟡 **PnL 計算錯誤靜默為 0**：position.rs:533-536／583-588 `unwrap_or_else(log::error → 0.0)`、calculate_pnl:1122-1125 fallback `Money::zero`——PnL 錯誤不 crash，以 0 入帳，對帳時才會發現（靜默腐敗面，與 crash-only 哲學衝突的例外點）。
- 🟡 **saturating_sub 鉗位只 warn**（quantity.rs:334-344）：matching engine 用它做 leaves 上限（mod.rs:4676-4679）——欠量情境静默變 0 填單，僅 log::warn 一行。
- 🟡 **portfolio 聚合溢出吞掉**：checked_add_money 溢位→`log::error`＋None（portfolio.rs:3068-3085）——聚合報表缺項而非失敗。
- 🟢 **溢出即崩潰主面成立**：value type 運算子 `+`/`-` 一律 `checked_*.expect` panic（price.rs:690/703、money.rs:606/624、quantity.rs:705/730）、f64 構造縮放溢出 panic（fixed.rs:795 等）——量化鐵律「算術溢出零容忍」在型別層兌現。
- 🟢 **相等只比 raw**：`PartialEq::eq` price.rs:628、Hash price.rs:621——「1.23」（precision 2）與「1.230」（precision 3）相等且同 hash；precision 純顯示屬性（docs 同宣稱，已實證一致）。
- 🟢 **混 scale 防護**：`checked_add/sub` 先過 `raw_scales_match`（fixed.rs:233）——defi 18dp raw 與 9dp raw 混算返 None 而非產錯值。
- 🟢 **Money currency 不合是 panic 不是 Err**（money.rs:336-339 assert_eq）——型別系統違例視為 bug 非可恢復條件；portfolio 側先自查幣別避免觸發（portfolio.rs:3069）。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| fixed 常數 | `FIXED_PRECISION`／`FIXED_SCALAR`／`MAX_FLOAT_PRECISION` | crates/model/src/types/fixed.rs:87-91／:122-133／:192 |
| fixed 驗證 | `check_fixed_precision`／`check_fixed_raw_i64`／`should_skip_validation` | crates/model/src/types/fixed.rs:201／:467／:306 |
| fixed 轉換 | `f64_to_fixed_i64`／`bankers_round`／`mantissa_exponent_to_fixed_i128` | crates/model/src/types/fixed.rs:788／:658／:694 |
| fixed 轉換 | `scaled_raw_to_decimal`／`correct_raw_i64`／`correct_price_raw` | crates/model/src/types/fixed.rs:253／:588／:623 |
| fixed scale | `raw_scales_match` | crates/model/src/types/fixed.rs:233 |
| correctness | `check_in_range_inclusive_f64` | crates/core/src/correctness.rs:627 |
| Price 構造 | `new_checked`／`new`／`from_raw`／`from_raw_checked` | crates/model/src/types/price.rs:188／:218／:229／:273 |
| Price Decimal | `from_decimal_dp`／`from_decimal`／`from_mantissa_exponent` | crates/model/src/types/price.rs:468／:507／:521 |
| Price 算術 | `checked_add`／`add`（panic 面）／`eq` | crates/model/src/types/price.rs:334／:685／:628 |
| Price 轉出 | `as_f64`／`as_decimal`／`fmt` | crates/model/src/types/price.rs:428（hp 版 :411）／:439／:845（Display） |
| Quantity | `new_checked`／`from_raw`／`checked_add`／`saturating_sub`／`add`／`fmt` | crates/model/src/types/quantity.rs:155／:231／:290／:334／:700／:889 |
| Money | `new_checked`／`new`／`from_raw`／`from_raw_checked`／`normalized`／`checked_add`／`add`／`from_decimal`／`as_decimal`／`fmt` | crates/model/src/types/money.rs:174／:207／:217／:229／:301／:336／:596／:462／:421／:718 |
| Python 縫 | `py_new`／`__add__` | crates/model/src/python/types/price.rs:51／:98 |
| Position | `handle_buy_order_fill`／`calculate_pnl_raw`／`calculate_pnl`／`try_calculate_pnl` | crates/model/src/position.rs:503／:1081／:1120／:1108 |
| 引擎消費 | `apply_fills`（OrderMatchingEngine） | crates/execution/src/matching_engine/mod.rs:4559 |
| fee | `get_commission`（PerContractFeeModel） | crates/execution/src/models/fee.rs:318 |
| 帳戶 | `try_update_commissions` | crates/model/src/accounts/base.rs:193 |
| portfolio | `checked_add_money` | crates/portfolio/src/portfolio.rs:3068 |
| Arrow | `decode_required_decimal_price`／`decode_decimal_price`（quantity 同構 `decode_required_decimal_quantity`／`decode_decimal_quantity`）／`decimal_to_price_raw`／`decimal_to_raw`／`extract_column`／`validate_encode_precisions`／`FIXED_DECIMAL_PRECISION`／`FIXED_DECIMAL_SCALE` | crates/serialization/src/arrow/mod.rs:800／:779／:841／:820／:730／:746／:1454／:240／:127-128 |
