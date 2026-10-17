# Receipt: concepts/event_sourcing.md 對帳（W2a 批次四）

- ZH 頁：`ai-analysis/docs-zh/concepts/event_sourcing.md`
- EN 頁：`docs/concepts/event_sourcing.md`（EN blob `ceb446b4808974c3833d080af06ca55fb17a33fd`）
- 對齊基準：`986369abda` → `55c0e82053`（diff：187 insertions / 149 deletions；範圍內 6 個 EN commit——兩個 "Refine … documentation"、live binary option settlement、`OrderBookDepth10`→`OrderBookDepth` rename、admonitions emphasis、option chain reference pricing）
- 檔頭已寫入：`最後對齊 55c0e82053`＋`EN blob: ceb446b4808974c3833d080af06ca55fb17a33fd`
- 頁域慣例對照（工單要求）：重放／快照／邊界詞彙與 execution/reconciliation 頁一致——「重放」自然化（重放成交（fill）／重放去重）、「快照」自然化、「系統邊界（system boundary）」逐次括注；新詞「成交（fill）作廢（void）」採 reconciliation／order_fill_voided 既有雙括注式；「金融商品（instrument）收盤」採 data/instrument_close.md 既有寫法（收盤自然化、金融商品括注）；「二元選擇權」（instruments/binary_option.md）、「選擇權鏈」（options.md）、「參考價格」（data/index.md）均循 corpus 慣例。

## 分類統計（以 EN 節為單位）

C 類 6 節／A 類 10 節／無 diff 3 節（Terms、Boundaries、Run files and manifests）。頁域特性：本波 EN 改動大宗是「語義不變的結構重寫」（prose→bold-label bullets、list→table、句子拆分、every→each），真正的內容變更集中在 6 個 C 節。

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| 頁首導言＋Core principles | C | 「The core philosophy」→「**Core principles**」為定義性改詞，ZH「核心哲學」改「核心原則」；首段句構拆分；市場資料 bullet 分號→句號 |
| Why event sourcing | A | reflow＋句構拆分；EN 刪 "provides **Nautilus** with" 的 Nautilus，ZH 同步刪「為 Nautilus」 |
| Terms | 無 diff | 不動 |
| What the store records | C | 「Data responses are the exception」段整個換成「Two capture rules」＋兩 bullet；**遠期價格（forward price）→ 選擇權鏈參考價格（option-chain reference price）**（語義變更）；新增 InstrumentClose bullet（見要點 1） |
| Boundaries | 無 diff | 不動 |
| Capture flow | C | 全節結構重寫：**asynchronous**／**Fail-stop does not interrupt the run** 加粗強調、寫入器失敗路徑拆 **背壓**／**後端提交失敗** 兩 bullet、warning 拆兩段、去重段拆 bullets＋「legitimately」→「are expected to」（見要點 2） |
| Lifecycle options | A | madsim 句拆獨立段（語義不變） |
| Entry model | A | 分號→句號（Until then 前拆句） |
| Correlation model | C | 開宗句「so readers can answer … questions」→「to distinguish …」；warning 重構為粗體導語＋「實際上：」三 bullet（資料訊息／交易命令／事件與回報，見要點 3） |
| Run files and manifests | 無 diff | 不動 |
| Run lifecycle | A | 分號→句號兩處（語義不變） |
| Recovery sealing | A | 修復／跳過並重試拆 **Repair**／**Skip and retry** bullets；驗證器句獨立成段（「is separate」→「separately」，語義不變） |
| Replay inputs | A | catalog 規劃器段拆 **Planning**／**Loading** bullets（語義不變） |
| Cache replay | C | 拆 **重放前提** bullets；載入器「state-only」加粗；**新增第 4 個受支援 payload：金融商品（instrument）收盤結算二元選擇權部位（position）＋結算後 fill／fill void 語義**（見要點 4） |
| Data marker sidecar（含 2 個新 H3） | C | 新增 `### Ordering and identity`／`### Verification and replay boundaries` 兩個 H3；**`BookDepth10`→`BookDepth`**（API 改名）；兩種標記 bullet 導語反轉（「（`DataCursorSnapshot`）：預設…」→「：`DataCursorSnapshot` 是預設…」）；Overflow／WriterClosed 拆 bullets；「**Read the gap records**」加粗（見要點 5） |
| Snapshot-anchored recovery | A | 恢復情境 list→table；首段「：」導語改「錨點包含」（語義不變） |
| Retention planning | A | 已知良好段拆 **保留防護** bullets＋**驗證界限** 段；「冒充」→「取得還原點資格」（pose→qualify，語義不變） |
| Integrity and verification | A | `markers=` 敘述段→三列 table；首段句構拆分（語義不變） |
| Verification coverage | A | 開宗句「load-bearing … current alpha」→「these core … alpha」，ZH「目前 alpha 介面的承重」→「alpha 介面的這些核心」 |
| Relationship to DST | A | 僅 reflow（remains→stays 等），譯文不動 |

ZH overlay 節：導讀——內容宣稱對新 EN 仍全數成立（兩條 warning 落差聲明為選擇性列舉，fail-stop warning 屬行為描述非落差聲明，維持）；譯註——第 1 條改寫（域詞已由 glossary 收錄的現況＋新詞待辦），其餘三條不動。

## C 類節重譯要點（每節最易錯三件事）

1. **What the store records**：① 「forward-price」→「option-chain reference price」是被擷取回應類別的實質變更，殘留舊詞即錯（rg 驗證＝0）；② 兩條規則的對比對象是「串流觀測」——資料回應與收盤是例外側，不可譯成「所有資料都擷取」；③ InstrumentClose bullet 的理由子句「because contract expiration settles positions」是因果不是時間序，譯「因為合約到期會結算部位（position）」。
2. **Capture flow**：① 兩條失敗路徑的歸因方向相反——背壓「永不靜默丟棄」（停機代替丟棄）、後端提交失敗「確實失去」（丟棄後停機），bullet 化後仍不可合併或互換；② 加粗強調（**asynchronous**、**Fail-stop does not interrupt the run**）是 EN 本波刻意加的語義強調，ZH 須同等加粗，不可平淡化；③ 「are expected to cross」是正當性宣稱（預期內行為），非「允許」或「偶發」。
3. **Correlation model warning**：① 粗體導語與「Treat the diagram above as the design contract」的前移是本波結構核心——設計合約宣稱須在細節清單之前出現；② 三 bullet 的否定結構各不同——資料訊息「只有…會產生」、交易命令「保持未設定」、事件與回報「完全沒有萃取器」，不可統一成單一否定式；③ 「forward whatever the message carries」的主詞是萃取器不是訊息。
4. **Cache replay**：① 新 bullet 的作用域是「as live execution does」——重放結算與 live 結算行為等價，此比較不可省；② 「A replayed fill or fill void **after that settlement**」的時間條件是關鍵——結算「之後」的重放只更新委託（order）不更新已結算部位（position），順序顛倒即語義反轉；③ 「updates its order」的 its 指該成交所屬的委託（order），非部位。
5. **Data marker sidecar**：① `BookDepth10`→`BookDepth` 是 API 改名（上游 `OrderBookDepth10`→`OrderBookDepth`），`data_cls` 列舉五值須逐一核對（rg 驗證 BookDepth10＝0）；② 兩個新 H3 的內容是既有段落的重新分組，`seq` 權威句從「分析器可以推導」段落移到 H3 首段——歸屬變更須跟隨，不可留在原位；③ 「For sealed-run analysis」的兩 bullet 是推導規則（`event_seq_before + 1`／同值按 `marker_seq` 排序），等式與排序鍵逐字核對。

## 新術語待辦（glossary 補錄建議，本單未動 glossary）

| EN | 本頁暫譯 | 備註 |
|---|---|---|
| option-chain reference price | 選擇權鏈參考價格（option-chain reference price） | 本波新詞（取代 forward-price），建議收錄 |
| instrument close（事件語義） | 金融商品（instrument）收盤 | corpus 既有寫法（data/instrument_close.md），glossary 未收，可一併補錄 |
| binary option | 二元選擇權 | corpus 既有（instruments/binary_option.md），無需補錄，僅記錄對照 |

## 待分流清單

無——EN 無內容移往他頁（`[Cache replay](#cache-replay)` 與 `dst.md` 內部連結依檔頭慣例改指原文路徑，屬既有決策非本波變更）。

## 未涵蓋變更聲明

**零**——diff 543 行（187+/149−）全數落入上表 19 個 EN 節；heading 對照：EN 19 H2＋2 H3（新增）＝ZH 19 鏡射 H2＋2 H3＋3 個 ZH overlay 節（導讀／正文／譯註），結構一一映射，無未知去向。

## 驗證證據（命令＋exit code＋節錄）

```
基線（本單動工前）：
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1793 link(s) all resolve
exit 0
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 1 bare B-term occurrence(s):
  developer_guide/environment_setup.md: 「閘門」（gate）…   ← 預存，非本頁
exit 1

完成後：
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1794 link(s) all resolve        ← ＋1＝本頁「兩條擷取規則」段重寫後連結計數（#cache-replay 錨點保留）
exit 0
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 2 bare B-term occurrence(s):              ← 首跑：本頁 1 筆（譯註「列對帳 receipt 待辦」裸「對帳」），已改寫為「已列入 receipt 待辦」
exit 1（首跑）→ 修後終跑：
$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 1 bare B-term occurrence(s):
  concepts/greeks.md: 「隱含波動率」（implied volatility）…   ← 並行工單中繼態，非本頁
exit 1
$ rg -n "event_sourcing" <term_gate 輸出>
（零輸出，rg exit 1）                            ← 本頁 0 findings，硬要求達標
```

（未跑 `--drift --en-ref`——模板明定禁跑：dirty tree fail-closed 為設計行為，commit 後由主 session 統一驗。）

## 數字與識別字核對（rg 機械核對，ZH vs EN，`-o` 逐次計數）

- 語義變更識別字：`InstrumentClose` 1/1、`BookDepth` 1/1（殘留 `BookDepth10`＝0）、`halt_threshold` 1/1、`Overflow` 1/1、`WriterClosed` 1/1。
- 對稱識別字：`replay_from_run_id` 2/2、`load_state=true` 1/1、`CrashedRecovered` 8/8、`Quarantined` 8/8、`RunStarted` 4/4、`RunEnded` 10/10、`marker_seq` 6/6、`event_seq_before` 5/5、`record_fingerprint` 2/2、`same_ts_ordinal` 2/2、`StreamCursor` 2/2、`StreamDictEntry` 1/1、`ts_init_hi` 1/1、`CatalogSliceSelector` 1/1、`ReplayInputs` 1/1、`DataCursorSnapshot` 1/1、`HiFiMarker` 1/1。
- 殘留檢查：`遠期價格`／`forward.price`／`核心哲學`／`承重`／`冒充`／`是另一回事` 全＝0。
- code sample（verify bash×2、Rust inspect_run、mermaid×4、text 路徑範例）與 EN 逐字一致（本波 EN 未動這些塊）。

## 並行變更聲明

工作期間 docs-zh 樹有並行修改（非本單所為）：`concepts/greeks.md`、`concepts/message_bus.md`、`concepts/portfolio.md`、`developer_guide/environment_setup.md`。gate 計數差異歸因：term_gate 基線 1 筆（environment_setup.md「閘門」）→ 完成後該筆消失（並行工單修復）、新出現 greeks.md「隱含波動率」1 筆（並行工單中繼態）——兩者皆非本頁，本頁自身 0 findings 已以 rg 對 gate 輸出反查確認。link_check 基線 1793 → 完成後 1794（＋1 來自本頁重寫段落），兩次皆 exit 0。

## 殘留與待辦

- consistency 六維單檔檢查（gate 第 7 項）與 C 類節獨立對照（EP R5）屬主 session/reviewer 流程，本單未執行（writer 不自評）。
- 新術語 1 項待 glossary 補錄（上表）；「金融商品（instrument）收盤」建議一併收錄。
- 本頁 drift 歸零待 commit 後由主 session 跑 `--drift --en-ref` 硬 gate 機械確認（本單依模板禁跑）。
