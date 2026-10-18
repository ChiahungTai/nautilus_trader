# Receipt: synthetics.md 對帳（W2b 最終批）

- ZH 頁：`ai-analysis/docs-zh/concepts/synthetics.md`
- EN 頁：`docs/concepts/synthetics.md`
- 對齊區間：`a369dfd5b2..55c0e82053`
- EN blob @ `55c0e82053`：`ecffa6dbf82a02c14b1f3716499f8a8bc3f1b66b`（`git rev-parse 55c0e82053:docs/concepts/synthetics.md`）
- diff 規模：10 hunks／+35 −27（= 62 行，與工單 drift ≈62 一致）
- 日期：2026-10-17

## 變更清單與分類

| # | 變更（EN @ `a369dfd5b2..55c0e82053`） | 分類 | 處置 |
|---|---|---|---|
| 1 | 開頭定義句 `Synthetic instruments` 加粗（`**…**`） | A（格式） | 譯文首詞組改 `**合成金融商品（instrument）**`（括注含在粗體內，B 詞括注完整） |
| 2 | 「cannot be traded directly」段外包裹 `:::info`／`:::` | A（格式） | 譯文改 `:::info` 區塊（corpus 先例：options.md:86、continuous_futures.md:165、positions.md:401——admonition 內只放譯文）；**移除原有譯者加的 2 行 EN 引用塊**（強調功能已由 admonition 結構承擔，且該引用僅含 3 句中 2 句、本身不完整） |
| 3 | 語法節 note：「remain accepted」→「stay accepted」＋rewrap | A（同義改寫） | 譯文不變（「仍被接受」兩者皆涵蓋） |
| 4 | 內建函式表 `if` 列：「Both branches match.」→「Both branches must have the same type.」 | C（型別規則收緊——從寧認定） | 既有譯文「兩個分支型別須一致」已與新 EN 一致，零 delta（見下節要點 #1） |
| 5 | 型別規則：「letter」→「ASCII letter」（開頭＋其後兩處） | C（限制條件收緊） | 「字母」→「ASCII 字母」×2 處 |
| 6 | 限制表巢狀深度列：分號改句點＋非斷行連字號改普通連字號（rewrap） | A（標點） | 譯文不變（中文已用「；」分句） |
| 7 | 建立節：首句改寫（defining→creating）＋新增兩句（成分 feed 訂閱、quote/trade 推導對應）＋新增整段（tick 合成機制、**每個成分至少一 tick 前 publishes nothing**）＋import 改 `from nautilus_trader.model import SyntheticInstrument` | C（整節就高——新增段落含條件式語義，禁 hunk 貼補） | intro 兩段整節重譯（見要點 #2）；code import 逐字套用（已機械驗證：`python/nautilus_trader/model/__init__.py` 經 `from nautilus_trader._libnautilus.model import *` 星號匯出，新路徑與套件結構一致；舊深層路徑 `model/instruments/` 在 Python 套件不存在） |
| 8 | 觸發節 code：`self.strategy.order_factory.limit`→`self.order_factory.limit`、`ETHUSDT_BINANCE.id`→`InstrumentId.from_str("ETHUSDT.BINANCE")`、`self.strategy.submit_order`→`self.submit_order` | A（code sample 逐字替換，prose 零變更） | 三行逐字套用 |
| 9 | 效能節首段：刪除「compile-once/eval-many architecture」宣稱、改寫為「uses a zero-allocation `f64` stack for evaluation」；`every`→`each` | C（語義改寫——刪除一項架構宣稱） | 整段重譯：「運算式引擎以零配置（zero-allocation）的 `f64` 堆疊求值，對 tick 處理路徑增加的開銷可以忽略」；`f64` 改行內 code 格式；**譯者 EN 引用塊同步更新**為新 EN 首句（each） |
| 10 | 錯誤處理：`every boundary`→`each boundary`＋rewrap；API 連結錨點 `#nautilus_trader.model.instruments.synthetic.SyntheticInstrument`→`#nautilus_trader.model.SyntheticInstrument` | A（同義改寫＋錨點機械更新） | 譯文不變（「每個邊界」皆涵蓋）；EN 引用塊 every→each；錨點套用於既有 full-URL 形式（譯註慣例不變） |

分類統計（hunk 級）：A=6（#1,2,3,6,8,10）／B=0（#7 新增段落依節級就高併入 C）／C=4（#4,5,7,9）。

## C 類重譯要點（每節最易錯三件事）

- **#4 內建函式表**：①新 EN「must have the same type」是強制條件而非描述——舊 EN「match」語氣弱；②「Only the selected branch evaluates」= 短路求值語義，不可譯成「只回傳」；③本節零 delta 的前提是既有譯文「型別須一致」恰好預先對齊——若重譯時改成「分支相符」即倒退。
- **#7 建立節**：①「Subscribe to each component's … as well as the synthetic's」——`the synthetic's` 是 feed 的屬格省略，漏譯「合成商品本身的」會讓讀者以為只需訂閱成分；②「Until each component has produced at least one tick, the synthetic publishes nothing」是條件式＋全稱量詞（每個成分、至少一 tick），粗體須保留在「每個成分都產生至少一個 tick」；③「Synthetic quotes derive **only** from component quotes, and synthetic trades only from component trades」——兩個 only 不可合併省略，quote/trade 推導來源是逐類對應關係。
- **#9 效能節**：①新 EN 已刪除「compile-once/eval-many architecture」——譯文殘留「編譯一次、求值多次」的架構＝虛構宣稱（本頁最易錯點，已清除）；②「adding negligible overhead」的邏輯主詞是零配置堆疊的求值方式，不是引擎整體；③量測數字（12-28 ns／675 ns-1.4 us）未變，重譯時不可順手改寫。

## 腿（leg）語彙對照（工單指派項）

本頁 EN 全文 **零次** 出現 "leg"——成分概念全程用 "component"，譯「成分」維持不變，與 instruments 家族頁 `instruments/synthetic_instrument.md`（成分金融商品、`components` 欄位）一致。「腿」屬 spread 族頁語彙（`option_spread.md`／`futures_spread.md`／`instruments/index.md` 的交易所定義多腿策略），兩者不共用 EN 詞形、無需擇形；本頁未引入新分裂。工單所述「leg 譯法分裂」於本頁 EN 語境不適用。

## 新術語待辦

- 模除（modulo）——本頁「乘法、除法與模除」仍在 glossary 未登錄狀態（譯註已更新為唯一待辦項）。
- 數值運算式引擎（expression engine）、冷路徑（cold path）、零配置（zero-allocation）——原譯註列為待登錄，現已收入 glossary B 表（glossary.md:241 等），譯註已同步改為「已登錄、譯法一致」；本頁無殘留待辦。

## 待分流清單

無——EN 區間內無內容移往他頁。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：diff 區間 10 hunks 全數處置（上表 #1-#10）；EN 其餘內容於區間內零變更，對應既有譯文未動（含：支援的語法表、運算子優先順序表、限制表數值 32/16/128、127 成分算例、範例 code block、更新公式節、效能三表全部數字、相關指南）。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1838 link(s) all resolve` |
| term_gate 第 1 次 | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 1 | `[FAIL] 2 bare B-term occurrence(s):`（findings 位於 `concepts/events/order_fill_voided.md` 與 `developer_guide/python.md`） |
| term_gate 重跑（收尾前） | 同上 | 0 | `[OK] term_gate: 324 strict B-pairs, 0 bare occurrences` |
| code-block 逐字核對 | EN/ZH 各 4 個 python block 全文比對 | 0 | `block 0-3: IDENTICAL`（輸出重導 `.agent-tmp/synthetics-code-diff.txt`） |

term_gate 附註（第 1 次的 2 筆 findings＝並行工單進行中編輯，非本頁、非預存）：

- 本頁 findings＝0（兩次輸出中皆無 `synthetics.md` 命中）。
- 機械歸因鏈：①本工單僅改 `synthetics.md`＋本 receipt；②兩 findings 所在檔於 HEAD 版本零命中（`git show HEAD:<file> | rg -c <pattern>` → RC=1 無匹配）——非已提交預存；③兩檔當時在同批並行工單的 dirty 變更中；④收尾前重跑 exit=0（0 bare occurrences）——並行工單已自行修復。第 1 次紅燈全程與本頁無關。
- corpus 狀態變化：pilot 時期（funding_rate_update receipt）為 22 findings（execution 兩頁）——他波次已消化；本工單窗口內觀察到的 2 findings 亦已消失，當下 corpus 全綠。

## 並行變更聲明

同批多工單並行：開工時工作樹已有 `backtesting/data-and-venues.md`（M）＋其 receipt（??）；工作期間續出現 `concepts/events/order_fill_voided.md`、`concepts/index.md`、`developer_guide/benchmarking.md`、`developer_guide/python.md`（M）＋`receipts/concepts-index.md`（??）——皆同波次並行工單產物，本工單未讀寫上述任何檔案。gate 計數隨並行狀態移動（link_check 1838 links 於本頁編輯後量測；term_gate 兩次量測見上表）；主 session 收尾驗收時應以當下最新 corpus 狀態為準。

## 殘留

- 本頁 Working tree 變更：`ai-analysis/docs-zh/concepts/synthetics.md`（git diff 實測 7 hunks：檔頭＋導讀／info 區塊／ASCII 規則／建立節／觸發節 code×2／效能與錯誤處理節）＋本 receipt；未 commit（依約束）。
- term_gate 於本工單窗口內已全綠（重跑 exit=0），無待歸屬 findings。
