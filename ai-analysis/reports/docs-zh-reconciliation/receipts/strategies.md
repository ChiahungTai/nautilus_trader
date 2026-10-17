# Receipt：concepts/strategies.md 單頁對帳（W2a 批次三）

- zh 頁：`ai-analysis/docs-zh/concepts/strategies.md`；EN：`docs/concepts/strategies.md`
- 對齊基準：`3d76a6d689` → `55c0e82053`（EN blob `f51fa399a7054b828500ee7bcfed4abc0c38feea`）
- drift：254+/118−（`git diff --stat` 372 行變動）
- 檔頭已寫入「最後對齊 `55c0e82053`」＋EN blob 行。

## 逐節分類→處置表

| EN 節 | 分類 | 處置 |
|---|---|---|
| 開頭段落（building blocks 刪除／兩部分措辭） | A | 套用：刪「構件（下文討論）」對譯 |
| :::tip → :::note（backtest/live differences） | **C** | 整塊重譯＋新連結 live.md#backtest-and-live-differences |
| :::info Rust 實作（重排兩段） | A | 套用分段 |
| Handlers（bold most-specific） | A | 加粗套用 |
| Stateful actions（e.g.→for example） | A | 譯文已是「例如」，無變動 |
| Data handling 程式碼（`OrderBookDepth10`→`OrderBookDepth`） | **C**（API） | import＋兩個 handler 簽名同步（code 逐字） |
| Handler example 開頭措辭 | A | 語義不變，譯文保留 |
| Clock and timers／Current timestamps 開頭 | A | 套用精簡措辭 |
| Time alerts（not a latency guarantee） | **C** | 整段重譯＋EN blockquote 對照 |
| Timers（新 live 固定時長逾期段落） | B | 新譯 |
| Calendar timers（整節：code＋4 段＋Rust admonition） | B | 全節新譯；code 逐字；三段 dense 語義附 EN blockquote |
| Portfolio ValueError 段（reword） | A | 語義不變，保留 |
| Trading commands 開頭／Submitting orders（OrderFactory、routing intro） | A | 套用新措辭 |
| TWAP 範例後新增 Execution algorithms 連結 | B | 新譯（衍生委託（spawned order）） |
| Canceling orders（routing bullets 語義反轉＋`strategy_only` warning） | **C**＋B | 整節重譯；新 warning 譯出（廣域取消路徑） |
| Modifying orders（warning 改 RuntimeError 語義；ModifyOrder 可達 ExecutionAlgorithm；info admonition 重寫） | **C** | 整節重譯（詳下） |
| Market exit（step 4 措辭；stop() 達上限語義；backtest managed stop warning） | **C**＋B | C 段重譯；新 warning 譯出（管理式停止（managed stop）） |
| Closing positions（execution.md→execution/） | A | 譯文已是 index.md 形式 |
| Strategy configuration（Rust `__new__` 機制描述＋三件事＋同名欄位 `TypeError`） | **C** | 整段重譯（MIGRATION_V2 新模式） |
| 配置範例程式碼（刪 `_CUSTOM_FIELDS`／`__new__`；加 `*` keyword-only） | **C** | code 逐字替換 |
| `self.config` 分離段 | A | 套用措辭（初始設定 vs 變動狀態） |
| 單一 instrument note | A | 語義不變，保留 |
| Claiming external orders（整節） | B | 全節新譯；譯詞沿用 reconciliation.md（認領／物化（materialize）／外部委託（external order）／空倉（flat）／所有權（ownership）） |
| Managed GTD expiry（開頭 reword；cancel-rejected 新段落） | A＋B | A 保留；B 段新譯（駁回（rejected）語境） |
| Multiple strategies 開頭（bold／owns） | A | 套用 |
| Order ID tag（`__new__` 轉發→以該關鍵字建構） | **C** | 相依敘述重譯；其餘 reword 保留 |
| safety note／Rust info／Related guides | A／無變動 | 保留 |

統計：hunk 級 A 17｜B 7｜C 8（C＝節級就高後：tip→note、Data handling code、Time alerts、Canceling orders、Modifying orders、Market exit、Strategy configuration（含 code）、Order ID tag）。

## C 類重譯要點（每節最易錯三件事）

1. **tip→note（backtest/live）**：① 舊 tip「同一份原始碼可用於回測與 live」已換成帶 but 的 note——漏譯六項差異清單（venue、傳輸、時序、持久化、外部活動、對帳）即語義倒置；② admonition 類型 :::tip→:::note 不可沿用；③ 新連結錨點 `#backtest-and-live-differences` 指向 EN live.md（zh 連結慣例＝連 EN 原文）。
2. **Time alerts**：① 舊譯「延遲數微秒」是具體數字承諾，新 EN 明確否定——「警示時間不是延遲保證」，照舊譯即錯；② "scheduling and queued work" 是兩個來源（排程＋排隊工作），不可合併成「系統延遲」；③ live trading 為 B 詞須括注。
3. **Canceling orders**：① `cancel_all_orders` 語義反轉——舊「扇出（open/inflight→ExecutionEngine、emulated→Emulator、algo 逐一取消）」改為「逐一取消＋同 cancel_order 路由＋失敗續試其餘＋彙總 RuntimeError」，保留舊扇出敘述=錯誤；② 新增 `strategy_only=False` 廣域路徑（跨 strategy 取消風險）；③ `cancel_order` 第一顆 bullet 新增「非 emulated」限定詞。
4. **Modifying orders**：① 最大陷阱——舊 info「ModifyOrder 永遠不會路由到執行演算法」已刪除，新路由 bullets 允許送達 `ExecutionAlgorithm`（本地活躍＋`exec_algorithm_id`），沿用舊敘述=語義相反；② warning 從「至少一值須不同」改為 RuntimeError 語義＋`PENDING_UPDATE` 重送允許＋檢查順序（先於 closed/pending-cancel 檢查）；③ 新 info：演算法「拒絕而不發事件」的原因是排程以計算數量為鍵——「拒絕」是 refused 不是 denied/rejected 的 B 詞語境。
5. **Market exit**：① stop() 結束條件從「出清後」擴為「出清**或達 `market_exit_max_attempts`**」，且達上限可能殘留未落定委託／部位；② 新 backtest warning 的因果鏈（首次檢查排在結束時間之後→引擎已完成 timer flush→無回呼觀察→RUNNING/ERROR 假象）順序不可調換；③ EN 流程表第 4 步編號誤植「1.」，zh 沿用 4 並記譯註。
6. **Strategy configuration（核心）**：① 新三件事模式＝keyword-only 引數＋`**_kwargs`＋不帶引數 `super().__init__()`——與舊 `_CUSTOM_FIELDS`＋`__new__` pop 模式互斥，舊模式任何殘留＝錯；② 「忽略無法辨識的關鍵字」是新保證（舊文說的是轉發基底欄位）；③ 同名欄位後果從「誤匹配」改為「兩個建構子都讀取＋`TypeError`」；code sample 已逐字替換（機械 diff 26/26 全等）。
7. **Order ID tag**：① 「子類別透過 `__new__` 轉發該 tag 時亦然」→「以該關鍵字建構時亦然」——新模式下 `__new__` 轉發不存在，殘留舊敘述=跨節矛盾（與第 6 點相依）；② 其餘 reword（Thus／句讀）語義不變。
8. **Data handling code**：純 API 更名，import＋`on_book_depth`＋`on_historical_book_depth` 三處同步，缺一即與 API 參考斷裂。

## 新術語待辦（glossary 未收，禁自改——留主 session 收錄）

- 日曆計時器（calendar timer）——新節標題與導讀用詞
- span 字串（span string）——`set_timer_zoned()` 的 interval 參數語境
- 管理式停止（managed stop）——`manage_stop` 語境
- 廣域取消路徑（broad cancellation path）——`strategy_only=False` 語境
- 僅限關鍵字（keyword-only）——Python 官方 zh-TW 譯法，config 子類別模式核心詞
- 認領／作用中認領（claim／active claim）、執行客戶端（execution client）——沿用 reconciliation.md 既有自然化譯法（非本頁首創），建議一併入表
- 既有待辦續存：市場退出（market exit）（前版已列）

## 待分流清單

無（EN 本版無內容移往他頁；EN actors.md 反向新增「See the calendar timer example」連結指向本頁 `#calendar-timers`，屬 actors 頁後續對帳範圍，非本頁動作）。

## 未涵蓋變更＝零聲明

除上表所列 hunk 外，`git diff 3d76a6d689..55c0e82053 -- docs/concepts/strategies.md`（655 行 diff）無其他未處理變更；EN 尾段 Rust info admonition 與 Related guides 無變動。

## 驗證輸出節錄

- 編輯前基線：`link_check` exit 0；`term_gate` exit 0（275 strict B-pairs，0 bare occurrences）。
- 編輯後首跑：`term_gate` exit 1——11 findings 全在 `concepts/strategies.md`：8 個換行落在 B 詞與全形括注之間（`主委託\n（primary order）` 等）、2 個漏注（執行引擎、本地活躍）、1 個同根源之 委託 連帶。全數修正（ 術語貼合同一行／補「執行引擎（execution engine）」／改用「本地活躍（active local）」注形）。
- 最終（2026-10-17 22:0x CST）：
  - `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0，`[OK] link_check: 1793 link(s) all resolve`
  - `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → exit 0，`[OK] term_gate: 275 strict B-pairs, 0 bare occurrences`
- code sample 逐字核對：機械抽取兩頁所有 ```python 區塊比對——26/26 byte-identical（含配置範例新版、calendar timer 範例、claim 範例）。
- heading 結構對照：EN 26 個 ##/###/#### 節與 zh 1:1 對齊（zh 另有 導讀／正文／譯註 包裝，屬既有體例）。
- 未跑 `--drift --en-ref`（依模板禁令：dirty tree fail-closed，commit 後由主 session 統一驗）。

## 並行變更聲明

工作期間（2026-10-17 22:0x）working tree 另有 `architecture.md`、`dst.md`、`live.md`、`developer_guide/spec_data_testing.md` 被其他 session 修改（非本工單範圍）。過程中觀測：link_check 通過數 1774→1780→1793、term_gate 一度出現 `dst.md` 的「抖動（jitter）」3 findings（22:07 當下，後由該頁 worker 自行消除）——gate 計數差異全部歸因並行頁面，非本頁；本頁 findings 恆為 0（中間那次 11 findings 已如上修正並複驗）。

## 模板反饋

- term_gate 新陷阱值得入模板備註：**換行不得落在 B 詞與全形括注之間**（「外部委託\n（external order）」＝ finding；括注內斷行則無妨）——本頁首輪 11 findings 有 8 個源於此，建議 per-page-workorder 模板第 2 步加一句提醒。
