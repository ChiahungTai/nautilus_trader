# Receipt：developer_guide/adapters.md 對帳（W2a 批次二）

- 目標頁：`ai-analysis/docs-zh/developer_guide/adapters.md`（EN `docs/developer_guide/adapters.md`）
- 對齊基準：`709d414aa8` → `55c0e82053`（EN blob `e7da814e4919921afa58b1bccf2530d24fad18ce`，已寫入檔頭）
- drift：1215+/453−（62 hunks，全 corpus 最大頁）；EN 由 ~1700 行增至 2475 行，zh 由 1269 行增至 1821 行
- 處置原則：依工單「C 類從寧＋大規模重構寧可整節重譯」；本頁以「新大節全文翻譯＋重構節整節重譯＋機械節（連字號正規化、`**Exit:**`→`**Exit**:`、句式合併拆分）不動」三軌處理

## 逐節分類→處置表

| 節 | 分類 | 處置 |
|----|------|------|
| 前言（Introduction） | A＋C（note 全文替換） | v2 字樣移除（A）；note 改譯為 Python adapter 介面指引＋樹內/樹外分界（C） |
| 符合規範（Conformance）首段 | C | 整段重譯（「forces the exception」→「makes the exception necessary」語意微移）；EN 引句同步更新 |
| Runtime 與 client 生命週期表 | B | 新列「確定性模擬｜維護中的 adapter」 |
| 執行與對帳表 | A | 錨點 `#bounded-massstatus-reports`→`#bounded-mass-status-reports`（EN 標題去非斷行連字號） |
| 共享基線（Shared baseline） | C | 整節重譯：sandbox/blockchain 改清單；新增 DST 強制段；表新增 `TaskGroup`＋`nautilus_common::live::dst`＋`duration_since_unix_epoch` 兩列；IEEE-754 段語意收緊（「圍堵不擴散」→「記錄例外且 f64 留在邊界內」） |
| 確定性模擬（Deterministic simulation） | B（全新大節） | 全文翻譯（ADAPTERS.md 分級、三類 gate、OKX 參考實作、三步證明） |
| Adapter 的結構 | C-lite | `data.rs`/`execution.rs` bullet 與 py-stubs 段句式重排，重譯受影響句 |
| Adapter 實作順序 Phase 0–9 | A | 僅連字號與 `**Exit:**` 標點，零改動 |
| 配置（config.rs） | C＋B | 遮蔽 `Debug` 規則改寫（`SecretString` 優先、僅兩條件才自訂）；新增欄位佈局表＋`None` 解析＋Python 簽名位置順序段（B） |
| 憑證與機密處理 | C＋B（最大擴充） | 整節重譯：新增 8 個子節（分類敏感值／共享機密型別／安全使用 SecretString／解析並共享憑證／投影到 Python／限定明文存續期／遮蔽診斷與傳輸錯誤／驗證憑證處理）＋重定向 warning；舊「絕不放進 INFO/DEBUG 日誌」段由「遮蔽診斷」子節取代 |
| 代號與金融商品身分 | A | 連字號，零改動 |
| venue payload 建模 | C＋B | Decimal bullet 移出→新子節「數值精度」（擴充 `from_decimal` 建構子＋`"25.000"` 三情境表＋銀行家捨入）；新子節「venue 列舉回退」（`#[serde(other)]`、`Unknown`/`Other`、安全關鍵 payload 保留）；權威/投影首句重譯 |
| client trait 與 factory | C＋B | `async_trait(?Send)` 段上移；新子節「client 命名與註冊」（`<Venue>ExecutionClient` 對稱命名、禁 `Live` 前綴、禁縮寫 `Execution`）；新子節標題「factory 輸入與快取擁有權」 |
| Adapter 擁有的狀態 | A | 句式重排，零改動 |
| 連線生命週期（connect） | C＋B | 就緒規則改三 bullet；新子節「執行事件發送端設置」（factory 建立＋client start 兩階段、thread-local 綁定語意） |
| 啟動順序 | 無 diff | 零改動 |
| 資料 client | A | 句式重排，零改動 |
| Order book 恢復的擁有權 | B（全新大節，約 90 行 EN） | 全文翻譯：逐訂簿同步／啟動恢復（四步驟）／恢復狀態與重試預算（8 次/180 秒、其後 1→15 分鐘）／快照接受／venue 規則與共享決策（6 venue 條列＋push/pull 兩家族）／Task 壽命與取消／命名與配置（`book_snapshot_timeout_secs` 預設 10 秒） |
| 執行 client | B | 新增 `validate_order` 集中驗證段 |
| 對帳回報 | C＋B（重構最大節） | 整節重構為 7 個 `#####` 子節：啟動大量狀態（自舊段拆出）／大量狀態的委託證據（B 新增）／部位回報進場均價（B 新增，`OpeningOnly`/precision 標記）／大量狀態時間戳合約（B 新增）／批量回報過濾器（擴充 in-flight/is_closed 規則）／單筆委託探查（自舊段拆出）／共享對帳變更（B 新增，逐 adapter 分類要求）；執行對帳說明段自節尾移至方法表後 |
| 手續費失敗處理（3 子節） | C-lite | 三子節改 bullet 句式，重譯受影響句（語意不變） |
| 有界的大量狀態回報 | C＋B | `reports_complete` 改雙條件 bullet；新增 `:::danger` 區塊「部位回報解析即市場曝險」；身分欄位段句式拆分 |
| 對帳期間的金融商品解析 | C | 歷史查詢段刪「引擎只對宣告 lookback_start…」句，改為「部位效應」三 bullet |
| 追蹤中與外部的執行更新 | C＋B | 身分/情境改雙 bullet；新子節「觸發後的父委託與子委託」「不完整與遲到的更新」 |
| 事件排序與去重 | C＋B | 前置生命週期事件改雙條件；新增跨串流父/子序列化三 bullet |
| 委託指令結果政策 | C＋B | 開頭加執行政策連結；本地失敗拒絕改雙條件 bullet |
| 為證據類別命名 | C-lite | 三處句式重譯（語意不變） |
| 將診斷與原因分離 | C＋B | 新增不透明錯誤日誌段 |
| HTTP：Client 結構／請求流程 | A＋C-lite | 分頁句「分頁程式碼也要測試」→「分頁測試涵蓋」 |
| 請求簽章與認證 | A | 句式改編號清單，語意不變，零改動 |
| 以操作安全性把關重試 | C（語意大擴充） | 整節重譯：安全測試連結、三條件、`POST`/`DELETE` 反例、session-token 三條件、重試窗口含成交後、Betfair 45s/60s 例 |
| 保留身分與歧義性／處理退避與終止 | A | 句式重排，零改動 |
| 測試重試行為 | C | 首 bullet 擴充（非 `GET` 唯讀重試、mock server 恰收一次） |
| 重試閘門符合規範 | B（全新子節） | 全文翻譯含 10 adapter 現況表 |
| 速率限制 | A | 零改動 |
| WebSocket：認證／訂閱管理 | A | 句式重排，零改動 |
| 訊息路由 | C | 「絕不記錄原始已認證幀」→「絕不記錄原始認證幀或 schema 可能含機密材料的幀」＋伺服器控制原因排除出診斷 |
| 重連與關閉 | B-lite | 心跳段後新增 `####` 子標題「重連擁有權」「關閉」（內容自舊段分拆，語意不變） |
| 背壓 | A | 零改動 |
| Task 管理 | C＋B（重構大節） | 整節重構：新增擁有權分類表（5 類）；新節「Task 儲存與觀察」（`TaskHandles` vs `TaskGroup`、`TaskRef` 唯讀）；「啟動 async task」→「透過 task 群組 spawn」（code sample 改 `command_tasks.spawn`）；新節「關閉並重開 task 世代」（四階段）；CancellationToken 段重譯（世代群組取 token） |
| 測試（邊界表） | A | `tests/python.rs`→`tests/integration/python.rs` |
| Rust 測試 | C＋B | rstest 政策段上移至節首；拆出子節「夾具與解析器斷言」「client 同步」（後者新增通知優先同步規則） |
| 功能與整合測試 | A | 零改動 |
| 驗收測試 | C（語意反轉，高風險） | Python tester 由「預設不連線需 `--run`、執行需 `--live-orders`」反轉為「模組常數設定、執行即連線；執行 tester 預設下真實委託、`dry_run=False` 宣示選項」 |
| Python 邊界測試 | A | 零改動 |
| 標準基準測試 | B | 表尾新增 Lighter BENCHMARKS.md 連結句 |
| 模糊測試／文件／測試 spec 參考 | A | 連字號，零改動 |
| 導讀／譯註（zh 專屬） | — | 導讀改寫反映新內容；譯註 2/3 更新（`#####` 子節清單、新詞處理） |

統計：A（機械，零改動或錨點級修正）約 24 節；B（新增段落/子節/大節，全文翻譯）約 15 處；C（整節或整段重譯）約 17 節。

## C 類重譯要點（每節最易錯三件事）

- **共享基線**：①DST 由「基線之外的可選能力」反轉為「維護中 adapter 的必要條件」——舊譯該句必須刪除改向；②表列 Task 生命週期是 `TaskGroup`＋`TaskHandles` 兩項；③IEEE-754 段由「不向內擴散」改為「f64 保持在邊界之內」（方向描述互為鏡像，逐字對照）。
- **憑證與機密處理**：①四類值分類表中「憑證身分」與「機密材料」的診斷輸出不同（預設遮蔽 vs 恆 `<redacted>`），不可一併譯成「遮蔽」；②`into_inner()`（轉移所有權）與 `expose_secret()`（借用明文）的使用時機相反；③HTTP URL 政策只控制 `HttpClient` 附加的 URL 情境，TLS 憑證錯誤仍可能含主機名稱——例外句不可省。
- **對帳回報**：①`open_only` 保留「open **或** in-flight」（`SUBMITTED` 是 in-flight 不是 open）——條件詞或漏譯即反義；②時間戳合約三原則是「收集前擷取／一致時鐘／保留界限」，完成時間與零時間戳的兩個反例後果方向相反；③「共享對帳變更」要求逐 adapter 分類（受益/不受影響/有風險）並引用程式碼，是流程義務不是描述。
- **有界的大量狀態回報（danger 區塊）**：①「回報即部位本身」＋「對帳容差內對齊或失敗封閉」是 fail-closed 雙句，拆開即弱化；②「只對 venue 明確陳述的事實發布」與「不要為四種情況發布」是正反清單，不可合併；③零部位回報的前件是「涵蓋證明」，缺失或失敗的回應不能確立。
- **以操作安全性把關重試**：①安全測試三條件全是否定式（不可能二次套用/改動未指名委託/回報成功為拒絕）；②重試窗口「不只是委託掛帳期間」——含成交或取消之後、延伸到 venue 去重時鐘到期；③Betfair 數字（45 秒預算在 60 秒 `customerRef` 窗口內）方向不可倒置。
- **Task 管理**：①「唯讀觀察不使 task 成為明確單例」——`TaskRef` 與群組擁有權的分界；②`begin_shutdown`（同步、不阻擋 runtime）與 `finish_shutdown`（非同步、雙界限）階段不可互換；③`start_generation` 只在排空後重開——逾時保留 handle 且准入保持關閉。
- **驗收測試（語意反轉）**：①新舊安全模型完全相反（舊：CLI 旗標 opt-in；新：模組常數＋預設真實委託）；②`dry_run=False` 是「宣示選項存在」的動作而非啟用 dry-run——Boolean 名與動作方向相反，最易譯反；③「執行前先檢視 Rust tester」保留，但舊「讓新執行 tester 預設 dry-run」義務已刪除。

## 新術語待辦（glossary 未收，首現已括注，待裁決）

- out-of-tree／in-tree（樹外／樹內 adapter）——保留英文＋首現括注
- episode（恢復事件段）——`BookSync` 語境，中譯「事件段（episode）」
- push／pull（恢復家族：推送／拉取）——order book recovery 語境
- companion trades（伴隨交易）——reconciliation 頁已有同譯法，建議正式入表
- entry average（進場均價）——reconciliation 頁既有譯法，建議入表
- safety test（安全測試）——policies 頁既有譯法，建議入表
- zeroizing owner（會歸零的擁有者）／redacting type（具遮蔽能力的型別）——憑證節描述性譯法
- event段（episode）與恢復家族命名若入 glossary，需同步 okx/derive 整合頁（未譯，無立即影響）
- `擁有權（ownership）`：glossary 登錄為「所有權（ownership）」，本頁沿舊譯「擁有權（ownership）」保持同頁一致（term_gate 不生 finding，因「擁有權」非登錄詞形）——**待 corpus 層裁決是否統一**

## 待分流清單

無。本頁 EN 內容無移往他頁者（舊 note「Python v2 將提供對等 API」被 python_adapters.md 指引取代，屬失效而非搬移）。

## 未涵蓋變更＝零聲明

除上表所列外，`709d414aa8..55c0e82053` 對 `docs/developer_guide/adapters.md` 的所有 hunk 均已處置；未處理的 diff 內容為零。Phase 0–9 表格、mermaid 圖、測試 spec 參考、文件節僅有連字號/標點級差異，譯文無需變動。

## 驗證輸出節錄

```text
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
exit=0
[OK] link_check: 1752 link(s) all resolve

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
exit=0
[OK] term_gate: 266 strict B-pairs, 0 bare occurrences
```

（term_gate 首跑曾出 19 findings，全數為本次新增譯文的裸 B 詞——已逐項修正後複驗為 0。）

## 並行變更聲明

工作期間 working tree 另有同波次四頁由其他 worker 修改中：`concepts/data/index.md`、`concepts/networking.md`、`developer_guide/rust.md`、`developer_guide/spec_exec_testing.md`（receipts/data-index.md、networking.md、dg-rust.md、dg-spec-exec-testing.md 已存在）。上述兩 gate 在含這些並行修改的樹上執行且全綠（link_check 1752 連結、term_gate 0 findings），計數差異無需歸因。
