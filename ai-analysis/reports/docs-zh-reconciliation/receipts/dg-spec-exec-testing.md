# Receipt：developer_guide/spec_exec_testing.md 對帳（W2a 批次二）

- ZH：`ai-analysis/docs-zh/developer_guide/spec_exec_testing.md`
- EN：`docs/developer_guide/spec_exec_testing.md`
- 對帥基準：`68975d9347` → `55c0e82053`（drift 328+/255−；EN blob `9fdfb8fe9d3fe7b5b93f037ceeecb9d622ce8547`）
- 完成後檔頭已寫入：最後對齊 `55c0e82053` ＋ EN blob `9fdfb8fe9d3fe7b5b93f037ceeecb9d622ce8547`

## 逐節分類→處置表

| 節／區域 | 分類 | 處置 |
| --- | --- | --- |
| 正文 intro（"Use this test matrix..."） | A | 套用：刪「本節定義一套嚴謹的」改「使用這套測試矩陣」；句讀對齊 |
| 前置條件 demo/testnet bullet | A | 句讀對齊（；→。） |
| Python node 設置段 | C | 整段重譯：EN 刪除 legacy `TradingNode` 句，譯文同步刪除 |
| Python node code | A | `LiveExecEngineConfig` → `LiveExecutionEngineConfig`（import＋呼叫處） |
| **時間戳尺度（timestamp scale）整節** | B | 新增整節翻譯（20 行；`10^16`／`000000000`／116 天／1970-01-01 逐字核對） |
| 全檔 label 樣式（`**X:**`→`**X**:`） | A | 機械置換 107 處（Python 配置 36＋Rust 配置 33＋注意事項 35＋預期行為 1＋通過準則 2） |
| TC-E01 注意事項末 bullet | A | ；→。 |
| TC-E03 通過準則＋新增注意事項 | A＋B | 句讀；新增 2-bullet 注意事項（否定斷言：映射 `OrderCanceled` 非 `OrderRejected`） |
| TC-E04／E05／E06 表格 cell | A | ；→。（4 處） |
| TC-E13 通過準則 | A | ；→。 |
| TC-E14 注意事項 | C | 重譯：否定清單擴充「（而非 `OrderExpired` 或 `OrderRejected`）」 |
| TC-E15／E18／E19 | A | ；→。（3 處） |
| TC-E20 注意事項 bullet 4-5 | A | 重構句對齊（「檢查未成交委託回報，確認該委託仍出現在其中」） |
| Group 3 表格 TC-E22/23、TC-E21-23 各 cell | A | EN 非斷行連字符（U+2011）標準化，ZH 無對應變更 |
| Group 4 表格後新增段落 | B | 新增翻譯：`trigger_limit_order_maintenance_once` 相容性驗證規則 |
| **TC-E30 整節** | C | 整節重譯：操作 cell 刪「市場移動時＋config 引用」；注意事項 4-bullet 全重寫（one-shot 觸發、安靜 book 非結論不明、無旗標時 drift 等待＝結論不明非失敗）；Python／Rust config 各＋1 行 |
| TC-E31 | B＋C | 操作 cell 對齊；新增注意事項（引用 TC-E30 指引）；config 各＋1 行 |
| TC-E32 | B＋C | 操作 cell 對齊；新增 2-bullet（one-shot 取消重送時序、無移動＝結論不明）；config 各＋1 行 |
| TC-E33 | B | 操作 cell 微調；新增注意事項（引用 TC-E32）；config 各＋1 行 |
| TC-E34／E36 通過準則 | A | ；→。 |
| TC-E40／E42／E43 | A | ；→。（4 處） |
| TC-E41 | A＋B | ；→。；新增注意事項（`cancel_all` 帳戶級範圍警告＋隔離選項） |
| **TC-E44 注意事項** | C | 重譯：新增 `Strategy.cancel_order`／order manager 本地過濾 bullet（第二次 cancel 屬結論不明）；末 bullet 改「以 venue order ID 提交 `CancelOrder`」具體化；同步更新頁內 EN 引文 block |
| TC-E50／E52 事件序列 | A | ；→。（3 處） |
| TC-E60／E61／E62／E63 | A | ；→。（5 處） |
| **結果不明的失敗 intro 段** | C | 重譯：本地準備失敗例外改兩條件句式（已知未送出＋可歸因單一命令，兩者成立才可發駁回） |
| TC-E70／E71／E72／E73 通過準則 | A | ；→。（5 處，含 TC-E70 注意事項） |
| **TC-E72 注意事項 bullet 2** | B | 新譯：`OrderRejected` 常規路徑＋對帳可合成＋連結 [終態對帳來源](../../../docs/concepts/execution/policies.md#terminal-reconciliation-provenance)（EN policies.md:256 錨點已驗存在；corpus 慣例＝連 EN 原文） |
| TC-E80／E82／E83 | A | ；→。（3 處） |
| **TC-E84 注意事項** | C | 重譯：`external_order_claims` → `external_order_instrument_ids`（策略註冊建立 active claim 語義）；新增 mass-status EXTERNAL 比對與 `ts_event` 奈秒 2 bullets |
| TC-E85 注意事項 | B | 新增 2 bullets：歷史重放零手續費→REST 費用翻轉屬預期；`ts_event` 奈秒要求 |
| TC-E88／E89 | A | ；→。（5 處）＋ 2 bullet 句構微調（語義不變） |
| Group 10 intro／TC-E92／E94／E96／E100 | A | ；→。（6 處，含 baseline 即有的 cell 變異一併對齊） |
| ExecTester 配置參考 intro | A | 「全部參數」→「每個參數」；句讀 |
| 配置參考表 | A＋B | `external_order_claims` 列改名 `external_order_instrument_ids`；新增 `trigger_limit_order_maintenance_once` 列（bool／False／群組 4） |

分類統計（以節／hunk 群組計）：A 機械 ≈38 組｜B 新增段落翻譯 9 組（timestamp scale 整節、Group 4 驗證段、TC-E03/31/32/33/41/72/85 注意事項、配置表新列）｜C 語義重譯 8 節（Python node 設置段、TC-E14、TC-E30、TC-E31、TC-E32、TC-E44、結果不明 intro、TC-E84）。

## C 類重譯要點（每節最易錯三件事）

- **Python node 設置段**：① legacy `TradingNode` 整句刪除（非改寫）② `LiveNode.builder(...)` 由「使用」改「呼叫」③ 不得殘留「目前以 Rust 支撐的 PyO3 adapter」舊語義。
- **TC-E14 注意事項**：① 否定清單擴充為二（`OrderExpired` 或 `OrderRejected`）② 「驗證 `OrderCanceled` 事件」→「驗證 `OrderCanceled`」（刪「事件」以對齊 EN 原文名詞形）③ 分號斷句。
- **TC-E30**：① 操作 cell 不得再提「市場移動時」或 `modify_orders_to_maintain_tob_offset=True`（EN 已刪）② 「quiet book is not inconclusive」＝有旗標時安靜 book 不構成結論不明（正向保證），與「無旗標時 no movement＝inconclusive, not a failure」方向相反，勿混譯 ③ one-shot 啟動後停止該側後續維護＝「不會立即改回 TOB 目標」。
- **TC-E31／TC-E32**：① 注意事項以「同 TC-E30／E32 指引」引用，勿複製展開 ② TC-E32 時序：第一次 `OrderAccepted` 即請求取消→`OrderCanceled` 後才提交重送單 ③ 「No movement and no replacement is inconclusive, not a failure」的「非失敗」是通過判讀關鍵。
- **TC-E44**：① 新 bullet 的主詞是 `Strategy.cancel_order`＋order manager（本地層，非 adapter）② 「A second cancel_order that never leaves the process」＝從未離開行程→結論不明（不是通過也不是失敗）③ 末 bullet 具體化為「以 venue order ID 提交 `CancelOrder`、於委託終態後」；頁內 EN 引文 block 須同步改。
- **結果不明的失敗 intro**：① carve-out 語義改為顯式兩條件（must be known not sent／must be attributable to one command）② 「If both conditions hold」＝必要條件集合，譯「兩個條件都成立時…才可以」保留許可語氣 ③ 與下方 7 條通過準則的第 4、5 條（本地取消／修改準備失敗）需一致，未動那些準則。
- **TC-E84**：① 參數改名非同義詞替換：`external_order_instrument_ids` 語義＝「strategy 註冊時建立 active claim」② 未認領＝EXTERNAL 顯示；比對基準＝venue 未成交委託端點（非 mass-status 總長）③ `ts_event` 奈秒要求即使 venue 秒級也成立（與新 timestamp scale 節呼應）。
- **模糊失敗相關（TC-E03）**：① 「maps to `OrderCanceled`, not `OrderRejected`」是否定斷言，漏譯「非」即反向 ② 主詞是「未成交的模擬市價單」非模擬行為。

## 新術語待辦（glossary 未收，首現已括注；待裁決）

- inconclusive → 結論不明（inconclusive）——本頁測試判讀核心詞，高頻（TC-E30/32/44）
- timestamp scale → 時間戳尺度（timestamp scale）——新節標題
- one-shot → 一次性（one-shot）——限價維護單發觸發
- account-wide → 帳戶級（account-wide）——cancel_all 範圍
- active claim → 活躍認領（active claim）——`external_order_instrument_ids` 語義
- nanosecond 奈秒、wall-clock 掛鐘（glossary 已有 wall-clock；奈秒未登錄）

## 待分流清單

無（EN 內容無移往他頁；舊 Python node 段的 legacy `TradingNode` 句為 EN 刪除，非搬移）。

## 未涵蓋變更＝零聲明

`git diff 68975d9347..55c0e82053 -- docs/developer_guide/spec_exec_testing.md` 全部 1613 行 diff hunk 已逐 hunk 分類處置如上表；無未處置 hunk。ZH 導讀、譯註 1-4 為 ZH 專有內容（EN 無對應），本次僅同步 TC-E44 對應之頁內 EN 引文，其餘未動。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1744 link(s) all resolve
exit=0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[FAIL] 5 bare B-term occurrence(s):
  developer_guide/adapters.md: 「符合規範」（conformance）…
  developer_guide/adapters.md: 「所有權」（ownership）…（×2）
  developer_guide/adapters.md: 「閘門」（gate）…（×2）
exit=1
```

- link_check：corpus 全綠（1744 links），exit 0。
- term_gate：exit 1 之 5 findings 全位於 `developer_guide/adapters.md`＝**非本頁**（本頁 0 findings，硬要求達成）。

## 並行變更聲明

工作期間 working tree 另有其他檔案被修改（W2a 批次二並行 worker）：`concepts/data/index.md`、`concepts/networking.md`、`developer_guide/adapters.md`、`developer_guide/rust.md`、新增 `receipts/data-index.md`。term_gate 的 5 個 findings 位於 `adapters.md`（該檔 HEAD 版已含相關詞，屬並行頁面範圍）；link_check 計數 1744 含並行頁面之連結。本工單僅改 `spec_exec_testing.md`＋本 receipt。

## 模板反饋

- EN 本波對 `**Label:**` → `**Label**:` 與 cell 內 `;` → `.` 做全檔風格掃蕩（各約 40 處），屬 A 類但編輯量大；ZH 對應採 replace_all＋逐一殘留掃描（`rg '；'` 收斂至 3 處譯文內部標點）。建議後續工單對此形態直載註明「全檔 label/句讀掃蕩預期」，減少分類表膨脹。
- baseline 前即存在的 ZH/EN 標點變異（如 TC-E94/96/99 cell）不在 diff 內但會被 R5 逐 cell 對照撞上；本次一併對齊（6 處），建議模板明示「允許順帶對齊 baseline 標點變異」。
