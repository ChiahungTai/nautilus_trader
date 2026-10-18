# Receipt：concepts/actors.md（W2a 尾批 A 單頁對帳）

> 工單：docs-zh 對帳——單頁 actors（W2a 尾批 A）· 2026-10-17
> 基準：檔頭舊「最後對齊 `77ca77bd8d`」→ 新 `55c0e82053`；EN diff `77ca77bd8d..55c0e82053 -- docs/concepts/actors.md` = 363 行（與派工 drift >150 tier 相符）
> 譯文：`ai-analysis/docs-zh/concepts/actors.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: a57a6537b6b5eb4c376a735ebfd4380e1ba3b6f2`（＝`git rev-parse 55c0e82053:docs/concepts/actors.md`）
> 已知項收斂：delivery 舊譯「交付」→「遞送」（工單指 :237/:294 兩處，實際共 4 處——:235/:237/:290/:294——全數收斂；rg「交付」現僅 1 命中＝譯註收斂說明）

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言段（# Actors 首段＋**Capabilities**） | A | `data actor` 加粗、句拆分（；→。）；語義不變 |
| ## Basic Python example（prose） | **B** | 新增兩段全譯：僅限關鍵字（keyword-only）引數＋`**_kwargs` 讓基底欄位傳給 `DataActorConfig.__new__`；位置引數匹配到 `actor_id` 引發 `TypeError`（譯詞對齊 strategies 頁） |
| ## Basic Python example（code） | A | `def __init__(self, *, bar_type, **_kwargs)`＋`super().__init__()` |
| ## Actor configuration and IDs | A | 段落拆分＋If you supply/Without an ID 措辭；「Treat configuration」blockquote EN 仍存在——照本頁既有慣例保留 EN 原文＋譯文成對 |
| :::info Rust implementation | A | 僅 unicode 連字符正規化；譯文無變更 |
| ## Lifecycle（狀態表） | **C** | 整表重譯：on_start/on_stop 改「執行其啟動／停止過渡」（過渡＝architecture.md「過渡狀態」既有詞）；on_reset 刪「引擎…重置時」、新增「hook 成功後釋放保留的資料訂閱」 |
| ## Timers and alerts（尾段 prose） | **C** | 整段重譯：首段截斷至 `on_time_event()`；新增 `set_timer_zoned()` 段（連結 strategies.md#calendar-timers，DST 首現全形括注）；舊 EN blockquote＋譯文成對隨 EN 移除，改「多個元件共用時鐘時：」兩 bullet（粗體跟隨） |
| ## System access（表格） | **B** | 新增 `publish_message()`（應用程式主題（topic）上發布 Python 物件）與 `subscribe_topic()`／`unsubscribe_topic()`（管理 Python 物件回呼（callback））兩列 |
| ## System access（尾段） | **B** | 句尾新增「任意行程內（in-process）Python 物件則使用主題（topic）訊息」＋message_bus.md#python-topic-messaging 連結 |
| ### Queue pressure state（Rust code） | A | `subscribe_queue_state(None, Some(50))`／`unsubscribe_queue_state(None)` |
| ### Queue pressure state（prose） | **C**（B＋C 就高） | 重構為「#### 過濾與遞送」＋「#### 佇列事件內容」：channel 過濾全譯（新內容）；priority 段改寫（第二次訂閱／先退訂再訂閱）＋粗體；「交付」→「遞送」 |
| ### Socket transport state（Rust code） | A | `subscribe_socket_state(None, None, Some(50))`／`unsubscribe_socket_state(None, None)` |
| ### Socket transport state（prose） | **C**（B＋C 就高） | 重構為「#### 過濾與遞送」＋「#### Socket 事件內容」：`client_id`／`endpoint` 過濾全譯；事件內容段語序重排（端點標籤句提前、CONNECTED 移入 :::note 且粗體「傳輸可用性」）；「交付」→「遞送」 |
| ### Reconnect a socket endpoint（code 後 prose） | **C** | 重構為「#### 觀察恢復」＋「#### 請求失敗」：fire-and-observe blockquote→:::note（譯法對齊 live 頁）；兩事件改編號清單（EN 原始 1./1. 形式）；同步失敗／Kernel 拒絕改兩 bullet；「same client_id and endpoint filters」新語義併入 |
| ## Data handling and callbacks（兩資料流 bullet 群） | A | Obtained→Received（取得→接收）；連字符正規化 |
| ### Callback handlers（表格） | A | `subscribe_book_depth10()`→`subscribe_book_depth()` |
| ### Request and subscription example（code） | A | `*,`＋`super().__init__()` |
| ### Request and subscription example（尾段＋:::tip） | A | 併句拆分（，→。）；tip 措辭精簡（「如果 bar 出現在日誌中…」）；語義不變 |
| ## Order event handling | —（無 diff） | 譯文照舊 |
| ## Related guides | A | 連字符正規化 |
|（zh 專屬）導讀／譯註 | — | 導讀重寫納入 keyword-only 配置、主題（topic）訊息、channel／client／端點過濾、日曆計時器（calendar timer）；譯註 3→5 條（新增本版變更總覽與 delivery 譯名註） |

統計（節級）：C 類 5 節（Lifecycle 表格／Timers 尾段／Queue prose／Socket prose／Reconnect prose）、B 類 3 節（Basic example prose／System access 表格／System access 尾段）、A 類 11 處、無 diff 照舊 1 節＋zh 專屬 2 節。

## 2. C 類重譯要點（每節最易錯三件事）

1. **Lifecycle 表格**：① on_reset 新增「hook 成功後釋放保留的資料訂閱」是本版新語義，漏譯即錯；② on_start/on_stop 主詞從「正在啟動／停止」改為「執行其啟動／停止過渡」，勿沿用舊譯；③ EN 已刪 "when the engine resets"，舊譯「引擎在回測運行之間重置時」不得殘留。
2. **Timers and alerts 尾段**：① 舊 EN blockquote＋譯文成對已隨 EN 移除，殘留即錯；② `set_timer_zoned()` 連結錨點＝EN strategies.md#calendar-timers、DST 首現全形括注（daylight saving time，DST）；③ 共用時鐘兩 bullet 的粗體（**明確的回呼（callback）**／**元件獨有的計時器名稱**）須跟隨。
3. **Queue pressure prose**：① 「交付」→「遞送」含 priority 段的「遞送順序」共 2 處；② 省略 `channel`＝訂閱所有受監控 channel；退訂須傳**同一個** channel、省略只移除未過濾訂閱——否定詞逐項不可漏；③ 「Runner 佇列由多個 client 共用，因此沒有 client 過濾器」是排他性敘述，勿與 socket 的 `client_id` 過濾混淆。
4. **Socket transport prose**：① 「字面（literal）匹配，包括點號與萬用字元」＝匹配不展開 pattern，非「支援萬用字元」；② CONNECTED 語義移入 :::note、粗體在「**傳輸可用性**」，「而非認證、訂閱重播或 adapter 就緒」三項否定清單不可漏；③ 端點標籤句移到 DISCONNECTED 句之前（EN 新語序），勿沿用舊語序。
5. **Reconnect prose**：① fire-and-observe 譯法對齊 live 頁（**fire-and-observe（送出後觀察）**＋確認（acknowledgment）），載體 blockquote→:::note；② 編號清單保持 EN 原始「1.／1.」形式（渲染自動遞增），順序固定 DISCONNECTED→CONNECTED；③ 「同步失敗／Kernel 拒絕」歸類不可互換——端點標籤字元集（ASCII 字母、數字、`.`、`-`、`_`）屬同步失敗 bullet。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| fire-and-observe | fire-and-observe（送出後觀察） | live 頁既有譯法沿用（live receipt 未列待辦，本單補登） |
| literal match（socket 過濾語境） | 字面（literal）匹配 | 新小節 prose；首現括注 |
| Filters and delivery／Queue event contents 等新小節標題 | 過濾與遞送／佇列事件內容／Socket 事件內容／觀察恢復／請求失敗 | 自然化複合；供 consistency 檢查參照 |

## 4. 待分流清單

無。EN 本頁無內容移往他頁：被移除的舊 blockquote／段落內容均併入本頁新結構（bullets／:::note／小節），非跨頁搬移。

## 5. 未涵蓋變更＝零聲明

EN diff `77ca77bd8d..55c0e82053`（363 行）的每個 hunk 均已對應上表處置；無略過、無部分套用的 hunk。

## 6. 驗證輸出節錄

- 程式碼塊逐字核對：`uv run --project python --no-sync python .agent-tmp/check_actors_codeblocks.py` → exit 0；`zh blocks: 10, en blocks: 10 / RESULT: IDENTICAL`（含 mermaid／rust／python 全部 10 塊，與 EN blob 逐字一致）。
- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → exit 0；`[OK] link_check: 1803 link(s) all resolve`（第一次，corpus 全綠）；收尾重跑 → exit 0；`[OK] link_check: 1816 link(s) all resolve`（連結數 +13＝並行 worker 持續變更所致，仍全綠）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → 第一次 exit 0；`[OK] term_gate: 302 strict B-pairs, 0 bare occurrences`。收尾重跑 → exit 1；`[FAIL] 10 bare B-term occurrence(s)`，**全部位於 `developer_guide/design_principles.md`**（並行 worker 的 in-flight 檔案，非本頁）——actors.md 本頁 0 findings，硬要求達標；corpus findings 歸因＝並行變更，留待該頁所屬工單收斂。
- 殘留檢查：rg「交付」＝1 命中（譯註收斂說明，刻意）；rg「book_depth10|BookDepth10」＝1 命中（譯註更名說明，刻意）；`^> ` blockquote 僅剩檔頭 3 行＋「Treat configuration…」（EN 仍存在，照頁慣例保留 EN＋譯文成對）。
- 未跑 `--drift --en-ref`（dirty tree fail-closed 設計行為，依模板禁跑；commit 後由主 session 統一驗）。

## 7. 並行變更聲明

工作期間 working tree 另有其他檔案被修改（`ai-analysis/docs-zh/concepts/options.md`、`positions.md`、`rust.md`、`developer_guide/design_principles.md` 及新增 `receipts/rust-concepts.md`）——同波其他 worker 的工單產物，本單未觸碰。gate 計數於工作期間漂移：link_check 1803→1816 links（並行頁新增連結，皆 resolve）；term_gate 由全綠轉為 10 findings，全部位於並行中的 `design_principles.md`，歸因＝該頁 in-flight 編輯、非本頁（本頁前後兩次皆 0 findings）。本單僅變更 `ai-analysis/docs-zh/concepts/actors.md` 與本 receipt。

## 8. 模板反饋

- 工單以行號列舉收斂目標（actors.md:237/294）時，同詞舊譯實際散布 4 處（:235/:237/:290/:294）——建議派工端改附 `rg` 檢索詞而非固定行號，writer 端以檢索詞全量收斂（本單已如此處理）。
- 本頁存在「EN blockquote＋譯文成對」的頁內慣例；當 EN 將 blockquote 改製為 bullets／:::note 時，譯文需連同 EN 原文一併移除並改寫。模板可加一句通用規則：EN 載體變更時譯文跟隨新載體，舊成對結構不留殘。
