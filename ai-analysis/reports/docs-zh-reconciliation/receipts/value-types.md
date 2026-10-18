# Receipt：concepts/value_types.md（RC7 單頁）

> 工單：docs-zh 對帳——單頁 · 2026-10-18
> 對照組：`docs/concepts/value_types.md` @ `a369dfd5b2` → `55c0e82053`（`git diff a369dfd5b2..55c0e82053`，56 insertions／45 deletions，drift 101 行）
> 譯文：`ai-analysis/docs-zh/concepts/value_types.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 2dd0c73c9ac21e8aa1c8b402312daa2e6b91d8ae`
> 本頁性質：固定精度數值型別頁——精度語義逐字核對（工單紅字要求）；術語與 positions「數值精度」節、portfolio 對齊

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro（NautilusTrader provides…） | A | EN 無 diff，沿用 |
| 2 | Overview（型別表） | A | EN 無 diff，沿用 |
| 3 | Immutability | C | 重譯：首句加範圍限定詞 **In Python,**（舊句為全稱宣稱）；blockquote 引文同步新 EN 句；code import 改頂層 `from nautilus_trader.model import Quantity`（機械） |
| 4 | Arithmetic operations intro | A | EN 無 diff，沿用 |
| 5 | Same-type binary operations | C | 重譯：解釋段由單段改寫為「lead 句＋兩 bullet」——首句主張反轉「不回傳原始型別」→「**回傳 `Decimal`**，因結果維度語義不同」；「價格平方／無因次比值」兩例各成一條 bullet；code：import 頂層化＋`print(type(...))` 註解改完整模組路徑 `<class 'nautilus_trader.model.Price'>`（機械） |
| 6 | Unary operations | A | 僅 code 變更：頂層 import（`Currency, Money, Price, Quantity`）、`USD = Currency.from_str("USD")` 取代 `model.currencies` 匯入、三處 type repr 註解改完整模組路徑——逐字套用 |
| 7 | Mixed-type operations | A | 句構拆分同義（「一般原則是…拓寬：」→「運算向更通用的型別拓寬。」兩句），譯文跟隨句構；code：stdlib 與 nautilus import 間加空行（機械） |
| 8 | Precision handling intro | C | 重譯：**新事實**——「每型別儲存 precision 欄位」改為「`Price`／`Quantity` 儲存明確 `precision` 欄位，`Money` 則使用其貨幣的精度」（三型別精度來源分流）；主語「The types have no…」照譯 |
| 9 | Fixed-point representation | C | 重譯：①「`precision` 欄位追蹤」→「精度追蹤」（呼應 #8 Money 無欄位事實）；② bold 敘述重構——「**Precision and identity**：相等結論在前、原則（controls display, not identity）在後」，句序照新 EN；③「**Market data serialization**：」短標題形＋改寫（metadata 儲存主語＝檔案、解碼主語＝讀取端）；④ `:::note`→`:::warning` 且「should not consolidate」→「**Do not** consolidate」（祈使禁止）——譯「不得整併」；code import 頂層化（機械） |
| 10 | Arithmetic precision | A | 僅 code import，套用 |
| 11 | Type-specific constraints > Quantity | A | 僅 code import，套用 |
| 12 | Type-specific constraints > Money | A | prose 加 bold（require **matching currencies**）→ 譯文「**貨幣相符**」加粗；code：`Currency.from_str` × 2——逐字套用 |
| 13 | Common patterns > Accumulating values | A | 僅 code 變更（頂層 import＋`Currency.from_str`），套用 |
| 14 | Common patterns > Converting to other types | A＋B | code import 套用；**新增段落全新翻譯**：float 轉換精度上限——16 個小數位上限／精度 17 或 18 時 `float()`、`as_double()` 與帶 `float` 運算元的算術拋 `ValueError` 而非捨棄額外位數／精度 16（含）以下仍可能捨入（float 約 16 位有效數字）／精確值走 `as_decimal()` |
| 15 | Common patterns > Creating from strings | A | code import 排序（`Money, Price, Quantity`），套用 |
| 16 | （zh 專屬）導讀／譯註 | — | 導讀精度子句補「`Money` 精度跟隨貨幣；float 轉換精度上限 16 個小數位」；譯註第一條整條改寫（舊註記「原文用深層 import」已被 EN 反轉——見 §8 模板反饋）；新增第三條：float 上限與 positions「數值精度」節（`defi` feature 下 17/18 位小數轉 `f64` panic）同源交叉引用 |

統計：C 4 節（#3、5、8、9）；B 1 節（#14 新增段）；A 11 節（#1、2、4、6、7、10、11、12、13、15＋#14 的 code 元件）。EN 全域將 11 個 code block 的深層 import 改為 v2 頂層 import 並以 `Currency.from_str()` 取代 `model.currencies`——ZH 11 個 python block 已逐字驗證與 EN 全等（見 §6）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#3 Immutability**：① "In Python," 是範圍限定詞——漏譯會把不可變宣稱擴大為跨語言全稱；② bold **immutable** 是 EN 刻意強調，須保留；③ blockquote 引文（zh 頁慣例引 EN 關鍵句）須同步新 EN 句首。
- **#5 Same-type binary**：① 舊譯首句「這些運算**不回傳原始型別**」→ 新 EN「這些運算**回傳 `Decimal`**」——正面陳述回傳型別，照新句譯勿沿用舊句構；② 兩個維度例子從合句改 bullet，結構須跟隨（逐例一條）；③ `print(type(result))` 註解是完整模組路徑輸出 `<class 'nautilus_trader.model.Price'>`，逐字核對。
- **#8 Precision intro**：① 核心新事實＝精度來源分流：`Price`／`Quantity` 有明確 `precision` 欄位、**`Money` 用貨幣精度**——漏譯即回歸舊語義（三型別皆有欄位），且與 #9 的 "The precision tracks"（去欄位化）互為呼應；② 否定句「這些型別沒有『未指定』的精度」主語是 types 不是單一型別；③ "carries a precision"≠"stores a precision field"——攜帶精度≠儲存欄位。
- **#9 Fixed-point**：① 「精度追蹤」不可回譯成「`precision` 欄位追蹤」（EN 已去欄位化，與 Money 無欄位一致）；② bold 重構後句序＝先結論（相等）後原則（控制顯示）——「精度與相等性」標題形照新 EN；③ `:::note`→`:::warning` 是警示升級＋祈使句 "Do not consolidate"——譯「不得整併」，沿用舊譯「不應整併」會弱化新語義。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 新術語 | 本頁譯名 | 建議 |
|---|---|---|
| numeric tower | 數值塔（numeric tower） | 既有首現括注（本頁先前已存在，非本次引入）；Python 生態標準詞，建議 C 表收錄自然化或維持括注現狀 |
| dimensionless ratio | 無因次比值 | 描述性譯法，不入表 |
| significant digits | 有效數字 | 標準數學詞自然化，不入表 |

## 4. 待分流清單

**無**。EN diff 無整段刪除——「price squared」段為同頁重構（內容全保留於 bullet 清單）；兩個 bold 精度敘述亦為同頁句序重構。無內容移往他頁。

## 5. 未涵蓋變更

**零**。56+/45− diff 的每個 hunk 均已逐節處置（重譯／新譯／機械套用／沿用不變義）；11 個 code block 的 import 變更全數套用；無略過、無「只改 hash」段。

## 6. 驗證節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1835 link(s) all resolve`，exit=0（corpus 全綠；含本頁新增 1 個交叉連結 `docs/concepts/positions.md#numerical-precision`）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0（corpus 0 findings ⇒ 本頁 0 findings，硬要求達成；319 pairs＝工作樹最新版 glossary）。
- 加強證據（code 逐字）：抽出兩檔全部 python block 比對 → `EN python blocks: 11, ZH python blocks: 11`／`ALL_CODE_BLOCKS_VERBATIM_EQUAL`（輸出重導 `.agent-tmp/vt-codecmp.txt` 後讀）。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有大量並行變更（RC7 波次：`concepts/*.md` 約 24 檔 M、`glossary.md`／`term_gate.py`／`test_term_gate.py`／`ep-docs-zh-reconciliation-rc7.md` M、多份 `receipts/` 與 `consistency/` ?? 新檔）——皆非本工單所動，本工單僅改 `ai-analysis/docs-zh/concepts/value_types.md`（47+/33−）＋本 receipt。§6 gate 計數（1835 links／319 pairs）為並行狀態下的工作樹實跑值；term_gate 0 findings 含並行頁在內全 corpus 通過，無需歸因拆分。

## 8. 模板反饋

一項：本頁譯註第一條原記「原文範例使用深層 import（v2 慣例為頂層）」——本次 EN diff 恰好把全部範例改為頂層 import，舊譯註所述事實被 EN 變更**反轉**，須整條改寫。模板步驟 2 的「EN 內容移往他頁」只涵蓋「移走」情境，未涵蓋「既有譯註所述事實被 diff 反轉」（import 慣例、API 名、預設值皆可能發生）——建議模板補一句「既有譯註所述事實若被 diff 反轉，譯註須同步改寫或刪除」。正面觀察：過時譯註反而充當了本次變更的偵測器，對帳時值得逐條複核譯註而非只掃正文。
