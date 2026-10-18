# Receipt: W1 backtesting 尾＋synthetic（3 頁）對帳

- 頁清單：`backtesting/accounts-and-margin`、`backtesting/index`、`instruments/synthetic_instrument`
- 對齊區間：accounts-and-margin/index 為 `77ca77bd8d..55c0e82053`；synthetic_instrument 為 `b3fab0b184..55c0e82053`（各頁檔頭原 baseline → EP EN source pin；本工單首度採雙 baseline 多頁批）
- 日期：2026-10-18
- 工單附帶語彙對照要求：① accounts-and-margin 與 accounting.md/portfolio.md（計算/回報保證金詞對）；② synthetic_instrument 與 synthetics.md（「數值表達式」詞形統一）——落實見「語彙對照」節
- EN numstat 與 wave-plan 底冊一致：accounts-and-margin 35/15、backtesting/index 12/8、synthetic_instrument 12/11

## 總覽

| 頁 | EN diff | git hunks | 節級分類 | zh 動作 |
|---|---|---|---|---|
| accounts-and-margin | +35/−15 | 5 | Funding C／Accounts C／Margin models C | 三節對照新 EN 重譯；3 個 code block fee_model 逐字同步；導讀/譯註增補；檔頭 |
| backtesting/index | +12/−8 | 3 | intro C／Simulation modules B（新節） | intro 整段重譯＋blockquote 逐字更新＋execution 連結改 algorithms.md；新節翻譯；導讀同步；檔頭 |
| synthetic_instrument | +12/−11 | 2 | 欄位 A（格式）／範例 C（code） | Note 格式同步（斜體→粗體）；Rust builder 代碼逐字同步；詞形統一＋過時譯註更新；檔頭 |

節級統計（3 頁）：A=1／B=1／C=5。hunk 級（供交叉核對）：C=8、A=2、B=1（index 表格 U+2011 連字號與 synthetic Note 格式計 A；皆 zh 已同步或無感）。

## 逐頁明細

### 1. accounts-and-margin（+35/−15）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | Funding 首段 | C | 段落重構為 lead 句＋3 bullets（帶/沒有 `next_funding_ns`、不帶邊界）；"remain"→"stay" strategy data | 整節重譯：「回測依 `FundingRateUpdate` 資料在資金費用（funding）邊界結算永續合約的資金費用（funding）：」＋三條 bullets，鏡像 EN 遞進條件 |
| 2 | Funding 次段（mermaid 後） | C | "remains"→"stays"；**positive funding rate** 加粗；"The resulting adjustment"→"The adjustment" | 重譯：加粗保留為「**正的資金費率（funding rate）**」；「由此產生的調整」→「這筆調整」；順手修正既有「多頭部位（position）（position）」重複括注（本節重譯範圍內） |
| 3 | Accounts 首段＋code 1 | C | "Every"→"Each"；code 增 `from decimal import Decimal`、`from nautilus_trader.execution import MakerTakerFeeModel`、`fee_model=MakerTakerFeeModel(maker_rate=Decimal("0.001"), taker_rate=Decimal("0.001"))` | 「每個」無感；code 逐字同步（費率 0.001/0.001） |
| 4 | Accounts code 2＋Margin 首段 | C | code 2 同款 fee_model（費率 0/0）；Margin 文字改寫 "Pass X when the simulation should reserve…"→"To reserve…pass X" | code 逐字同步；「當模擬應保留…時，改傳入」→「若要保留…而不依帳戶槓桿折減，改傳入」（目的句式＋accounting.md「折減」語彙） |
| 5 | Margin code 3＋末段 | C | code 3 同款 fee_model（0/0）；末段 "The current high-level configuration does not load…"→"The high-level configuration does not load…"（刪 current、行折整） | code 逐字同步；「目前的高階配置不支援從 class-path 字串載入」→「高階配置不會從 class-path 字串載入」（刪「目前」、does not load 直譯） |

附帶（zh 原生結構同步）：導讀補一句「三個程式碼範例同時示範以 `MakerTakerFeeModel` 傳入手續費模型（fee model）」；譯註新增第三條（fee_model import 來源 `nautilus_trader.execution` 頂層、三範例費率差異僅示範非建議值、glossary 383 費率歸屬語境指針）。

### 2. backtesting/index（+12/−8）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | intro 段 | C | "using the same core system components used in live trading"→"with the same core components as live trading. These components include…"（單句冒號→兩句）；[Execution Algorithms](../execution.md)→(../execution/algorithms.md) | 整段重譯為兩句結構（「…相同的核心元件。這些元件包括：」）；連結改 `execution/algorithms.md`（corpus 既有錨形「執行演算法（execution algorithm）」，同 execution/index.md 等頁）；blockquote EN 引句逐字更新 |
| 2 | API 表＋節尾句 | C（節級就高） | 表格 `High‑level`（U+2011）→`High-level`；"The pages in this section describe the current Rust…"→"This section describes the Rust…" | 表格 zh 用「高階/低階」無感；節尾句「本節各頁描述目前的」→「本節描述」（刪「目前」） |
| 3 | 新節 | B | 新增 `## Simulation modules`＋一句（module configuration, lifecycle, failure handling, built-in FX rollover and CFD swap behavior） | 譯為「## 模擬模組」＋「[模擬模組（simulation module）](…simulation-modules.md)涵蓋模組配置、生命週期、失敗處理，以及內建的 FX 展期（rollover）與 CFD swap 行為。」（zh 鏡像頁已於 W2b 成稿，link_check 實連） |

附帶：導讀「最後給出八頁的建議閱讀順序」補「並指向模擬模組（simulation module）頁」。閱讀順序表 8 列 EN 零變更、譯註步驟設計描述仍準確，未動。

### 3. synthetic_instrument（+12/−11）

| # | hunk | 分類 | 變更 | 處置 |
|---|---|---|---|---|
| 1 | 欄位表後註 | A（格式） | `*Note: …*`→`**Note**: …` | `*註：…*`→`**註**：…`（語義不變，鏡像新格式） |
| 2 | 範例 Rust | C（code/API） | `SyntheticInstrument::new(…)` 位置參數→builder 鏈：`.builder().symbol().price_precision().components(vec![…]).formula().ts_event().ts_init().build().unwrap()` | 逐字同步（10 行 builder 鏈）；Python 範例 EN 未改，保持建構子呼叫不動 |

附帶（工單語彙對照要求）：欄位表 `formula` 說明「數值表達式」→「數值運算式」（兌現 synthetics.md:230 譯註的統一建議；glossary 244 複合詞「數值運算式引擎（expression engine）」同詞根）；譯註 Synthetics 連結後過時括注「（尚未翻譯，請讀原文）」移除（synthetics.md 已於 W2b 成稿並 committed——沿 w1-data receipt 同款過時陳述更新先例）。

## C 類重譯要點（各節最易錯三件事）

- **accounts Funding**：① lead 句詞序是「依 `FundingRateUpdate` 資料在邊界結算」（from data → at boundaries），非舊譯「從…出發，在…邊界」；② 三 bullets 條件不可互換——帶 `next_funding_ns`＝存費率＋時鐘發一次 `FundingSettlement`、沒有＝僅 `interval` 邊界結算、不帶邊界＝僅 strategy 資料不付款（否定詞遞進）；③ **positive funding rate** 加粗是 EN 刻意的方向強調——正費率借記多頭/貸記空頭，bold 與借貸方向皆不可失。
- **accounts Accounts／Margin models（code）**：① 三範例 `fee_model` 費率不同——低階 `0.001`/`0.001`、兩個高階 `0`/`0`（數字偏差＝錯誤）；② import 增兩條且有序——`from decimal import Decimal` 在最前、`nautilus_trader.execution` 落在 `config` 與 `model` 之間（字母序）；③ Margin 目的句 "To reserve…pass"＝「若要保留…改傳入」，「不依帳戶槓桿折減」須與 accounting.md「槓桿是否折減保留量」同語彙。
- **index intro**：① EN 拆兩句（「…相同的核心元件。這些元件包括：」），不可保留舊單句冒號結構；② Execution Algorithms 連結目標 `execution/index.md`→`execution/algorithms.md`，錨形沿 corpus「執行演算法（execution algorithm）」；③ "This section describes" 已刪 "current"——譯文不可殘留「目前」。
- **synthetic 範例**：① builder 鏈方法名逐字（`.price_precision` 非蛇形誤植、`.build().unwrap()` 收尾缺一不可）；② `.components(vec![…])` 的 vec! 仍在 builder 呼叫內；③ Python 範例未改——不可跟著改成 builder（Rust-only 變更）。

## 語彙對照（工單指定）

- **accounts-and-margin vs accounting.md/portfolio.md（計算/回報保證金）**：查 EN `77ca77bd8d..55c0e82053` 區間，本頁變更未涉及 calculated/reported margin 詞對（該詞對僅出現於 accounting/portfolio 的估值語境，glossary 463）；本頁實際用詞「初始保證金／維持保證金」（accounting.md:57-58 定義）、「保留」（reserve，accounting.md 全頁同形）、「不依帳戶槓桿折減」（accounting.md:250「槓桿是否折減保留量」）、「保證金模型」（glossary 422）全數與兩頁成稿一致，零衝突、零新引入。
- **synthetic_instrument vs synthetics.md（數值表達式）**：詞形統一已落地（表達式→運算式，corpus 殘留=0）；synthetics.md:230 譯註記載該不一致並「建議後續統一」——現已兌現，該行敘述過時屬 synthetics.md 頁面（非本工單範圍），交主 session 後續更新（見待辦）。

## 新術語待辦（禁自改 glossary——交主 session 裁定）

- 零新增：手續費模型（fee model）＝glossary 383 既有（B）；模擬模組（simulation module）＝glossary 504 既有（C 表）；數值運算式＝glossary 244 複合詞同詞根。
- 非 glossary 待辦：synthetics.md:230 譯註「建議後續統一為『運算式』」已由本批兌現，該行可改為「已統一」——synthetics.md 非本工單可動檔案，交主 session。

## 待分流清單

無——diff 區間內無 EN 內容移往他頁（index 的 execution 連結目標變更屬路徑同步，非內容搬移）。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：三頁 `git diff <baseline>..55c0e82053 -- <en>` 產生的每個 hunk 均已分類並處置（上表）；hunk 外 EN 內容零變更、對應既有譯文除上述處置外未動。EN 區間內的全 corpus 變更（其他頁）不屬本工單範圍。

## 檔頭更新（3 頁）

- `最後對齊` → `55c0e82053`，同行附加 `EN blob: <sha>`（單行格式，沿 equity.md 先例）。
- blob 對照（`git rev-parse 55c0e82053:<en>`）：accounts-and-margin `284dcc8695…`、backtesting/index `15a7bcaa09…`、synthetic_instrument `baa7658ea2…`（全碼已寫入各頁檔頭）。

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1986 link(s) all resolve` |
| term_gate（corpus 全量） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 1（2 findings，全數他頁） | `[FAIL] 2 bare B-term occurrence(s):`＋2 筆 `developer_guide/index.md: 「回呼」…`（本批 3 頁 0 findings——硬要求達成） |

- 編輯前 baseline 先跑：link_check `1982 links` exit 0、term_gate `330 pairs, 0 bare` exit 0（`.agent-tmp/w1-bt-link-baseline.txt`／`w1-bt-term-baseline.txt`）；本批 3 頁完成後首輪複跑：link_check `1983 links` exit 0、term_gate `330 pairs, 0 bare` exit 0（`.agent-tmp/w1-bt-link.txt`／`w1-bt-term.txt`）——當時本批即全綠，delta 僅 link +1（index 新增 simulation-modules 連結）。
- 收尾複跑（含 receipt 落盤後）corpus 計數變動＝併行 worker 期間持續落地：link_check `1986` exit 0（+3 來自併行頁新連結）；term_gate `exit=1` 2 筆 findings 全在 `developer_guide/index.md`（併行 worker 未提交編輯 +6/−3 引入的裸「回呼」；該頁不在本工單範圍、禁動）——逐筆枚舉無任何本批 3 頁 findings，語義硬要求（本頁 0 findings）成立；corpus 紅燈歸因＝非本批，依模板約定記錄留主 session 處置。
- code block 機械比對（`.agent-tmp/w1-bt-codecheck.py`，zh 檔 vs `55c0e82053` EN blob 的 fenced blocks）：accounts-and-margin 4/4 IDENTICAL（mermaid＋3 python）、synthetic_instrument 2/2 IDENTICAL（rust＋python）。
- 殘留機械檢查：`rg "數值表達式"` 於 docs-zh＝僅 synthetics.md:230 譯註 1 筆（記錄該不一致的原文，見待辦）；`rg "（position）\s*（position）"` 於 accounts 頁＝0；`rg "execution/index"` 於 backtesting/index＝0；本批 zh diff＝62 insertions／31 deletions（36/12＋12/6＋14/13）。
- 🔴 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。

## 併行變更聲明

工作期間 working tree 另有併行 W1 worker 的未提交變更（非本工單產物、無檔案重疊）：`concepts/data/` 10 頁、`concepts/events/` 12 頁、`concepts/instruments/` 數頁、`developer_guide/index.md` 等 modified（含 receipts `w1-data.md`／`w1-events-a/b/c.md`／`w1-instruments-a/b.md`）。本批 3 頁在編輯前 working tree 乾淨（`git status` 對 3 路徑零輸出）。gate 計數隨併行落地漂移：baseline 1982 links → 本批完成時 1983（+1＝本批新連結）→ 收尾 1986（+3＝併行頁）；term_gate findings 2 筆全屬 `developer_guide/index.md` 併行編輯（非本批頁面，收尾輸出逐筆枚舉可證）。

## 模板反饋

- 多頁批各自不同 baseline hash（本批雙 baseline `77ca77bd8d`／`b3fab0b184`）模板流程可直行——「檔頭最後對齊 hash」即單一真相源，diff 一律對 EP pin `55c0e82053` 收斂即可，無需模板修改。
- 實測一條供後續參考：粗體內含 B 詞括注（`**正的資金費率（funding rate）**`）通過 term_gate——strip regex 錨定中文詞本身，`**` 不干擾；工單「連結錨點 URL 避免裸 B 詞」之外可再加此安心面。
