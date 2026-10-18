# 文檔品質檢查報告 — backtesting/data-and-venues.md

**檔案**: `ai-analysis/docs-zh/concepts/backtesting/data-and-venues.md`（104 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/concepts/backtesting/data-and-venues.md`（93 行，blob `358c28d4b2716ad7374524fc79867065ece8bfbb`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **96/100**（🔴 0／🟡 0／🟢 4）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `358c28d4…`，EN 檔乾淨 → **對齊新鮮** |
| code block | fence 抽取 byte diff | **1/1 IDENTICAL**（mermaid 405/405 bytes：L3→L2→L1→T→B 粒度階梯＋五個 style 行，節點標籤全英文＝EN 原樣） |
| 標題對位 | 腳本 `^#{1,6} `（略過包裹層） | **4/4 同序同級**（資料→資料選擇：成本 vs. 精確度→Venue）；`## Venue` 單數 vs EN `## Venues` 記 🟢-2 |
| directives | `:::` 行 | **3 組同序同位**：`:::tip`（bar 起步）、`:::warning[L2 與 L3 book 資料]`、`:::warning[L1 忽略 order book deltas]`（標題中譯＝corpus 慣例，architecture／live 先例） |
| inline code／數字 | 腳本反查 | **0 missing / 0 missing**（`L1_MBP`／`L2_MBP`／`L3_MBO`、六資料型別名、book_type） |
| Venues 節三點列示（工單重點） | 逐 bullet 對照 | L70-74＝EN L61-66：①撮合引擎（matching engine）在 book 與價格更新上會將其忽略②外層回測時鐘仍會前進③Strategy 仍會透過資料引擎（data engine）收到訂閱的資料——**三點俱全、順序同 EN、忽略範圍限定詞（for book and price updates）在位** |
| OrderBookDepth 改名（工單重點） | `rg` 於本頁 | 表列 `OrderBookDepth`（L85）＝EN L78 現名；`OrderBookDepth10` 舊名本頁 **0 命中**（receipt 殘留檢查復驗屬實）；表格 6 列×3 book 型別逐格＝EN（更新 book／觸發撮合／*忽略* 含斜體強調） |
| F1「成交量」複查（receipt 指定項） | `rg "成交（fill）量"` 於 docs-zh | 0 命中；本頁 L49「價格與成交量」＝glossary L490 volume 詞對（市場資料語境；與 fill quantity 有別）——receipt 處置屬實 |
| 舊形殘留 | `rg` | `OrderBookDepth10`／重複括注 `（X）（X）`／v1 深 import 均 0 命中 |
| EN 引文塊同步 | 逐句比對 | L39-40 粒度句與 EN L30-31 逐字同步；**L42-43 引文塊與現行 EN 有標點級差異**（", but even" vs EN "bars. But even"）——記 🟢-1（譯文 L17-18 本身正確） |
| 跨頁一致 | `rg` | backtesting/index.md L34 連結文字「資料與 venue」與本頁 H1「回測資料與 venue」一致（單數形內部自洽）；order_book.md 譯註 L294 宣告「訂簿不出現於譯文」——本頁「訂簿」3 處，corpus 分歧見 🟢-4 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve） |

## 檢查結果

### 1. 自洽性 ✅

全頁「book_type→資料粒度→撮合」主線一致：`book_type` 三值貫穿（bullet 定義→表格→兩 warning）；「更新 book／觸發撮合／忽略」三動作詞形與表格格位一一對應；譯註 1 對「*忽略*」的範圍澄清（僅 book 與價格更新、時鐘與訂閱照舊）與正文三點列示完全呼應；「觸發撮合」與導讀「驅動撮合」同義銜接。詞形觀察兩項（粒度兩式、訂簿 vs book）見 🟢-3／🟢-4，頁內均可讀無歧義。

### 2. 矛盾性 ✅

- （工單重點）三點列示與表格互證無矛盾：QuoteTick／Bar 在 L2/L3 欄標 *忽略* ↔ warning 1「quote 與 bar 將不會更新 book」；OrderBookDelta(s) 在 L1 欄 *忽略* ↔ warning 2「order book deltas 會被撮合引擎（matching engine）忽略」；OrderBookDepth 三欄全「更新 book」無對應排除——與兩 warning 的限定條件精確對齊，無過度概括。
- 「Nautilus **無法從 quote、trade 或 bar 這類較低層級的資料生成更高粒度的資料**（L2 或 L3）」粗體否定＋括號留在粗體外＝EN 結構（receipt C#2 要點落地）；「精度驗證取決於撮合路徑」例句（L2/L3 忽略的 bar 在精度檢查前返回）與表格忽略語義一致。
- :::tip 建議（bar 起步→執行敏感改細粒度）與「成本 vs. 精確度」節論述同向；mermaid 階梯（L3→L2→L1→T→B）與列點五類（L3／L2／L1／Trade／Bar）同序。
- warning 2 末句 sandbox 共用配置與 data-and-venues 主體（回測 venue）不衝突（sandbox 執行同用 `book_type`，EN 同構）。

### 3. 順序（對照 EN）✅

4 個內容標題與 EN 同序同級（機械比對）；`## Venue`（單數）見 🟢-2；包裹層（導讀/譯註）非偏差；mermaid／表格／warning 插位＝EN。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；本頁正文無相對連結（僅檔頭三連結），link_check 全綠；導讀 L8 自帶閱讀地圖（粒度階梯取捨方向＋crates 對應）；譯註 2 條分別澄清表格忽略語義與兩 warning 對稱性——讀者無需額外資訊。

### 5. 內容精準度 ✅（一處引文塊小瑕，記 🟢）

- mermaid 逐位元組一致；表格 6×3 逐格；三 `book_type` bullet 定義逐義（L1 只維護最上層／L2 每價位單一聚合委託（order）／L3 依資料所提供的樣貌追蹤所有個別委託（order））；「觸發條件」句（一旦合成價格到達——非本頁）不涉；quote tick 定義「最佳買價、賣價與其數量」＝EN。
- 「委託（order）可能看起來永遠不會成交（fill）」＝EN "may appear as though they are never filled" 保留表象語氣；「這也適用於 sandbox 執行——其撮合引擎（matching engine）使用同一份 `book_type` 配置」＝EN 逐義。
- 唯一小瑕：L42-43 EN 引文塊為舊標點形（見 🟢-1）。

### 6. Signal/Noise Ratio ✅

High signal 充分且緊湊：粒度階梯與成本/精確度取捨、book_type×資料交互表（含 OrderBookDepth 全支援列）、兩 warning 的錯配根因與修法、sandbox 共用配置；譯註 2 條皆為語義澄清（忽略範圍、兩 warning 對稱）非流水；EN 引文塊兩處屬 corpus 慣例。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | EN 引文塊過時（標點級） | L42-43 | 引文塊作 "…bars, but even a recorded book…"（逗號連接），現行 EN L9-10 已改 "…bars. But even…"（句點＋But）——語義等值、上方譯文 L17-18 正確，僅 EN 原文引用未隨 drift 更新；建議順手刷新 |
| 🟢 | 標題單複數 | L62 | `## Venue`（單數）vs EN `## Venues`——與本頁 H1「回測資料與 venue」及 backtesting/index 連結文字「資料與 venue」內部一致（單數形貫穿），屬可辯護的標題譯形；如需逐字鏡像 EN 可改「## Venue（多個）」類形，非必要 |
| 🟢 | 同義詞形並存 | L37/L87-88 vs L55 | "more granular" 兩譯：「粒度越高（低）」（粒度句＋粗體否定句）與「更細粒度的驗證」——方向一致（越高＝越細＝L3 端，與階梯圖同向）、各自語境可讀；如求全頁單一詞形可統一為其一 |
| 🟢 | 跨頁語彙分歧（corpus 已知形態） | L8/L67-68 | 「訂簿（深度）」3 處——concepts 家族 order_book.md／concepts/index 譯註宣告「訂簿不出現於譯文」（本頁他處亦多保留英文 book：更新 book、book 狀態），而 dg 家族大量使用（spec_data_testing 28 處、dg/adapters 25 處）；屬 corpus 級分歧待 glossary 裁決（同 trade-execution 報告 層級/檔位 分歧類），本頁頁內不至於誤讀 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （可選）L42-43 EN 引文塊刷新為現行 EN 標點（"bars. But even"）——單點編輯，本檢查唯讀不代改。
3. （看板）「訂簿 vs book（英文保留）」corpus 分歧與「粒度越高/更細粒度」詞形，建議併入 glossary owner 的 corpus 統一裁決清單；本頁無動作。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。暫存輸出（`.agent-tmp/w2b-consistency/`）已清理。EN blob 驗證為當前值（三相一致），上游 `docs/concepts/backtesting/data-and-venues.md` 後續變動則新鮮度結論失效。機械驗證覆蓋：blob 三方一致、mermaid 逐位元組（1/1）、標題 4/4 與 3 組 directive 對位、inline token／數字零缺失、三點列示逐 bullet 對照、`OrderBookDepth10` 殘留掃描（0）、F1 成交量詞對複查、EN 引文塊逐字比對（發現 🟢-1）、跨頁詞形掃描（訂簿 corpus 分佈）、term_gate／link_check 兩 gate；receipt 關鍵宣稱（改名落地、F1 無命中、殘留零）經獨立復驗屬實。回測撮合路徑行為（L1/L2/L3 忽略邏輯實跑）未執行——屬測試套件範疇，本檢查以文檔對 EN 的一致性為界。
