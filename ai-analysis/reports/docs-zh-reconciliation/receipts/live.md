# Receipt：concepts/live.md（W2a 批次三單頁對帳）

> 工單：docs-zh 對帳——單頁 live（W2a 批次三）· 2026-10-17
> 基準：檔頭舊「最後對齊 `6eb86259e5`」→ 新 `55c0e82053`；EN diff `6eb86259e5..55c0e82053 -- docs/concepts/live.md` = 363+/83−（與派工相符）
> 譯文：`ai-analysis/docs-zh/concepts/live.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: 0297421d11b0d3044d5536837d1e8bb1560a7cc2`（＝`git rev-parse 55c0e82053:docs/concepts/live.md`）
> 已知項收斂：:52 舊形「未成交（fill）委託（open order）」→ 標準形「未成交委託（open order）」（現 :193；rg 舊形 0 命中）

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言段（# Live Trading 下首段） | **C** | 語義改寫——舊句「NautilusTrader 將回測過的 strategy 部署到 live 市場，無需修改任何程式碼」已被 EN 刪除，新句為「相同程式碼跨環境＋live 引入模擬未必重現的行為」；整段重譯，舊句不保留 |
| :::warning（財務風險） | A | 粗體邊界移到首句（**…風險。**），語義不變 |
| ## Backtest and live differences（六差異面清單） | **B** | 新節全譯 |
| ## Execution client routing＋:::warning[帳戶隔離] | **B** | 新節全譯（含 `RoutingConfig`/`venues`/`default=True` 路由規則） |
| ### Order routing | **B** | 新節全譯 |
| ### Instrument updates | **B** | 新節全譯 |
| ### Direct Rust callers | **B** | 新節全譯（`register_client`/`register_venue_routing`/`set_default_client`/`register_default_client`） |
| ## Live node lifecycle | —（無 diff） | 譯文照舊 |
| ### Submission recovery at shutdown | **B** | 新節全譯（三步編號清單＋`RetainUnresolved`/`ResolveLocally`/`delay_post_stop`；術語對齊 reconciliation 頁：提交恢復／恢復預算／清理（teardown）） |
| ## Hosted event loops（含 Python 範例） | **B** | 新節全譯 |
| ### Access and shutdown | **B** | 新節全譯（`handle()`/`is_running`/`dispose()`/`stop()`/取消語義） |
| ### Host integration and limits＋:::warning[每個行程一個 LiveNode] | **B** | 新節全譯（uvloop/Uvicorn/ASGI lifespan/單 worker/熱重載禁用/gc.collect()） |
| ## Configuration | —（無 diff） | 譯文照舊 |
| ## Execution reconciliation | A＋B | A：命令結果連結 `execution.md#…`→`execution/policies.md#…`、`reconciliation.md`→`execution/reconciliation.md`、unicode 連字符正規化、bounded-history 段併句（語義不變）＋:52 標準形收斂；B：句尾新增「快照新鮮度與成交修正（fill correction）」連結句 |
| ## Rust live runner metrics（導言＋code） | —（無 diff） | 譯文照舊 |
| ### Snapshot scope and interpretation | **C**（從寧） | blockquote 平文化＋拆四 bullet＋粗體強調（**不**／**飽和差值**）；否定清單與計數逐項核對後整節重譯 |
| ## Dispatch priority and overload behavior | **B** | 新節全譯（六行輪詢順序、單一全域 FIFO 順序、:::warning[無界佇列]；標題譯名採 policies 頁既有連結文字「派發優先順序與過載行為」） |
| ## Queue pressure monitoring | A | 「disabled by default」加粗（**預設停用**） |
| ### Configure thresholds | A | every→each（每個）、清除門檻條件加粗；code 照舊 |
| ### State transitions | A | 段落→「每個 channel 獨立追蹤…」＋三 bullet；表格與語義不變；「分發」→「派發」收斂 |
| ### Typed delivery | **C** | topic 定義變更：`events.system.QueueStateChanged`→`events.system.QueueStateChanged.<channel>`＋Rust 變體名對應句（`DataEvents`↔`SystemChannel.DATA_EVENTS`）；標題「型別化交付」→「型別化遞送」（對齊 policies 頁） |
| ### Publication and routing | **C** | topic 定義變更：`…SocketStateChanged.<client_id>.<endpoint>`；Binance/Polymarket 參考實作句 EN 已刪（譯文同步刪）；新增 percent-encode 段；端點標籤首句自 Endpoint labels 節併入 |
| ### State semantics | **C** | 段落→五列發布表＋`Connected` 語義段；金句 blockquote→:::warning；命令結果政策連結改指 policies |
| ### Dead-peer detection | **B** | 新節全譯（措辭對齊 networking 頁：NAT／負載平衡器／`FIN`／`RST`／傳送緩衝） |
| #### Heartbeat timeout | **B** | 新節全譯（**三個心跳間隔**、`heartbeat_timeout_secs`、WebSocket vs 原始 TCP 重置條件） |
| #### Feed idle timeout | **B** | 新節全譯（僅文字/二進位幀刷新、低於心跳間隔才有意義） |
| ### Endpoint labels | **刪除** | EN 整節刪除——首句併入 Publication and routing（已譯）；Binance/Polymarket 標籤範例（`binance-futures-market-streams` 等）EN 本頁棄用（同字串僅存 actors.md code sample，該頁另有譯文）→ 本頁同步刪除，非跨頁搬移、無待分流 |
| ### Adapter and actor integration | **C** | API 變更：`connect_with_state_sink`/`connect_stream_with_state_sink`→網路 client 的 `state_sink` builder 選項（舊 API 名不得殘留）；「交付」→「遞送」收斂 |
| ### Endpoint reconnect commands | **C** | 金句 blockquote→:::note；兩事件改編號清單；「normal WebSocket controller」→「傳輸正常的重連 controller」措辭精確化 |
| ## Shutdown on error | A | 段落→「觸發器依下列規則運作」三 bullet＋`graceful_shutdown_on_error` 移入 :::note；語義不變（Rust `log` 加粗） |
| ## Related guides | A＋B | A：reconciliation/execution 連結路徑更新（execution/ 目錄）；B：新增 execution/policies.md 與 python.md 兩條（python.md 譯文尚未有——連結指 EN 原文，corpus 慣例） |
|（zh 專屬）導讀／譯註 | — | 導讀重寫納入新節；譯註 4→5 條（金句 blockquote 註隨 EN 移除而刪；新增「hosted／派發」譯名註） |

統計（節級）：C 類 7 節（導言／Snapshot scope／Typed delivery／Publication and routing／State semantics／Adapter integration／Endpoint reconnect commands）、B 類 13 節（6 個頂層新節＋7 個新子節）、A 類 7 節、刪除 1 節（Endpoint labels）、無 diff 照舊 4 節＋zh 專屬 2 節。

## 2. C 類重譯要點（每節最易錯三件事）

1. **導言段**：① 舊句「無需修改任何程式碼」已刪，殘留即錯譯；② "a simulation **may not** reproduce"＝「模擬**未必**能重現」，非「不會重現」；③ 六差異面命名須與新節清單一一對應（venue／傳輸／時序／持久化／外部活動／對帳）。
2. **Snapshot scope and interpretation**：① 否定清單（啟動緩衝／啟動沖刷／最終排空）逐項不可漏；② EN 新增粗體（**不**、**飽和差值**）須跟隨；③ 「五個派發分支」計數不變，勿因重排改數。
3. **Typed delivery**：① topic 帶 `.<channel>` 後綴是本版定義變更；② `DataEvents`（Rust 變體）↔`SystemChannel.DATA_EVENTS`（Python）對應方向不可顛倒；③ 事件欄位清單（trader/channel/條件/轉移/深度/平均派發時間/事件 ID/時間戳）不變。
4. **Publication and routing**：① topic 為 `events.system.SocketStateChanged.<client_id>.<endpoint>`；② Binance/Polymarket 參考實作句刪除後不得殘留；③ percent-encode 豁免字元集（ASCII 字母、數字、`-`、`_`）逐字核對。
5. **State semantics**：① 五列表中「不發布事件／不發布斷線事件／不再追加事件」三種否定各自不同；② `Connected` 只回報傳輸可用性（≠認證/重放/恢復完成）；③ 命令結果政策連結已改指 `execution/policies.md#command-outcomes`。
6. **Adapter and actor integration**：① 舊 API `connect_with_state_sink`/`connect_stream_with_state_sink` 已被 `state_sink` builder 選項取代，殘留即錯；② 「發布需要 `LiveNode` runner；`AsyncRunner` 不發布」不變；③ delivery 譯「遞送」與 policies 頁一致。
7. **Endpoint reconnect commands**：① fire-and-observe 語義不改，僅載體 blockquote→:::note；② 編號清單順序固定（DISCONNECTED→CONNECTED）；③ 主詞從「WebSocket controller」精確化為「傳輸的重連 controller」。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| dead-peer detection | 死對端（dead peer）偵測 | 標題＋導讀首現括注；networking 頁同概念為描述性譯法 |
| managed exit | 受管出場（managed exit） | 兩處括注（提交恢復節） |
| percent-encode | 百分號編碼（percent-encode） | topic 元件編碼語境 |
| hosted（node/loop） | 託管 | 與 B 詞「託管執行（hosted runs）」同源家族；host 另譯「宿主（host）」（B 詞每次括注） |
| heartbeat timeout | 心跳逾時 | 自然化；networking 頁既有同譯 |
| feed idle timeout | Feed 閒置逾時 | feed 為 A 類；「閒置逾時」同 networking 頁 |
| cache database backing | 快取資料庫後備 | 自然化複合 |
| account isolation | 帳戶隔離 | 自然化（admonition 標題） |
| submission recovery | 提交恢復 | 自然化——reconciliation 頁 W2a 已定先例，非本頁新創 |
| attempt budget | 嘗試預算 | 自然化——reconciliation 頁「恢復預算」家族 |

## 4. 待分流清單

**無**。本頁 EN 側刪除內容（Endpoint labels 節、Binance/Polymarket 參考實作句）均為本頁內刪除，未移往他頁（`git grep` @55c0e82053 證實標籤字串僅餘 actors.md code sample，該頁譯文自持）；舊譯文隨 EN 同步刪除，無「### 待分流」小節遺留。

## 5. 未涵蓋變更

**零**。EN@55c0e82053 全部 30 個標題（1 個 `#`、11 個 `##`、16 個 `###`、2 個 `####`）皆已對應譯出（zh 另加導讀／正文／譯註三個 corpus 慣例節）；5 個 admonition（帳戶隔離／每個行程一個 LiveNode／無界佇列／socket 證據 warning／fire-and-observe note＋graceful note＝6 個）、3 張表（輪詢順序清單、門檻條件 2 行表、socket 發布 5 行表）、全部 code block 與 API 名已覆蓋。僅動目標頁＋本 receipt。

## 6. 驗證輸出節錄（2026-10-17）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  → `[OK] link_check: 1790 link(s) all resolve`，exit=0（首跑，已含本頁改版）；重跑 → `1793 link(s) all resolve`，exit=0（+3 來自並行工單頁面，見 §7；本頁兩跑間僅改兩處 prose、連結集不變）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  → 首跑 exit=1：7 findings——**本頁 4**（「成交／作廢」裸譯於 fill-void 複合、「對帳」裸譯於譯註）＋dst.md 3（並行工單頁面，非本頁）；修復（`成交（fill）作廢（void）`、譯註「對帳」改「重對齊」）後重跑 → `[OK] term_gate: 275 strict B-pairs, 0 bare occurrences`，exit=0。**本頁 0 findings 達成**。
- 結構核對：`grep -E "^#{1,4} "` EN@ref vs zh——30 標題 1:1 對應＋zh 3 慣例節；code block 逐位元組 diff（`awk` fence 抽取）exit=0（144 行全同，含 mermaid／Rust 指標／Rust+Python 門檻／Python 託管迴圈／shutdown 配置）。
- 內碼抽樣：backtick token 集合 diff——EN-only token = 0（zh-only 皆為檔頭 hash 與譯註引用）；數字宣稱逐項 rg 核對（100 ms／三個心跳間隔／七個 channel／五個派發分支／四個值對五個 channel／兩個事件）。
- 硬 gate `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；提交後由主 session 統一驗。
- 舊形收斂複驗：`rg -c "未成交（fill）"` → 0 命中；標準形「未成交委託（open order）」在 :193。

## 7. 並行變更聲明

工作期間 working tree 另有（均非本工單觸碰）：`ai-analysis/docs-zh/concepts/architecture.md`、`dst.md`、`strategies.md`、`developer_guide/spec_data_testing.md` 修改（並行 W2a 工單產物）。gate 計數解讀：term_gate 首跑的 dst.md 3 筆 jitter findings 於重跑前被並行工單修復（275 pairs / 0 findings 為 corpus 總值）；link_check 1790→1793 增量來自並行頁面連結。本頁隔離判定＝term_gate 全 corpus 0 findings ⊇ 本頁 0。
