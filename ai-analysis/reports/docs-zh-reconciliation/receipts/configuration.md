# Receipt：concepts/configuration.md（單頁對帳）

> 工單：docs-zh 對帳——單頁 configuration · 2026-10-18
> 對照組：`docs/concepts/configuration.md` @ `6eb86259e5` → `55c0e82053`（`git diff 6eb86259e5..55c0e82053`，45 insertions／44 deletions＝89 變更行，與派工「drift 89 行」相符；7 hunks）
> 譯文：`ai-analysis/docs-zh/concepts/configuration.md` · 檔頭已寫 `最後對齊 55c0e82053` ＋ `EN blob: 0923988e94691df782e0ff14eb80170d5da2fa21`（WT EN 與 ref 逐字相同：`git diff 55c0e82053 -- docs/concepts/configuration.md` 為空）

## 1. 逐節分類與處置（以新 EN 節骨架為序）

分類：A＝機械（路徑/格式/語義不變）｜B＝新增段落翻譯｜C＝語義改寫整節重譯；節級就高不就低。

| # | EN 節 | 分類 | 處置 |
|---|---|---|---|
| 1 | 導言（# Configuration＋intro 段） | A | reflow＋分號→句號（"Register adapter clients..." 獨立祈使句）——zh 句界同步（「；adapter client 則透過...」→「。adapter client 透過...」） |
| 2 | ### Concrete fields carry resolved values | —（無 diff） | 照舊 |
| 3 | ### Option semantics are field-specific | A | 尾句加粗 "The **field documentation defines its meaning**."——zh 同步「**欄位的文件定義其含義**」；blockquote echo 文字無 diff 照舊 |
| 4 | ### Defaults are type-specific | A | U+2011 連字符清理（Container‑level／Field‑level／type‑specific→ASCII）＋reflow——zh 無對應字符，照舊 |
| 5 | ### Unknown-field handling depends on the construction path | A（結構重排） | 段落→冒號＋**Rust**/**Python** 兩 bullet（語義不變，"for example" 位置隨 bullet 移動）——zh 結構同步；"Do not infer..." echo 文字不變照舊 |
| 6 | ## Python configs（導言三段＋Bybit 範例＋None 映射段） | A | Properties/Mutability 拆兩段＋"；consult"→". Consult"——zh 拆段同步；"retain"→"keep"（zh「保留」同義照舊）；None 映射段 echo 的 non‑`None` U+2011→ASCII 同步（含換行跟隨新 EN wrapping） |
| 7 | ## Rust configs | A | reflow＋"retain the declared defaults"→"keep"——zh「保留」同義照舊 |
| 8 | ## Adapter config fields | A | "the type's **default and builder paths differ**" 加粗——zh 同步「**`Default` 路徑與 builder 路徑有所分歧**」；表格外無其他變更 |
| 9 | ## Engine configs | **C** | 整節重譯（要點見 §2）：①`LiveExecEngineConfig`→`LiveExecutionEngineConfig` ×3（prose＋import＋建構子，code block 內逐字）；②表格 in‑flight／open‑order U+2011→ASCII 拼法清理（zh 括注已跟隨 in-flight 原文形）；③"After the live node completes startup"→"After startup"＋"Each request covers only the previous 60 minutes" 獨立成句；④尾段分號→句號＋**新增約束句** "The delay must be finite and in [0, 86400] seconds."；無 diff 部分（表格數值、code asserts、末段連結）對照後沿用 |
| 10 |（zh 專屬）檔頭 | — | 最後對齊 `55c0e82053`＋EN blob `0923988e94691df782e0ff14eb80170d5da2fa21`（沿 corpus 單行格式） |
| 11 |（zh 專屬）導讀 | — | 元件舉例同步改名 `LiveExecutionEngineConfig`，其餘照舊 |
| 12 |（zh 專屬）譯註 | — | 新增第三條：上游改名三處同步＋`reconciliation_startup_delay_secs` [0, 86400] 秒界限與定期間隔「正值、有限、至少一奈秒」為兩組獨立界限；既有四條照舊（v1 深 import 檢查對新 code block 重核仍成立） |

統計（節級）：**C 類 1**（Engine configs）、A 7、無 diff 照舊 1（Concrete fields）、zh 專屬 3（檔頭／導讀／譯註）。C 節內含新增內容 1 處（[0, 86400] 約束句，歸入 C 節處置）。EN 全域 U+2011 清理（舊 15→新 0）遍布全頁，zh 側僅 echo 一處需同步（已同步，全頁 U+2011 掃描 0 命中）。

## 2. C 類重譯要點（Engine configs 節最易錯三件事）

1. **API 改名三處逐字**：prose「在 `LiveExecutionEngineConfig` 中」、`from nautilus_trader.config import LiveExecutionEngineConfig`、`config = LiveExecutionEngineConfig(`——漏任一處即與 upstream API 名不符；導讀元件舉例同步；`LiveExecEngineConfig` 正文殘留＝0（僅譯註改名說明刻意保留舊名一處）。
2. **新增尾句的回指與雙條件**："The delay must be finite and in [0, 86400] seconds." 的 "The delay" 回指 `reconciliation_startup_delay_secs`；finite＋[0, 86400] 秒缺一不可，且不可與前段定期間隔的「正值、有限、至少一奈秒」併成同一組界限——EN 分屬兩段、約束對象不同（延遲 vs 間隔），譯註第三條明記此區分。
3. **句構簡化與限定詞**："After the live node completes startup" 簡化為 "After startup"（zh「live node 完成啟動之後」→「啟動之後」）；"Each request covers **only** the previous 60 minutes" 獨立成句，only 限定詞（每次請求的回看範圍）不可省；表格 in-flight／open-order 僅拼法清理，glossary 拼法註記下 zh 括注跟隨原文 in-flight 形（既有譯文已一致）。

## 3. 新術語待辦（glossary 未收；本頁處置如下，禁自改 glossary）

**無**。`LiveExecutionEngineConfig` 為 API 型別名（機械規則保留原文，不入表）；`in-flight`／`inflight` 拼法差由 glossary 既有「拼法註記」覆蓋；`[0, 86400]` 為數值界限非術語；本頁其餘 B 詞（金融商品（instrument）／委託（order）／部位（position）／成交（fill）／對帳（reconciliation）／未成交委託（open order）／在途（in-flight）／包裝器（wrapper））glossary 均已收錄，直接沿用。

## 4. 待分流清單

**無**。EN 本頁無內容整塊移往他頁：`LiveExecEngineConfig`→`LiveExecutionEngineConfig` 為改名非搬移；[0, 86400] 約束句為本節新增；末段 [ExecutionEngine configuration] 連結目標不變。無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。7 hunks 的每個 hunk 均已逐節處置（重譯／機械套用／結構同步／沿用不變義）。機械核對全部通過：code fence 內容 EN↔zh 逐位元組 `identical=True`（3:3 全同，含改名後的 import／建構子與全部 asserts/comments）；關鍵 token 計數——`LiveExecutionEngineConfig` EN=3／ZH=5（差額＝導讀＋譯註，正文 3:3）、`LiveExecEngineConfig` EN=0／ZH 正文=0（ZH 全檔 1 為譯註改名說明）、`86400` EN=1／ZH=2（差額＝譯註）、`bon-rs.com`／`configure_live_trading.md#executionengine-configuration`／`integrations/index.md` EN=ZH=1:1、`Some(60)`／`2_000`／`5_000` 等表格數值 EN=ZH；全頁 U+2011 掃描 0 命中；兩處新增加粗（**欄位的文件定義其含義**／**`Default` 路徑與 builder 路徑有所分歧**）、未知欄位節 Rust/Python 兩 bullet、Python configs 兩段拆分、引擎尾段新句「此延遲必須是有限值，且落在 [0, 86400] 秒的範圍內」逐字在檔。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1835 link(s) all resolve`，exit=0（corpus 全綠；本頁三個外連未動，計數含並行批次頁面的既有狀態）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0。**首跑即綠、本頁 0 findings**（硬要求達成；glossary 為派工所指 319 B-pairs 版本，與 gate 輸出一致）。
- 硬 gate `--drift --en-ref` 未跑（模板禁令：dirty tree fail-closed 為設計行為；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作開始時 working tree 已有大規模未提交變更（並行批次 session 產物，派工脈絡下已知狀態）：`git status --short` 顯示約 30 個 docs-zh 頁面 modified（actors／adapters／architecture／backtesting 三頁／cache／continuous_futures／custom_data／events 三頁／instruments／logging／options／order_book／orders 三頁／overview／positions／reports／rust／value_types／visualization／developer_guide 五頁等）＋`glossary.md`＋`term_gate.py`／`test_term_gate.py`＋28 份 consistency 報告與 30 份 receipts 未追蹤檔。本工單開始時 `ai-analysis/docs-zh/concepts/configuration.md` 為 clean、receipt 檔不存在；僅改該頁＋新增本 receipt，未觸及其他檔案；收尾時除這兩檔外狀態與開始時相同（link_check 1835 連結計數包含並行頁面，非本頁單獨貢獻）。

## 8. 模板反饋

1. 派工句「注意『配置（configuration）』B 詞本身每次括注」與 glossary C 表（`config / configuration → 配置`，自然化不括注）及 term_gate SKIP_ZH（配置＝allocation 碰撞 advisory）字面矛盾——本單按 glossary 唯一權威處理（正文自然化、標題保留既有「配置（Configuration）」消歧括注、譯註第一條記錄碰撞），建議模板改述為「注意『配置』詞碰撞：config/configuration 為 C 類不括注；allocation 家族 B 詞『配置（allocation）』才逐次括注」。
2. 「段落→bullet／一段拆兩段」的結構重排（本頁未知欄位節、Python configs 節）在 A/B/C 三分法無專屬態：本次按「語義不變的結構同步」歸 A 並於處置欄明記，建議模板 A 類定義補此例示，免後續工單誤歸 B（重譯）或漏同步結構。
