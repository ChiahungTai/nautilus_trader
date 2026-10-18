# 文檔品質檢查報告 — order_fill_voided.md（concepts/events）

**檔案**: `ai-analysis/docs-zh/concepts/events/order_fill_voided.md`（110 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/concepts/events/order_fill_voided.md`（123 行，blob `4429c91382a348cf528ecfd1c06b323f861f828c`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **98/100**（🔴 0／🟡 0／🟢 3）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `4429c913…`（worktree＝檔頭＝ref），EN 檔 `git status` 乾淨 → **對齊新鮮** |
| code block | fence 抽取 byte diff（`.agent-tmp/w2b-consistency/compare.py`） | **1/1 IDENTICAL**（200/200 bytes，`on_order_fill_voided` warning 範例） |
| 標題對位 | 同腳本 `^#{1,6} `（略過 導讀/正文/譯註 包裹層） | **7/7 同序同級**：契約→adapter 需求→本地成交（fill）時的狀態行為→欄位→範例→相關指南 |
| directive | 同腳本 `:::` 行 | 1 組 warning 同序同位：`:::warning[先升級消費端，再讀取修正後的資料]`＝EN `[Upgrade consumers before they read corrected data]`（標題中譯＝corpus 慣例，trade-execution/live 先例），閉合成對 |
| inline code／數字 | 同腳本 EN token／數字 literal 反查 ZH | **0 missing / 0 missing**（`voided_qty`、`trade_id`、`is_reopened`、`OrderStatusReport`、`FILLED` 等 20+ token） |
| 公式逐字 | 目視＋token 掃描 | `max(quantity - filled_qty - non_reopened_voided_qty, 0)` 與 EN L70-71 逐字一致（含空格與 `, 0`） |
| 欄位表 | 逐列對照 | 16 列＝EN 16 列，序同、型別字串逐字（`Money` 或 `None`、`dict[str, str]` 或 `None`）；**`causation_id` 正確缺席**——EN 已移入 events/index 共通欄位（EN index L91），ZH `events/index.md:89` 已譯在案（receipt 宣稱復驗屬實） |
| 殘留掃描 | `rg` 舊形 | receipt 指名的編輯殘跡 EN blockquote 0 命中（`^> ` 僅檔頭三行）；`（X）（X）` 重複括注 0 命中；`nautilus_trader.(model\|common).` 0 命中 |
| 跨頁錨點 | `rg` 於 EN 目標頁 | EN `order_updated.md:11` 有 `## Contract`（本頁 L50 `#contract` 連結可解析）；ZH `execution/index.md:505` 連本頁 EN `#contract`，EN L19 `## Contract` 在位 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences；本頁 0 findings） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve） |
| glossary 收詞 | `rg` 於 glossary.md | reopen＝B 表 L207 ✓；working／leaves＝C 表 L406 ✓（譯註 L107 宣稱屬實）；handler＝B 表 L70 ✓；**gross 未收**（exit 1）＝receipt 待辦屬實，本頁「毛額（gross）」已括注補償 |

## 檢查結果

### 1. 自洽性 ✅

B 詞括注紀律貫穿：成交（fill）／作廢（void）／重開（reopen）／駁回（rejected）／委託（order）／部位（position）／對帳（reconciliation）全頁逐次括注，term_gate 0 findings。自然化詞一致：運作中＝working、剩餘量＝leaves（L25 表「零剩餘量」、L57 公式語境同詞）、手續費＝fee。譯註 L107 對 working／reopen 的 glossary 狀態宣稱經機械核驗屬實（L207 B／L406 C）。

### 2. 矛盾性 ✅

- **Contract 條件句限定詞全在位**（＝工單重點）：「對**本地已套用的**成交（fill），手續費修正同樣不可減少」（L25）——fee 不可減少的條件限定未擴及全部；「之後的修訂可以增加其中任一值，**或在相同數量下**改變 `is_reopened`」（at the same quantity 修飾在位）。
- 結果表四格互斥正確（本端×`is_reopened` 兩軸、Reject 僅限「否＋true」）；「一個未套用的非重開（reopen）修正，是**委託（order）層級的終態斷言**。即使 `voided_qty` 小於委託（order）數量也是如此」——讓步結構完整（L36）。
- 四條 bullet（身分相符／`voided_qty` 不可超過／不可作廢非零手續費／無本地成交不反轉曝險）主詞未錯置；「沒有本地成交（fill）時，Nautilus 不會反轉部位（position）或帳戶的曝險（exposure）」否定詞在位。
- adapter 需求四條與 EN 逐義對應；第 4 條毛額方向正確：「Nautilus **已將**非重開（reopen）的作廢（void）數量從剩餘量中排除；adapter 若再把它從 `quantity` 淨額化掉，該數量會被**扣減兩次**」（it＝作廢數量，未漂移）；例外句歸屬正確（僅 `FILLED` 結案的對帳更新）。
- 狀態行為四 bullet＋「`VOIDED` 都是終態」收束句與 `:::warning`（schema 附加、舊讀取端不認得、先升級）語義無衝突；譯註 L103/L109 與表格前列點（時鐘前進／strategy 照收——見 data-and-venues 同構語義）互相印證。

### 3. 順序（對照 EN）✅

7 個內容標題與 EN 完全同序同級（機械比對）；EN 段落重排（intro 拆兩段）已套用（L13／L15／L17 三段）；導讀／譯註為 corpus 包裹層，非偏差。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；本頁連結（EN 原文、glossary、目錄、events 索引、execution 索引、order_updated `#contract`、order_filled、orders/）全解析（link_check 1838 綠；`#common-python-order-events-fields` 錨點目標 events/index 為 EN 頁連結慣例）；譯註 4 條皆附決策理由與 glossary 狀態，讀者無需額外資訊。

### 5. 內容精準度 ✅

1/1 code block 逐位元組一致；欄位表 16 列型別／必填值逐字（`False`／`None` 預設、`reconciliation` 必填）；公式逐字（工單重點）；處理器名 `on_order_fill_voided`；「`ExecutionEngine` 會將**每個**成功的修正套用」（each）；「重建每個受影響的部位（position）」限定在位；「僅涉及委託（order）的成功修正不會產生部位（position）事件」否定詞在位。

### 6. Signal/Noise Ratio ✅

High signal 充分：契約條件句、結果表、毛額申報規則與雙重扣減警示、leaves 推導公式與跨事件保留、`VOIDED` 終態封閉、消費端升級 warning——全與 EN 對位落地。譯註 4 條皆決策記錄（working／reopen 詞對狀態、execution 頁互證、warning 實務含義、gross 譯法待辦）；無流水帳。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 跨頁詞形變體 | L19 vs execution/index.md:501 | 本頁「不是一筆**反向的**成交（fill）」＝EN "opposite-side fill"；execution/index 譯「**反方向的**成交（fill）」——同概念兩形（反向／反方向），非矛盾、term_gate 綠；供 corpus 統一參考 |
| 🟢 | 譯註待辦（已記錄） | L110／glossary | 「毛額（gross）」未入 glossary——receipt 已列待辦（建議 B 表，與未對帳的 order_updated 頁同批生效）；本頁首現括注已補償，無動作 |
| 🟢 | 表格譯文擴充（輕微） | L79 | 「原始成交（fill）的**委託（order）邊**」譯 EN "Side of the original fill"——增「委託（order）」限定詞；`OrderSide` 語境下語義更精確而非失真，可保留 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （看板）gross 詞對照 receipt 待辦排 glossary 裁決，與 order_updated 頁對帳批次聯動；本頁無動作。
3. （可選）「反向的成交」與 execution/index「反方向的成交」擇一統一——建議留待 glossary owner 一併裁決，非本頁單點修改。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。檢查用暫存（`.agent-tmp/w2b-consistency/`：比對腳本＋輸出重導）已清理。EN blob 驗證為當前值（ref `55c0e82053`＝worktree＝檔頭宣稱），上游 `docs/concepts/events/order_fill_voided.md` 後續變動則本報告新鮮度結論失效。機械驗證覆蓋：blob 三方一致、code block 逐位元組（1/1）、標題 7/7 與 directive 對位、inline token／數字零缺失、公式逐字、欄位表 16 列逐列（含 `causation_id` 移除與 events/index 去向）、殘留掃描（blockquote 殘跡／重複括注／v1 import）、跨頁錨點存在性、term_gate／link_check 兩 corpus gate、glossary 收詞查證；receipt 關鍵宣稱（causation_id 去向、glossary 狀態、execution/index 互證）經獨立復驗屬實。執行期行為（ExecutionEngine 修正套用）未實跑——屬測試套件範疇，本檢查以文檔對 EN 的一致性為界。
