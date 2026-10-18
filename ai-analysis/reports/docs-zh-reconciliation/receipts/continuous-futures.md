# Receipt：concepts/continuous_futures.md（docs-zh 對帳——單頁）

> 工單：docs-zh 對帳——單頁 · 2026-10-18
> 對照組：`docs/concepts/continuous_futures.md` @ `a369dfd5b2` → `55c0e82053`（`git diff a369dfd5b2..55c0e82053`，63 insertions／58 deletions，drift 121 行）
> 譯文：`ai-analysis/docs-zh/concepts/continuous_futures.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: b39f8c0a11c185deb4fa10a94e39eed88ce86951`

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | Intro（正文兩段） | A | `A continuous future`→`A **continuous future**` 加粗（zh prose 加粗＋EN 引用 blockquote 逐字同步）；第二段斷句 reflow（"For each time segment… It feeds…" 兩句化），zh 微調為「…並計算其累計價格調整，再把調整後的來源資料餵進正常的 bar 聚合路徑」；語義不變 |
| 2 | Adjustment modes | — | EN 無 diff，沿用 |
| 3 | Inputs | A | 僅 U+2011 連字符→ASCII（`continuous‑future`→`continuous-future`），EN 內部清理，zh 不受影響，沿用 |
| 4 | Bounded chains | A | 兩 bullet 分號→句號拆句（anchor 句與 exclude 句獨立命題），zh 同步「；」→「。」；語義不變 |
| 5 | Validation | A | U+2011 清理＋therefore→thus；zh「因此」沿用 |
| 6 | Target instrument auto-synthesis | A | 逗號連接拆句（"clones it. It overrides only `id` and `raw_symbol`, and clears…"）、`Every other field`→`Each other field`；欄位清單與 `0` 值逐字核對不變，zh 語義已符，沿用 |
| 7 | Architecture overview | A | 兩處分號→句號拆句（cache／msgbus 句、request／subscription 句），zh 同步；mermaid 無 diff，語義不變 |
| 8 | Segments | — | EN 無 diff，沿用 |
| 9 | Request flow（含 mermaid＋完成回應段） | C | 新語義三件：①子請求「經引擎的正常請求處理（through the engine's normal request handling）」派發；②已註冊的資料目錄（data catalog）先服務某段、缺口再由 client 補齊；③資料分屬 catalog 與 client 的段「必須等每一部分都到達後才會推進」（only after 條件）——條件／跨節相依面從寧認定，整節按 C 重譯；mermaid participant `Client as DataClient`→`Client as Catalog or DataClient`（依「原樣不譯」原則逐字同步，屬語義變更載體）；完成回應段加 `:::info` 容器（內容句拆分同步） |
| 10 | Chain aggregators | A | 分號→句號拆句＋U+2011 清理；zh 同步「只有主 builder 收到調整。更高層級…」 |
| 11 | Subscription flow | A | via→through（zh「透過」沿用）；轉倉四動作散文→numbered list（zh 同步 `1.`×4，EN 專案編號風格；四動作與順序逐項核對不變：退訂停段→套調整→訂新源→設計時器） |
| 12 | Source resolution | A | 僅 U+2011 清理；zh 沿用 |
| 13 | BarBuilder adjustment | A | every→each＋therefore→thus；EN 引用 blockquote 逐字同步（`on every`→`on each`）；zh prose「每次」語義已符，沿用 |
| 14 | Mid-bar roll boundary | A | does not retain→does not keep＋拆句；zh「builder 未保留的原始輸入」沿用 |
| 15 | Limitations | A | remains→stays exact；zh「保持精確」沿用；blockquote（功能面性質句）EN 無 diff |
| 16 | （zh 專屬）導讀／譯註 | — | 導讀補段調度括注「（請求路徑經引擎正常請求處理派發：已註冊的資料目錄（data catalog）先服務、缺口由 client 補齊）」；譯註四條均仍成立（mermaid／code block 原樣原則、roll 供給責任、比率精度、新詞清單），無需變更 |

統計：A 12 節（#1、3、4、5、6、7、10、11、12、13、14、15）；B 0 節；C 1 節（#9）。EN 無 diff 節 2 個（#2、#8）。EN 全域 U+2011→ASCII 連字符清理不影響 zh 譯文（zh 原用 ASCII）。

## 2. C 類重譯要點（每節最易錯三件事）

- **#9 Request flow**：① "through the engine's normal request handling" 是子請求走引擎標準請求管線的機制前提——漏譯則下句「因此（Thus）」的因果（管線內 catalog 先於 client）失去根據；② 先後順序是「已註冊的資料目錄（data catalog）先服務 → client 補齊缺口」，譯成並列或反序即錯——這是資料供給的次序語義，不是兩種可選來源；③ "A segment split across catalog and client data advances **only after each part arrives**" 是必要條件（僅當每一部分都到達），不是「任一部分到達即推進」，且與 mermaid participant 改名 `Catalog or DataClient` 互為印證——mermaid「原樣不譯」原則下 participant 行是語義變更載體，逐字同步不可略。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

本輪**無新增**待辦術語：新語義所用「資料目錄（data catalog）」為既有 B 詞，本頁 2 處出現均每次括注；「正常請求處理（normal request handling）」「補齊缺口（fills gaps）」為描述性短語，不入表。頁內暫譯詞維持原譯註清單（轉換（transition）／段（segment）／回溯・前推，未登錄 glossary，前輪已記待辦）。

## 4. 待分流清單

**無**。本輪 EN 刪除／改寫的語句均為原址改寫（拆句、連字符、every→each、via→through、therefore→thus、retain→keep、remains→stays），無內容移往他頁；`55c0e82053` 全 `docs/` 樹無本頁內容的搬移跡象，無需分流。

## 5. 未涵蓋變更

**零**。63+/58− diff 的每個 hunk 均已逐節處置（C 節重譯／A 節機械套用或沿用）；無略過、無「只改 hash」段。新語義（catalog 先服務、client 補缺、分段推進條件、participant 改名、`:::info` 容器）全數落地。

## 6. 驗證節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1823 link(s) all resolve`，exit=0（corpus 全綠；本頁無新增連結）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → `[OK] term_gate: 312 strict B-pairs, 0 bare occurrences`，exit=0。本頁 0 findings（硬要求達成），corpus 亦全綠。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed，設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有批次與並行工單未提交變更（`git status --short`：`docs-zh/concepts/` 下 actors、architecture、backtesting/execution-flow、backtesting/trade-execution、cache、custom_data、events/index、instruments/index、options、order_book、orders/advanced、orders/index、positions、rust、visualization，`developer_guide/` 下 design_principles、releases、testing，加上 `glossary.md`、`scripts/term_gate.py`、`scripts/test_term_gate.py` 修改與多份 `reports/docs-zh-reconciliation/` 未追蹤 receipt／consistency 檔）——屬批次宣告的已知狀態，非本工單所動。本工單僅改 `ai-analysis/docs-zh/concepts/continuous_futures.md` ＋新增本 receipt。§6 兩 gate 在此背景下跑出 corpus 全綠（1823 links／312 B-pairs、0 bare）。

## 8. 模板反饋

一項：本頁存在「EN 引用 blockquote 逐字引 EN」與「mermaid 原樣不譯」兩個慣例，本輪兩者都承載了 EN 原址改動（blockquote `on every`→`on each`；mermaid participant `DataClient`→`Catalog or DataClient`，後者還是 C 類判定的一部分）。模板第 2 步只提「code sample、API 名逐字核對」，建議補一句：EN 引用 blockquote 與 mermaid 圖內文字也須逐 hunk 核對——「原樣保留」不等於「不需檢查」，mermaid participant 改名可能是語義變更的唯一載體。
