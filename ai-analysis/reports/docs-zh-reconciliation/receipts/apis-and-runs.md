# Receipt: concepts/backtesting/apis-and-runs.md 對帳（W2b 尾段）

- ZH 頁：`ai-analysis/docs-zh/concepts/backtesting/apis-and-runs.md`
- EN 頁：`docs/concepts/backtesting/apis-and-runs.md`
- 對齊基準：`77ca77bd8d` → `55c0e82053`（EN blob `6a0ea07b54c0e8d47a67a1eed5f05170c738e674`）
- diff 規模：75+ / 20−（8 hunks，合計 95 行）
- 分類統計（以 EN 節為單位）：A 類 2 節／B 類 2 節／C 類 3 節／無 diff 5 節
- 風險等級：中（回測 API/run 管理域；C 類節涉及刪除句與否定/條件重構，從寧認定）

## 逐節分類與處置

| EN 節 | 分類 | 處置 |
|---|---|---|
| （檔頭導言，無標題） | A | low-level／high-level 加 bold 強調——ZH 套用「**低階**／**高階**」；另修復舊譯「（data catalog）（data catalog）」雙重括注殘留 |
| H2 Choosing an API level | 無 diff | 不動 |
| H2 Low-level API（引言＋code） | 無 diff | 不動（code sample 逐字核對＝一致） |
| H3 Loading data | C | 整節重譯（見要點 1）；移除舊譯殘留的 EN blockquote 藝術品 |
| H3 Streaming batches manually | A | 三處微調套用：**streaming mode** 加粗、`end()` 句拆分（「這會將計時器沖刷…」）、分號改句號（「分塊（chunk）。直接使用引擎…」） |
| H2 High-level API | B | code sample 逐字更新（`from decimal import Decimal`、`MakerTakerFeeModel`／`NautilusDataType` import、venue 增 `fee_model=MakerTakerFeeModel(Decimal("0"), Decimal("0"))`、`data_type="QuoteTick"` → `NautilusDataType.QuoteTick`）＋新增兩段（fee 歸屬、`chunk_size` 有效範圍 `[1, 1_000_000]`）翻譯 |
| H3 Order book delta replay | B | **全新節**全文翻譯（見新術語待辦）；標題「Order book delta 重放」沿 data/index.md 既有連結文字與 A 詞規則（order book／delta 保留英文） |
| H2 Shutdown on error | C | 整節重譯（見要點 2）；prose 重構為「在 `shutdown_on_error=True` 下：」兩 bullets；移除舊譯殘留 EN blockquote |
| H2 Repeated runs（頂層，至首個 H3 前） | C | 整段重譯（見要點 3）；合併句刪除、bold 標籤對位、bullet 語義精確化 |
| H3 Use fresh nodes for independent runs | 無 diff | 不動 |
| H3 Reuse loaded data for parameter runs | 無 diff | 不動（code sample 逐字核對＝一致） |

ZH overlay 節（非 EN 鏡像）：導讀——補入 `fee_model` 歸屬 venue 配置與 order book delta 批次重放兩主題；譯註——第一條補 `chunk_size` 有效範圍，新增第四條（fee 歸 venue 層級、零費率須明確配置）與第五條（`F_LAST` 收批硬規則、`batch_deltas=False` 退路），指向 data 索引頁的 `F_LAST` 硬規則。

## C 類節重譯要點（每節最易錯三件事與處理）

1. **Loading data**：① EN 刪除「The engine copies each input sequence.」——舊譯「引擎會複製每段輸入序列。」必須隨刪，語義由 **Input ownership** 標籤承接；沿用舊句會多陳述一條 EN 已不存在的宣稱；② 新增 bold 標籤對位「**執行就緒**：」（Run readiness）與「**輸入所有權（input ownership）**：」（Input ownership；ownership 為 B 詞，標籤形式補括注）；③ 就緒條件鏈三段（預設 `sort=True`／`sort=False` 標記尚未就緒／除非後續 `add_data(..., sort=True)` 已恢復）否定詞「尚未就緒」逐字核對。另清除本節殘留 EN blockquote（舊譯將首兩句原文留在譯文後）。
2. **Shutdown on error**：① 「Rust logger error records」限定詞在新版明寫——舊譯「錯誤記錄…仍然會請求關閉」未標來源，重譯補「Rust 日誌器的錯誤記錄」；② 兩 bullets 正負方向不可互換——「即使被元件過濾器或 `bypass_logging=True` 抑制，仍然會請求關閉」vs「Python 的 `logging.error(...)` 呼叫不會請求關閉」；③ 條件子句「when ... suppress them」是「仍然請求關閉」的前提而非後果，譯為「即使…被抑制…仍然」。另清除本節殘留 EN blockquote。
3. **Repeated runs 頂層**：① EN 刪除合併句「It keeps data, instruments, venues, actors, strategies, and execution algorithms registered.」——內容由 **Retained data and registrations** 清單承接，舊譯首段第二句須刪，不得殘留重複敘述；② bullet 精確化「Instruments and venue configuration」→「Registered instruments and venues, including venue configuration」——譯「已註冊的金融商品（instrument）與 venue，包括 venue 配置」，範圍從兩物並列改為註冊集＋配置附屬，不可沿用舊形；③ bold 標籤「**Cleared state**」／「**Retained data and registrations**」對位「**清除的狀態**」／「**保留的資料與註冊**」（「清除」屬 SKIP_ZH 碰撞詞，不強制括注）。另修復舊譯「金融商品（instrument）（instrument）」雙重括注殘留。

## 新術語待辦（禁自改 glossary，待詞表補錄）

- **frictionless baseline** →「無摩擦基準（frictionless baseline）」首現括注——glossary 未收；候選 B 詞。
- **Input ownership**（bold 標籤複合形）→ 以「輸入所有權（input ownership）」處理——「ownership」已為 B 詞（Rust 語境註記），本頁為 Python 資料載入語境的複合標籤，歸屬（B 複合或自然化）待詞表裁決。
- 沿用既有詞表／家族先例（非新增）：one-shot＝一次性（one-shot）（C 表既有）；order book／delta 保留英文（A 表）；收批、book 事件（data/index.md、order_book_deltas.md 先例）；撮合引擎（matching engine）、資料引擎（data engine）、回呼（callback）、分塊大小（chunk size）皆逐次括注。

## 待分流清單

無——EN 無內容移往他頁（本波新增的 Order book delta replay 節為本頁原生，data/index.md 既有連結指向本頁此錨點，方向相反且已成立）。

## 未涵蓋變更聲明

**零**——diff 8 個 hunk 全數落入上表節次；EN 節結構與 ZH 節結構一一映射（新 H3 已建），無未知去向或重複節。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1835 link(s) all resolve        # exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 319 strict B-pairs, 0 bare occurrences   # exit 0
```

本頁 0 findings（雙 gate corpus 全綠，exit 0）；未跑 `--drift --en-ref`（dirty tree fail-closed 設計行為，commit 後由主 session 統一驗）。

## 並行變更聲明

工作期間 working tree 另有他頁修改：`bar-execution.md`、`fill-models.md`、`markdown_style.md`、`test_datasets.md`（各有對應 receipt 產出中／已產出）。本頁 gate 計數（1835 links／319 B-pairs）涵蓋這些並行頁，兩 gate 均 exit 0，無計數差異需歸因。

## 模板反饋

- 工單「EN 同路徑」表述易誤導：EN 實際位於 repo 根 `docs/concepts/backtesting/`，ZH 在 `ai-analysis/docs-zh/concepts/backtesting/`——本次靠 ZH 檔頭「原文」連結解析成功；建議後續工單直接給 EN 的 repo 相對路徑（`docs/...`）。
