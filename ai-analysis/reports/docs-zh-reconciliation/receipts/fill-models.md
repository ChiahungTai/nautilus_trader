# fill-models.md 對帳 receipt（W2b 尾段）

- 目標頁：`ai-analysis/docs-zh/concepts/backtesting/fill-models.md`
- EN：`docs/concepts/backtesting/fill-models.md` · ref `55c0e82053` · blob `a1b1c21668db05e1ef9134385ac420f06434ea52`
- 前次對齊：`77ca77bd8d` · diff 輸出 167 行（工單標 ≈75 為變更行估計，含 context 後為 167）
- 檔頭已寫入：最後對齊 `55c0e82053` ＋ EN blob

## 逐節分類→處置表

| EN 節 | 分類 | 處置 |
| --- | --- | --- |
| 首段（Fill Models 標題下） | A | `A fill model` → `A **fill model**` 粗體；同步更新頁內 EN blockquote 引文 |
| Behavior by book type | **C（節級就高：A+C 混合）** | 整節對照新 EN 重譯；實質變更＝DefaultFillModel 預設段由段落重構為 bullet list（`1.0`/`0.0` 兩條＋"These defaults do not disable..."）；`every`→`each` 與 warning rewrap 屬 A、zh 原譯已涵蓋（「每次」／「保持不可變」），照舊 |
| Available models | A＋B×2 | A：table `one‑tick‑wider` 連字符修正（EN 內部，zh 不受影響）、tier-sizes 段加 `**Instrument scale**` 粗體 lead、Python state 段加 `**Python state**` lead 並刪 "current"；B1：新增 `BestPriceFillModel` 價差內限價以自身價格成交句；B2：新增合成 book 略過 `min_price`/`max_price` 外層級與不允許之零/負價格段 |
| Configuration | A＋B | A：兩個 code sample 加 `from decimal import Decimal`＋`MakerTakerFeeModel` import＋`fee_model=MakerTakerFeeModel(...)`（逐字同步，diff 驗證 identical）；"The current high-level" 刪 "current"；"low-level engine only" 加粗。B：新增 `### Custom fill models` 小節標題＋liquidity hook 段（`None` 缺價處理）＋回傳值兩 bullets（`None`=標準邏輯；`OrderBook`=限制於該 book 合格流動性、不補足） |
| Probabilistic parameters | A＋B | A：`1.0` 行 `every`→`each`（zh「每筆」已涵蓋）；B：`prob_slippage` 新增滑價保價兩條件句（越過 `min_price`/`max_price`、觸及不允許之零/負價格→保留原始成交價）——滑價語義，從寧處理 |
| Synthetic order books | A | 兩句 `liquidity_consumption` 追蹤語義不變，僅包裝為 `:::warning[Synthetic book consumption]` titled warning；zh 照 corpus 先例（trade-execution.md:234）譯標題「合成 book 消耗」 |

分類統計：C 節 1（Behavior by book type）；B 新增段落/小節 4 處（BestPriceFillModel 句、合成 book 略過段、Custom fill models 小節、滑價保價句）；其餘 hunk 均 A。工單頁域重點（機率/滑價語義）全數落在 C 節＋prob_slippage B 段，逐條對照 fill-prices-and-matching 成稿語彙（見下）。

## C 類重譯要點（Behavior by book type，最易錯三件事）

1. **預設值句式重構**：EN 由「The model therefore considers...」因果段落改為 bullet 直接陳述（`prob_fill_on_limit=1.0`: A touched limit order is fill-eligible）。重譯不可保留舊譯「因此，該模型認為...」的因果連接——新 EN 無因果詞。
2. **否定詞指代範圍**："This does not disable" → "These defaults do not disable"——否定主語由前句單句擴為兩個預設值；誤譯單數「這」會縮小否定範圍。譯「這些預設值不會停用」。
3. **殘餘規則獨立性**："separate residual-fill rule"——預設值與撮合引擎殘餘規則互不影響，不可譯出任何因果（如「停用滑價後改走殘餘規則」）。與 fill-prices-and-matching 頁「這條確定性的殘餘規則，與成交（fill）模型（fill model）的機率性滑價是分開的」語彙對齊。

## B 段從寧處理要點（機率/滑價語義）

- **滑價保價（prob_slippage）**：僅兩條件（`min_price`/`max_price`、零或負價格），EN 未列價格保護邊界——fill-prices-and-matching 頁殘餘規則為三條件。兩處按各自原文翻譯，禁互補增刪；已立譯註防後續「好心同步」。動詞對齊成稿：「越過」「觸及」。
- **liquidity hook 回傳值**：`None`＝用標準邏輯；`OrderBook`＝限制在該 book 合格流動性，**即使因此無任何成交**（不回退）；部分成交不補足（not topped up）。否定詞與「even when」讓步語義漏譯即改變行為。
- **合成 book 略過段**：條件為「樂器不允許時才略過零/負價格」，非一律略過——條件句掛在 instrument 允許性上。

## 新術語待辦（glossary 未收，禁自改——待 glossary 維護者收錄）

| 詞 | 本頁處置 | 建議 |
| --- | --- | --- |
| liquidity hook | 「流動性 hook」（hook 依 glossary 框架生態詞慣例保留 EN） | 收錄 |
| fill-eligible / eligibility | 「成交（fill）資格」／「符合資格」（沿用 corpus 既有自然化） | 收錄統一 |
| eligible liquidity | 「合格流動性」（本頁自譯） | 收錄 |
| remainder-fill rule | EN 本頁異名；譯文統一 glossary 的「殘餘成交（residual fill）規則」，已立譯註 | glossary 條目補 EN 異名註記 |

## 待分流清單

無——EN 無內容移往他頁。

## 未涵蓋變更＝零聲明

`git diff 77ca77bd8d..55c0e82053 -- docs/concepts/backtesting/fill-models.md` 全部 hunk（18 處實質變更，見逐節表）均已分類並處置；無未分類殘留。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1835 link(s) all resolve
exit=0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 319 strict B-pairs, 0 bare occurrences
exit=0
（本頁 0 findings＝硬要求達成；corpus 亦 0，無他頁預存 findings 歸因問題）

$ diff <EN ref code blocks> <zh code blocks>
CODE BLOCKS IDENTICAL
（awk 萃取 ```python 區塊逐字 diff：import 順序、fee_model=MakerTakerFeeModel(maker_rate=Decimal("0"), taker_rate=Decimal("0"))、random_seed 等全數一致）

$ rg -c 'from decimal import Decimal|fee_model=MakerTakerFeeModel|maker_rate=Decimal\("0"\)' → 各 2，與 EN 同數
```

未跑 `--drift --en-ref`（dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）。

## 並行變更聲明

工作起始 `git status --porcelain` 乾淨（無輸出）。收工時 working tree 觀察到並行 worker 變更（非本工單所為，未讀未改）：`apis-and-runs.md`、`bar-execution.md`、`developer_guide/markdown_style.md`、`developer_guide/test_datasets.md`（M）＋ `receipts/bar-execution.md`、`receipts/dg-markdown-style.md`（??）。本工單僅變更 `fill-models.md`＋本 receipt 兩檔。雙 gate 在上述並行變更在場下跑出全綠（1835 links／319 B-pairs 為含並行變更的 corpus 值）；若他頁後續再變更，commit 前由主 session 重跑 gate 收斂計數。

## 模板反饋

- 工單 drift ≈75 行 vs 實際 diff 輸出 167 行（含 context/行號）：建議派工時註明「git diff 輸出行數含 context」，避免執行者誤判規模。
- 其餘流程（分類→就高→從寧→雙 gate→receipt）無障礙；titled warning 譯標題有 trade-execution.md:234 先例可循，模板可提示此慣例。
