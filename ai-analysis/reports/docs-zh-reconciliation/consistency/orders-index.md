# Consistency 檢查報告：concepts/orders/index.md（docs-zh）

**檔案**: `ai-analysis/docs-zh/concepts/orders/index.md`（341 行，W2a 對帳後 working tree 版本）
**對照**: `docs/concepts/orders/index.md` @ `55c0e82053`（EN blob `0982f6ac7262e23a2d21ca95f0e0bfcee3b85467`，兩者均機械驗證相符）
**依據**: W2a receipt `receipts/orders-index.md`（15 hunk：A 7／B 4／C 4）＋ consistency skill 六維
**檢查日期**: 2026-10-17 · **整體評分**: **90/100 — Gate PASS（0 🔴 / 3 🟡 / 1 🟢）**

## 檢查範圍（依工單四個重點）

1. Terminology 定義句構反轉與六組狀態清單完整
2. 狀態表 REJECTED/CANCELED 兩列新語義（provenance/cause code 不譯）與重疊分組段一致
3. Trigger/Trailing offset 的 None API 語義（enum 哨兵值刪除）無 `NO_TRIGGER` 殘留
4. 圖後新段落（complete transition set / Fills after expiry）與狀態流一致

## 六維結果

### 1. 自洽性 ⚠️（3 項）

- 六組狀態清單完整且成員逐項核對無增減：主動／被動定義、active local 3（`INITIALIZED`/`EMULATED`/`RELEASED`）、in-flight 3（`SUBMITTED`/`PENDING_UPDATE`/`PENDING_CANCEL`）、open 5、closed 6，與 EN 逐項相同（含 active local 與 open 掛「非終態」、in-flight 不掛的不對稱也如實保留，37–58 行）。定義句構已反轉為「**術語（EN）**：描述」，符合 receipt #2 要求。
- 清單→重疊分組段→warning→圖四面一致：`PENDING_UPDATE`/`PENDING_CANCEL` 雙屬 open 且 in-flight（62–63 行＝76–77 行＝圖中畫在 In-Flight subgraph）；「四個狀態既非 open 也非 closed」（64–65 行）與 warning「處於上述四個狀態之一」（68–69 行）指涉一致；closed 六狀態與圖 Closed subgraph 逐項相同。
- REJECTED/CANCELED 新語義與 closed 清單一致：兩者均屬 closed 終態；「已進入終態：」句構與 EXPIRED/FILLED/VOIDED 的「（終態）」綴尾型態分化如 receipt #6 所述（EN 原文使然）。
- **🟡 導讀計數錯誤（9 行）**：「16 個狀態的定義表」——實際 15 列。機械證據：ZH 狀態表 15 列、EN 狀態表 15 列（`rg -c '^\| \`[A-Z_]+\`'` 兩檔均 15），codebase `OrderStatus` enum 恰 15 個變體（`crates/model/src/enums.rs` Initialized=1 … Voided=15）。HEAD 版本導讀已有此錯句（pre-existing），W2a 觸改同句插入兩個括注但未修正計數；corpus 全域 `rg "1[0-9] 個狀態"` 僅此一處，錯誤未擴散。
- **🟡 拒絕／駁回映射滑落（151 行）**：「後續的到期事件都會被拒絕」＝EN "Further expiry events are **rejected**"。本頁自身映射 reject→駁回（29 行 venue 駁回（reject）、163 行 `REJECTED`＝駁回（rejected）、200 行 post-only 駁回（reject））、denied→拒絕（29、158 行），glossary:273–274 明言兩者為 NT 刻意區分；裸用「被拒絕」在本頁語境讀作 denied，與 EN 語義不符。term_gate 只驗 EN 標籤配對，此處無標籤故未攔。
- **🟡 RELEASED 列「釋放」偏離 glossary（160 行）**：「已從 `OrderEmulator` 元件釋放」屬 emulation 語境，glossary:194 規定該語境 release＝「釋出（release）」（資源釋放才譯「釋放」）。orders/ 群其餘頁面（emulated.md 12+ 處、stop_market／stop_limit／trailing_*／MIT／LIT／advanced）emulation 語境全用「釋出（release）」，本行是 orders/ 內唯一用「釋放」者。EN 該列 W2a 未變，屬既存分歧；receipt §8 已列待辦並指名交 consistency 波次（即本波）處置。

### 2. 矛盾性 ✅

- 狀態分類規則鏈無矛盾：重疊分組（60–65）→ warning 非互補提醒（67–72）→ 圖導語每狀態畫一次說明（76–77），三者對 `PENDING_UPDATE`/`PENDING_CANCEL` 雙屬性的描述口徑一致；`is_closed`/`is_open`/`is_inflight` 三 API 的使用指引與四狀態列舉自洽。
- REJECTED/CANCELED 新語義不與他處衝突：新義只述終態＋provenance/cause 查詢面，未再宣稱「被 venue 駁回」（舊義已除，receipt #6 指出的回歸風險未發生）；「僅憑狀態無法辨別原因屬 venue、本地或政策」與重疊分組段「`SUBMITTED` 在 venue 確認前屬在途」同樣強調本地/venue 資訊落差，方向一致。
- Fills-after-expiry 段與終態定義不矛盾：EXPIRED/FILLED 列為終態（52–58、165、170 行），圖後段落明說圖僅描繪主要轉換、模型另驗證完整轉換集合（139–141 行），到期後成交行為屬後者範疇——終態宣稱與到期後 `FILLED` 轉換在「本地狀態 vs 產生證據」框架下自洽；`OrderExpired` 事件「不改變狀態與時間戳」與「部分成交維持 `EXPIRED`」無衝突。
- 圖後段落與 execution 家族譯文介面一致：provenance 譯「來源（provenance）」（140 行＝163 行）、reconciliation 譯「對帳（reconciliation）」，與 receipt §3 記錄的 execution/index、policies 譯法一致。

### 3. 順序（對照 EN）✅

- 章節骨架與 EN 逐節對齊：總覽 → 用語 → 狀態流（導語／mermaid／complete transition set 段／Fills after expiry 段）→ 狀態定義 → 執行指令（有效時間 → 到期時間 → post-only → reduce-only → 顯示量 → 觸發類型 → 追蹤偏移類型 → 連動委託）→ Order factory → 委託型別 → FIX OrdType 對應 → 進階 → Emulated → 相關指南，W2a 新增/重排段落全部在 EN 對應位置。
- zh 專屬結構（導讀／正文／譯註）為 corpus 慣例；標題層級無跳級（h1→h2→h3）。
- 狀態定義表列序與 EN 完全一致（INITIALIZED→…→VOIDED 十五列同序）。

### 4. 自包含 ✅

- 本檔所有連結目標存在（機械驗證）：EN 原文、glossary.md、README.md、execution/policies.md、execution/index.md、positions.md、strategies.md、events/ 目錄、orders/ 九型別指南＋advanced.md＋emulated.md、receipt 檔（譯註已附完整 repo 相對路徑，優於部分兄弟頁）。
- 錨點成立：`index.md#order-types` 指向 EN 頁 `## Order types`（GitHub 錨點規則相符）；譯註記錄的同頁錨點改寫慣例（EN 路徑＋英文錨點）與 execution.md 先例一致。
- 對齊 metadata 機械相符：`git rev-parse 55c0e82053^{commit}` 解析為 `55c0e82053142bce3a5cba4de4221d3929c2d3bc`；`git hash-object docs/concepts/orders/index.md` ＝檔頭聲稱 blob（逐字相同）；該 commit 下 EN 檔 blob 亦相同（`git ls-tree` 驗證）。
- 譯註聲稱逐項查證為真：glossary:128 provenance 現行僅「溯源（provenance）（指標語境）」（補錄建議屬實）；glossary:192/193/199 已收 parent/child/sibling/linked、entry/exit、active local；glossary:164 明言 order 形容詞語境「主動／被動」可不括注——導讀裸用有據。
- 外部連結（IB trigger method、Onixs FIX dictionary、nautilustrader.io API 參考）與 EN 同 URL；站內絕對路徑改完整 URL 的慣例已於譯註記錄。

### 5. 精準度 ✅

- mermaid 區塊與 EN **byte-identical**（fenced block 抽取後 `diff` 無輸出）——15 個狀態節點、全部邊與標籤逐字相同。
- 15 個狀態名全大寫逐字正確（清單×3 處＋表＋warning 引述）；API 名存在於 codebase：`is_closed`/`is_open`/`is_inflight`（`crates/model/src/enums.rs:1506` `pub const fn is_inflight`＋pyo3 `#[pyo3(name = "is_inflight")]`）、`OrderEmulator`、`SimulatedExchange`、`OrderExpired`、`OrderFactory`、`self.order_factory`、`self.order()`。
- Focus 3 通過：`rg "NO_TRIGGER|NO_TRAILING_OFFSET"` 於本檔零命中；觸發類型 9 值、追蹤偏移 4 值與 codebase enum 相符（`TriggerType::LastOrBidAsk=LAST_OR_BID_ASK`、`TrailingOffsetType::PriceTier=PRICE_TIER` 命中）。「以 `None` 表示」「且對…無效」（非因果）逐字對應 EN `None` 敘述句；codebase 側 `NO_TRIGGER`/`NO_TRAILING_OFFSET` 僅剩 Python 相容別名（docstring 明言非 enum 變體），譯文不提正確。
- REJECTED 列 `reconciliation` 與 `reason` 保持原文＝code 識別字處理正確（receipt #6 ①）；provenance／cause 語義（「可取得的來源資訊」「無法辨別原因屬 venue、本地或政策」）與 EN 逐點對應，三個原因面向無漏譯。
- FIX 表九列值（`1`/`2`/`3`/`4`/`K`/`J`/†/trailing peg×2）與 EN 逐字相同；腳註 † 語義完整。

### 6. Signal/Noise ✅

- High signal 保留完整：重疊分組語義、`is_closed` 判斷警告（含「棄置 venue 仍在處理的委託」後果）、圖僅主要轉換 vs 完整轉換集合的界線、到期後成交事件語義、REJECTED/CANCELED 終態＋查詢面——語義密度與 EN 等價。
- EN blockquote 引文（17–18、197–198、204–205 行）為 corpus 既有慣例（concepts/ 75+ 檔同式）；mermaid 逐字鏡射為翻譯專案慣例——不扣分。
- 譯註聚焦（對齊紀錄、glossary 待辦、URL/錨點慣例），無流水帳膨脹；無重複段落。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 自洽（計數） | 9 | 導讀「16 個狀態的定義表」——實際 15 列（ZH/EN 表各 15、`OrderStatus` enum 15 變體，均機械計數）。HEAD 已有此錯句，W2a 觸改同句未修正；corpus 僅此一處 |
| 🟡 | 自洽（術語映射） | 151 | 「後續的到期事件都會被拒絕」＝EN "rejected"；本頁映射 reject→駁回（29/163/200）、拒絕→denied（29/158），glossary:273–274 明言刻意區分。裸「被拒絕」在本頁讀作 denied，語義偏移 |
| 🟡 | 自洽（glossary 單一源） | 160 | RELEASED 列 emulation 語境用「釋放」，glossary:194 規定該語境＝「釋出（release）」；orders/ 群其餘頁面全用「釋出（release）」。receipt §8 既存待辦，指名本波次處置 |
| 🟢 | 精準（摘要指向） | 9 | 導讀「mermaid 生命週期圖（含到期後成交（fill）行為）」——mermaid 圖無任何 Expired 出邊，該行為在圖後文字段（143–151）；括注掛於「圖」略過指，可改「狀態流一節（含到期後成交（fill）行為）」 |

## 改善建議

1. **（🟡 計數）** 9 行「16 個狀態」改「15 個狀態」。corpus 已掃（`rg "1[0-9] 個狀態"` 僅此一處），無須跨頁同步。
2. **（🟡 術語）** 151 行「都會被拒絕」改「都會被駁回」，對齊本頁 29/163 行與 glossary denied/rejected 刻意區分。
3. **（🟡 glossary）** 160 行改「委託（order）已從 `OrderEmulator` 元件釋出（release）。」——glossary:194 條目已涵蓋 emulation 語境，直接對齊即清償 receipt §8 待辦。注意：advanced.md 的 OTO 語境「釋放」是另一未決分歧（glossary 未涵蓋 OTO 語境，advanced.md:385–387 已記），勿一併誤改。
4. **（🟢）** 導讀括注重掛到「狀態流一節」或改寫為「狀態流（含 mermaid 生命週期圖與到期後成交（fill）行為）」。
5. glossary 補錄 execution 語境 provenance（來源（provenance））——本檔譯註與 receipt §3 均已記，屬 glossary 變更非本檔變更。

## 機械驗證證據

| 檢查 | 命令 | 結果 |
|---|---|---|
| 對齊 commit | `git rev-parse '55c0e82053^{commit}'` | `55c0e82053142bce3a5cba4de4221d3929c2d3bc` |
| EN blob hash | `git hash-object docs/concepts/orders/index.md` ＋ `git ls-tree 55c0e82053 -- <path>` | 兩者均 `0982f6ac…` 與檔頭聲稱逐字相同 |
| 狀態數 | `rg -c '^\| \`[A-Z_]+\`'` 兩檔；`rg "pub enum OrderStatus" -A 80 crates/model/src/enums.rs` | ZH 15 列／EN 15 列；enum 15 變體（Initialized=1…Voided=15）→ 導讀「16」錯 |
| `NO_TRIGGER` 殘留 | `rg "NO_TRIGGER\|NO_TRAILING_OFFSET\|NO_OFFSET" <zh>` | 零命中（exit=1） |
| mermaid 逐字 | fenced block 抽取後 `diff` | 無輸出（byte-identical） |
| 連結存在 | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | `[OK] 1821 link(s) all resolve` exit=0（receipt 時點 1820，+1 為並行 worker 變更；本檔連結全解析） |
| 詞彙 gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | `[OK] 302 strict B-pairs, 0 bare occurrences` exit=0 |
| API 存在 | `rg "is_inflight" crates/model/src` | enums.rs:1506＋pyo3 `#[pyo3(name = "is_inflight")]` 命中 |
| enum 成員 | `rg "LAST_OR_BID_ASK\|PRICE_TIER" crates/model/src/enums.rs` | `TriggerType::LastOrBidAsk`／`TrailingOffsetType::PriceTier` 命中 |
| glossary 聲稱 | `rg` provenance／aggressive／parent order／release | 128（僅指標語境）／164（主動被動可不括注）／192–193／194（emulation＝釋出）全為真 |
| 計數錯誤擴散 | `rg "1[0-9] 個狀態" ai-analysis/` | 僅本檔 9 行一處 |
| pre-existing 判定 | `git show HEAD:<zh> \| rg "個狀態"` | HEAD 導讀已含「16 個狀態」——非 W2a 引入 |

> 註：本報告為 READ-ONLY 檢查（僅寫本報告檔）；link_check／term_gate 於本次檢查獨立重跑（混合 working tree，exit 皆 0），gate 輸出存 `.agent-tmp/consistency-orders/`。
