# Receipt：concepts/instruments/index.md（W2a 尾批 B）

> 工單：docs-zh 對帳 W2a 尾批 B——instruments/index 單頁 · 2026-10-17
> 對照組：`docs/concepts/instruments/index.md` @ `b3fab0b184` → `55c0e82053`
> diff 形態：`git diff b3fab0b184..55c0e82053 -- docs/concepts/instruments/index.md`（274 行 diff；非搬移頁，無跨路徑假象）
> 譯文：`ai-analysis/docs-zh/concepts/instruments/index.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 8d7f448778c9f7b6d21c67f0fefb7066c32aedb0`

## 1. 逐節分類與處置（依 EN 頁節序）

分類依模板：A＝機械（路徑/格式/語義不變）；B＝新增段落（翻譯）；C＝語義改寫（整節重譯，禁 hunk 貼補）。

| # | EN 節/hunk | 分類 | 處置 |
|---|---|---|---|
| 1 | 導論第二段（Rust/Python 例句） | A | EN 分號改句號拆兩句；譯文同步斷句，語義不變 |
| 2 | Instrument types 表 | **C** | 「Class」欄改為 `InstrumentClass` enum 成員值（`SPOT`／`CFD`／`FUTURE`／`FUTURES_SPREAD`／`SWAP`／`OPTION`／`OPTION_SPREAD`／`BINARY_OPTION`／`SPORTS_BETTING`、SyntheticInstrument 為 n/a），整表按新欄語義重建；BitMEX 自 CryptoFuture 與 CryptoPerpetual 的 adapter 清單移除；CryptoPerpetual／PerpetualContract 描述對齊 "perpetual futures contract"（永續**期貨**合約）。工單點名的現貨商品（Commodity）列：標籤 Spot→`SPOT`，屬本 C 表條目 |
| 3 | Taxonomy 引句 | A | 加粗體導語「**市場結構**」；mermaid 圖 EN 零變更、譯文不動 |
| 4 | Common fields 表 | **C** | `maker_fee`／`taker_fee` 兩列刪除（欄位已不存在）；`tick_scheme` 列移至 `min_price` 之後並改述（"used for price navigation"→用於價格導覽）；整表按新 EN 欄序重建 |
| 5 | Tick schemes 全節（含 Registration and lookup 子節） | B | 整節新譯：定義與 `next_bid_price`/`next_ask_price`、註冊時機（載入 catalog 前）、**從 v1 遷移**兩條、4 個 code block 逐字保留、層（tier）語義、註冊與查找規則 4 條、失敗結果表、`TypeError`/`KeyError`→`ValueError` 注意事項 |
| 6 | Symbology | A | 粗體範例導語（Binance Futures 範例）；warning 斷句重排（可能截斷…或…；也可能讓回測…），語義不變 |
| 7 | Rust and Python surfaces | A | 兩處粗體導語（**Rust**／**Python**） |
| 8 | Loading instruments | A | 粗體導語（**測試金融商品（instrument）**） |
| 9 | Finding instruments | A | 粗體導語×2（**快取查找**／**訂閱**） |
| 10 | Precision | A | 粗體導語（**進位（rounding）**）。註記：「無條件進位」為前次對齊既有譯法、本次 EN 僅加標籤未改句子，依 A 類沿用不動（EN 用詞為通稱 "round"） |
| 11 | Limits, margins, and fees | **C** | 語義反轉：舊「maker 與 taker 費率套用於手續費計算」→ 新「金融商品（instrument）本身不帶 maker 或 taker 費率」；回測／沙箱環境手續費改用手續費模型（fee model）（新連結 behavioral_models.md）、live 手續費來自 venue 成交（fill）；費率慣例導語標籤化 |
| 12 | Metadata／Related guides | — | EN 零變更，譯文不動 |
| 13 | （zh 專屬）導讀／譯註 | — | 導讀補 tick scheme 與手續費模型描述；譯註 5 條：InstrumentClass 條改寫（表已直接列 enum 值）、新增 maker/taker 移除說明條、v2 import 條補 tick scheme 匯出（已驗 `python/nautilus_trader/model/__init__.pyi:6208,6265,8354,8355,8398`） |

統計（邏輯變更單元）：A 7｜B 1（Tick schemes 全節，EN 約 95 行）｜C 3（型別表／共通欄位表／限制費用節）。頁域「與 options/positions 的商品語彙對照」：本頁為語彙上游頁（`InstrumentClass` enum 值、共通欄位名、tick scheme 機制），下游頁後續波次對帳時以本表為對照基準。

## 2. C 類重譯要點（每節最易錯三件事）

1. **型別表**：(a) 分類欄從自由文字標籤變 enum 成員值——不可沿用舊譯標籤（差價合約→`CFD`、二元結果→`BINARY_OPTION`、博彩市場→`SPORTS_BETTING`），且 SyntheticInstrument 是 `n/a` 非 enum 值；(b) BitMEX 自兩列 adapter 清單移除——清單逐字核對，多一個或少一個即錯；(c) 兩個永續型別描述改為 "perpetual futures contract"——舊譯「永續合約」漏「期貨」二字即未對齊新 EN。
2. **共通欄位表**：(a) `maker_fee`／`taker_fee` 已刪——殘留會與「限制、保證金與費用」節的新敘述直接矛盾（頁內自相矛盾比缺漏更糟）；(b) `tick_scheme` 列位置（`min_price` 後、`info` 前）與語義（從「型別支援時的變動 tick scheme」改「用於價格導覽」）雙變；(c) 其餘列文字不變，但整表須按新欄序重建——逐 hunk 貼補會造成新舊欄序混雜。
3. **限制、保證金與費用**：(a) 否定詞反轉——「instrument 不帶 maker/taker 費率」為新事實，殘留舊肯定句即語義錯誤；(b) 費率歸屬分流：回測／沙箱＝手續費模型（fee model）、live＝venue 成交（fill），新連結 behavioral_models.md 不可漏；(c) 正負費率語義（手續費／退佣（rebate））不變，但適用載體從「所有 adapter 與回測」限縮為「fee model 慣例」——範圍限縮漏譯即漂移。

## 3. 新術語待辦（glossary 未收，禁自改——列此待主 session 處置）

| 術語 | 本頁譯名 | 備註 |
|---|---|---|
| fee model | 手續費模型（fee model） | options.md 先例同譯名；本頁 2 處首現括注，建議入表 |
| price grid | 價格網格 | tick scheme 節新詞，直譯；後續頁出現時統一 |
| tier | 層（tier） | 首現括注；betting_instrument.md 有「檔位／級距」相近語境，建議入表時一併考量 |
| price navigation | 價格導覽 | `tick_scheme` 欄位描述與正文導覽方法回傳 `None` 語境；建議入表 |

tick scheme 本身 glossary 已收（生態專名保留），非待辦。

## 4. 待分流清單

**無**。EN 無內容移往他頁；fee rate 內容為同頁就地改寫（非搬移），直接取代並於譯註留下 v2 變更對照。

## 5. 未涵蓋變更

**零**。274 行 diff 的每個 hunk 均已逐節處置（§1 表 #1-#11）；#12（Metadata／Related guides）EN 零變更。無略過、無「只改 hash」段。

## 6. 驗證節錄（2026-10-17）

- `git diff --stat -- ai-analysis/docs-zh/concepts/instruments/index.md` → `1 file changed, 143 insertions(+), 61 deletions(-)`。
- 殘留掃描 `rg "BitMEX|maker_fee|taker_fee|泛用 swap|二元結果|現貨參考" <本頁>` → 僅 1 行＝譯註的 maker/taker 移除說明（預期保留）；其餘零命中。
- code block 核對：Tick scheme 節 4 個 code block（Rust×2／Python×2）與 EN 逐字一致（git diff 對照，含 `1.13`→`1.10`/`1.15` 斷言、`max_ticks_per_tier=1000`、`f64::INFINITY`/`float("inf")`）。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1821 link(s) all resolve`，exit=0（corpus 全綠；本頁新增 behavioral_models.md 連結 1 條已解析）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`，exit=0。本頁 0 findings（硬要求達成）；corpus 亦零 findings，無他頁預存項需歸因。
- 收線覆核（本 receipt 寫入後再跑一次）：link_check `[OK] 1821 link(s) all resolve` exit=0、term_gate `[OK] 302 strict B-pairs, 0 bare occurrences` exit=0——計數與首跑一致，最終 working tree 狀態全綠。
- 硬 gate `--drift --en-ref` 依模板禁跑（dirty tree fail-closed 設計行為）；commit 後由主 session 統一驗。預期本頁自 drifted 轉入 clean（檔頭 baseline 55c0e82053 對 HEAD EN 零差）。

## 7. 並行變更聲明

工作窗內 `git status --porcelain` 顯示多頁並行修改（concepts/actors.md、architecture.md、backtesting/execution-flow.md、events/index.md、options.md、orders/index.md、orders/advanced.md、positions.md、rust.md 等）＝同波次（W2a 尾批）其他 worker 工單產物，本工單未觸碰。本工單僅變更 `ai-analysis/docs-zh/concepts/instruments/index.md` ＋本 receipt。gate 計數（1821 links／302 B-pairs）為含並行變更時點的 corpus 總數，非隔離計數；兩 gate 均 exit 0，無計數差異需歸因。

## 8. 模板反饋

1. **表格 padding 無規範**：CJK 寬度使 char-count 對齊在渲染上仍不齊——本頁採 char-count 對齊（同 corpus 慣例）；建議模板明示基準，避免各 worker 各自摸索。
2. **表格 C 類的重建粒度**：本頁兩個 C 表多數列文字不變（僅欄位增刪／移位），「整節重譯」若理解為逐列重寫會產生不必要改動——實作採「欄結構（欄位集／欄序）以新 EN 重建、未變列文字沿用」，建議模板補此細則。
