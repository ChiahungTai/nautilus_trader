# Receipt: funding_rate_update.md 對帳（Pilot 輕度案例）

- ZH 頁：`ai-analysis/docs-zh/concepts/data/funding_rate_update.md`
- EN 頁：`docs/concepts/data/funding_rate_update.md`
- 對齊區間：`2b5a5534e4..55c0e82053`（原檔頭 baseline → EP EN source pin）
- EN blob @ `55c0e82053`：`80bd363b64bf1677f9939f321e00b42c34338153`（`git rev-parse 55c0e82053:docs/concepts/data/funding_rate_update.md`）
- 日期：2026-10-17

## 變更清單與分類

| # | 變更（EN @ `2b5a5534e4..55c0e82053`） | 分類 | 處置 |
|---|---|---|---|
| 1 | Behavior 節新增首條 bullet：`Funding rates are cached by instrument when received.` | B（機械定位＋人工翻譯——新增句，無定義/否定詞/條件/預設值/API 變動） | 譯為「資金費率（funding rate）收到時會按金融商品（instrument）快取。」插入「行為」節首條，位置鏡像 EN 順序。術語依 glossary B 表：`資金費率（funding rate）`（glossary.md:144）、`金融商品（instrument）`（glossary.md:58）每次括注；`快取`＝C 表不括注（glossary.md:310）。句式對齊同群已譯慣例 `mark_price_update.md:27`（同款 EN 句「Mark prices are cached by instrument when received.」→「標記價格（mark price）收到時會按金融商品（instrument）快取。」） |

分類統計：A=0 / B=1 / C=0。diff 全量＝1 hunk／+1 行，無刪除、無改寫。

## 未涵蓋變更聲明

**未涵蓋變更＝零**：diff 區間內唯一變更（上表 #1）已譯入；其餘 EN 內容（Fields 表、Example、Related guides、首段）於區間內零變更，對應既有譯文未動。

## 檔頭更新

- `最後對齊` `2b5a5534e4` → `55c0e82053`
- 新增 `EN blob: 80bd363b64bf1677f9939f321e00b42c34338153`（本頁為 corpus 首個記錄 EN blob 的頁——格式採「原文行下新增一行 `> EN blob: `<sha>``」，供模板定稿參考）

## 驗證證據

| gate | 指令 | exit code | 輸出尾行 |
|---|---|---|---|
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | 0 | `[OK] link_check: 1659 link(s) all resolve` |
| term_gate（corpus 全量） | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | 1 | `[FAIL] 22 bare B-term occurrence(s):`（findings 全位於 `concepts/execution/algorithms.md` 10 筆＋`concepts/execution/reconciliation.md` 12 筆） |

term_gate 附註（預存失敗，非本頁造成）：

- 本頁 findings＝0（輸出中無 `funding_rate_update.md` 命中；新增行兩個 B 詞皆已括注）。
- 機械反證：`git stash push -- <本頁>` 後重跑 term_gate 仍 `exit=1` 且同樣 22 findings（`.agent-tmp/fru-term-gate-pre.txt`），stash pop 後本頁變更完整恢復——失敗全量來自未在本工單範圍的 execution 兩頁（已提交內容，非本 session 產物）。

## 殘留

- 本頁 Working tree 變更：`ai-analysis/docs-zh/concepts/data/funding_rate_update.md`（2 hunks：檔頭＋行為首條）＋本 receipt；未 commit（依約束）。
- term_gate corpus 紅燈屬 W0 產出頁（algorithms/reconciliation），建議回報主 session 裁定歸屬波次處理。
