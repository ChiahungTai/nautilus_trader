# Receipt：W1 instruments 家族 B 批（8 頁）

> 工單：docs-zh W1 對帳——instruments 家族 B · 2026-10-18
> 對照組：各頁 EN @ `b3fab0b184` → `55c0e82053`（家族全部 vs `b3fab0b184`，與 wave-plan drift 量一致）
> 頁清單：currency_pair（+10/-17）、equity（+8/-5）、futures_contract（+3/-4）、futures_spread（+5/-5）、index_instrument（+6/-2）、option_contract（+2/-4）、option_spread（+5/-5）、perpetual_contract（+2/-8）
> 各頁檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: <hash>`（blob 值見各頁檔頭；8 頁皆以 `git rev-parse 55c0e82053:<en>` 求得）

## 1. 逐節分類與處置（家族共同模式＋逐頁差異）

分類依模板：A＝機械；B＝新增段落（翻譯）；C＝語義改寫。🔴 節級就高：表格的費率欄刪除涉及 API/參數（C 從寧認定），整批從嚴。

### 家族共同模式（8 頁共享，一次定性）

| # | EN hunk 形態 | 分類 | 處置 |
|---|---|---|---|
| F1 | `maker_fee`／`taker_fee` 欄位表兩列刪除（7 頁；index_instrument 無此欄） | **C** | 各頁刪除對應兩列；譯註補一行 v2 變更說明（費率屬手續費模型（fee model）與 venue 成交（fill），指向 instruments 總覽頁「限制、保證金與費用」節）——與 instruments/index.md receipt（W2a 尾批 B）同一 v2 變更的家族落地 |
| F2 | `*Note: ...*` → `**Note**: ...`（斜體轉粗體；分號改句號拆兩句） | A | `*註：...；...*` → `**註**：Python 建構子使用 \`instrument_id\`。Rust 將同一值儲存為 \`id\`。`（粗體導語＋句號斷句，比照 instruments/index.md `**X**：` 粗體導語慣例；本批為此詞形首例） |
| F3 | `Representative adapters that ... include:` → `**Adapters that ... include**:`（粗體導語；刪 "Representative"） | A | 刪「代表性」、粗體導語化：`**建立或消費 X 金融商品（instrument）的 adapter 包括**：`（冒號在粗體外，比照 index.md 慣例；本批為此詞形首例） |

### 逐頁差異 hunk

| 頁 | hunk | 分類 | 處置 |
|---|---|---|---|
| currency_pair | Behavior 第二點斷句："; otherwise, it is `FX`" → ". If neither currency has crypto type, it is `FX`."（條件句式化，語義同） | A | 「；否則為 `FX`」→「。若兩種貨幣都不屬加密型別，則為 `FX`」 |
| currency_pair | `:::warning` → `:::note` 且整段改寫（舊：否定命令「不要只因為代號像貨幣就建模為 CurrencyPair」；新：正面命令「有日期期貨、交換合約與選擇權請用對應型別…即使代號看起來像貨幣對也一樣」） | **C** | 整段重譯為 :::note；導讀「本文警告」→「本文附註」、譯註「:::warning」→「:::note（v1 為 :::warning）」同步 |
| currency_pair | Rust 範例：import `instruments::{CurrencyPair, InstrumentAny}` → `instruments::CurrencyPair`；刪 `.maker_fee()`／`.taker_fee()`；刪尾行 `let instrument = InstrumentAny::CurrencyPair(btcusdt);` | C（code 逐字） | code block 逐字對齊 EN（機械 diff 驗證，見 §6） |
| currency_pair | Python 範例刪 `maker_fee=`／`taker_fee=` kwargs | C（code 逐字） | 同上 |
| currency_pair | Related guides：`../execution.md` → `../execution/`（頁面搬家） | A | zh 該連結原已指向 `execution/index.md`（提前常態化），零改動；已驗 `docs/concepts/execution/index.md` 存在於 55c0e82053、舊 `execution.md` 已不存在 |
| equity | `lot_size` 列 `whole‑share`（U+2011 不斷行連字號）→ `whole-share` | A | 純字元層變更；zh 譯「整股」不含連字號，零改動（已掃 8 頁均無 U+2011） |
| equity | 新增 `:::warning`：size precision 固定零、`RiskEngine` 拒絕超精度委託、碎股數量被拒 | B | 新譯；「拒絕」比照 corpus 先例（index.md「委託（order）會被拒絕（denied）」） |
| futures_contract | 新增 Behavior 點 "Prices can be zero or negative." | B | 新譯「價格可以為零或負。」（位置：反向計價點之後、整數口數點之前，依 EN 序） |
| futures_spread | 新增 Behavior 點：價差價格可零/負＋`RiskEngine` 對此類別接受非正價格 | B | 新譯（位置：整數口數點之後、腿資料點之前，依 EN 序） |
| futures_spread | IB adapter 列 `exchange‑defined`（U+2011）→ 連字號 | A | zh「交易所定義的期貨策略」不含連字號，零改動 |
| index_instrument | 刪 Behavior 點「參考用、不應提交委託」→ 新增 `:::warning`（語義強化："should not" → "is not a tradable contract. Do not submit orders against it"，並新增「改交易對應期貨或選擇權」指引） | **C** | 刪舊點＋整段新譯 warning（位置：Behavior 清單後、## 範例 前，依 EN）；譯註補 v2 升格說明 |
| option_spread | 新增 Behavior 點（同 futures_spread）＋ IB 列 U+2011 | B＋A | 同上對應處置 |
| perpetual_contract | Rust 範例刪 `.maker_fee()`／`.taker_fee()`；Python 範例刪對應 kwargs | C（code 逐字） | code block 逐字對齊 EN |

逐頁統計（邏輯變更單元，A/B/C 計數不含 F1-F3 家族重複項）：currency_pair A3 B0 C3（含 code）｜equity A1 B1 C1（F1）｜futures_contract A1 B1 C1｜futures_spread A2 B1 C1｜index_instrument A1 B0 C2（F2＋bullet→warning）｜option_contract A1 B0 C1｜option_spread A2 B1 C1｜perpetual_contract A1 B0 C2（含 code）。

## 2. C 類重譯要點（每節最易錯三件事）

1. **currency_pair 的 warning→note 改寫**：(a) admonition 型別變更——留 `:::warning` 即與 EN 語氣不符，且導讀／譯註的「警告」措辭成殘留，須三處同步；(b) 論證方向反轉——舊「不要只因為代號像貨幣對就…」（否定＋唯一原因條件）→ 新「請用對應型別…**即使**代號看起來像貨幣對**也一樣**」（正面命令＋讓步子句）；把 "including when" 譯成限制條件（「只有當」）即語義錯誤；(c) 清單詞序——舊「dated futures, swaps, or options」譯「日曆期貨」；新句首同一清單應回歸「有日期期貨」（本批從之，棄「日曆期貨」舊詞形——dated＝有日期，非日曆）。
2. **index_instrument 的 bullet→warning 升格**：(a) 舊 bullet 必須刪除——保留即同一陳述兩處出現（行為清單＋warning），EN 已明確搬移；(b) 新增句 "Trade the corresponding futures or option instrument instead" 不可漏——這是 v2 新指引（補出路），漏譯即資訊缺失；(c) 否定強度——"should not be used" → "is not a tradable contract. Do not submit orders against it."（從勸告升格為禁止），譯文「不是可交易合約。請勿對它提交委託（order）」須對應升格。
3. **費率欄／參數移除（F1，7 頁）**：(a) 表列＋code 兩處須同步清——殘留 `maker_fee=` kwargs 或 `.maker_fee()` 在 v2 已非有效建構參數，範例不可執行；(b) currency_pair 的 Rust 範例連帶刪 `InstrumentAny` import 與尾行包裹（code 內自洽，缺一即編譯錯）；(c) 譯註指向總覽頁——v1 讀者需知道費率去向（fee model／venue fill），與 index.md receipt 的家族敘事一致，避免各頁自創說法。

## 3. 新術語待辦（glossary 未收，禁自改——列此待主 session 處置）

| 術語 | 本批譯名 | 備註 |
|---|---|---|
| fractional share | 碎股（fractional share） | equity warning「碎股數量」；zh-TW 證券慣用語，建議入表（首現未括注——上下文自明，若入表則補括注） |

「數值表達式」詞形對照（工單點名）：本批 8 頁均未出現該詞（僅 synthetic_instrument.md:25 與 synthetics.md 譯註提及，均在本批外的其他工單管轄）——無需動作，留待 synthetic_instrument 批次統一為「運算式」（synthetics.md:230 已有建議）。

## 4. 待分流清單

**無**。EN 無內容移往他頁；execution.md → execution/ 為 EN 頁面搬家，zh 連結原已指向新址。費率內容為全 corpus 就地刪除（總覽頁已落地敘事），非搬移。

## 5. 未涵蓋變更

**零**。8 頁 × `git diff b3fab0b184..55c0e82053 -- <en>` 的每個 hunk 均已逐節處置（§1 家族表 F1-F3＋逐頁表全列）。無略過、無「只改 hash」段。

## 6. 驗證節錄（2026-10-18）

- 逐頁 diff：currency_pair +10/-17｜equity +8/-5｜futures_contract +5/-5｜futures_spread +5/-5｜index_instrument +7/-4｜option_contract +4/-5｜option_spread +5/-5｜perpetual_contract +4/-9（`git diff --numstat`）。
- code block 機械驗證：8 頁全部 fence 內容與 EN@55c0e82053 **逐字一致**（awk 抽出 + `diff -u`，8/8 IDENTICAL）。
- 欄位表結構驗證：8 頁欄位名序列與 EN 完全一致（欄名抽取 diff，8/8 MATCH）。
- 殘留掃描 `rg "maker_fee|taker_fee|InstrumentAny|代表性"` → 僅 7 行譯註（預期保留：v2 變更說明）＋currency_pair 譯註內 `InstrumentAny` 一處（預期）；「代表性」0 命中。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit=1，`[FAIL] 2 bare B-term occurrence(s)`，**兩筆均為 `concepts/events/order_updated.md`**（毛額（gross）／對帳（reconciliation）括注跨行容錯邊界）——本批 8 頁 **0 findings**（硬要求達成；corpus findings 歸因＝並行變更，非本批）。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit=1，`[FAIL] 1 broken link(s) of 1979`，broken 為 `concepts/events/order_updated.md -> ../../../../docs/concepts/events/order_fill_voided`——**非本批頁面**；本批 8 頁 0 broken。
- 硬 gate `--drift --en-ref` 依模板禁跑（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。8 頁預期自 drifted 轉入 clean。

## 7. 並行變更聲明

工作窗內 `git status --porcelain` 顯示大量並行修改（concepts/data/、concepts/events/、instruments/betting_instrument.md、binary_option.md 等）＝W1 其他批次 worker 工單產物，本工單未觸碰。兩 gate 的失敗項（term_gate 2 findings、link_check 1 broken）全數落在並行修改中的 `concepts/events/order_updated.md`（HEAD diff +20/-4，進行中狀態），非本批引入。本工單僅變更上列 8 頁＋本 receipt。

## 8. 模板反饋

1. **家族共同模式的批量定性**：多頁工單共享 hunk（本批 F1-F3）逐頁重複分類易失真——本 receipt 採「家族表一次定性＋逐頁表只列差異」，建議模板多頁版正式納入此結構。
2. **首批詞形先例的標記**：`**註**：` 與 `**建立或消費 X …的 adapter 包括**：` 由本批首創（EN 變更橫跨全 instruments 家族 12+ 頁，其餘頁仍在其他批次）——後續批次（crypto_* 家族、synthetic_instrument 等）應沿用本批詞形，建議主 session 收線時做家族一致性抽查（R5 對照範圍）。
