# 文檔品質檢查報告 — developer_guide/python_adapters.md

**檔案**: `ai-analysis/docs-zh/developer_guide/python_adapters.md`（494 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/developer_guide/python_adapters.md`（578 行，blob `8538540b5fc698eea35222875c1117994dfa3309`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **97/100**（🔴 0／🟡 0／🟢 2）

工單重點（config 鍵逐字）驗證成立，見證據表。

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `8538540b…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位 | 結構腳本（略過 導讀/譯註） | **32/32 同序同級**（H1×1＋H2×7＋H3×24）——receipt「層級序列逐位相同」複驗成立 |
| code blocks | fence 抽取 byte diff | **8/8 IDENTICAL**（857/103/240/284/829/153/65/218 bytes——python×3／text／toml×2／rust／bash×2；`pyo3 = "=0.29.2"`、`maturin==1.15.0`、`>=3.13,<3.15`、`CARGO_BUILD_JOBS=4`、venv 路徑、Rust 範例值 1.12345/1.12349/17000/23000/19/29 全同） |
| config 鍵逐字（工單重點） | 行內 token 腳本＋目視 | EN 257 個（207 uniq）中僅 1 個重組（見 🟢-1）；`data_clients`／`exec_clients`（68）、`data_factories`／`exec_factories`（69）、`routing`＋`config.routing`（64）、`venue`／`account_id`／`account_type`／`oms_type`（267-270 表）、`base_currency`／`instrument_provider`（272、52、101）、`fills`（213）、`handle_revised_bars`（331）、`position_reconciliation_tolerance`（300）、`storage_options` 鍵（`access_key_id`／`secret_access_key`／`region`／`account_key`）**全部逐字在位** |
| 行內 token | 腳本反查 | **1 missing**＝`` `ImportableConfig.json()` ``（EN:103）——ZH 92 行重組為「`ImportableConfig` 的 `json()`、`parse()` 與 `create()`」，receipt §5 已宣告為語序重組非遺漏；語義等價判定成立（`json()`／`parse()`／`create()` 三 token 各自在場） |
| 表格列 | pipe 行計數 | **62/62**（基底類別 5＋操作表 6＋啟動模式 4＋讀取方法 8＋輸出方法 7＋hook 族譜 11＋建構引數 6＋V1→V2 15，各含表頭分隔）——首輪 57 為檢查腳本 house-strip 誤差，修正後全等 |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences）——receipt 首跑 4 findings（訊號處理器 1＋宿主 3）補注後歸零維持（123-124 行「訊號處理器（handler）」「宿主（host）」在位） |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——含兩個中文標題錨點 `#獨立-rustpyo3-套件`（22 行）、`#啟動排程與關閉`（330 行）與 `MIGRATION_V2.md#known-limitations`、`live.md#hosted-event-loops` |
| 中文錨點有效性 | 標題 slug 推導 | `## 獨立 Rust/PyO3 套件`→`#獨立-rustpyo3-套件` ✓；`## 啟動、排程與關閉`→`#啟動排程與關閉`（頓號刪除）✓＝GitHub CJK 錨點規則 |
| v1 殘留 | `rg "nautilus_trader\.(model\|common)\.[a-z_]+"` | 0 命中（receipt gate #2 宣稱成立）；prose 模組路徑僅 `nautilus_trader.live`／`.live.clients`／`.config`／`.model` 四個頂層＝EN 一致 |
| 數字 | 目視＋fence | 1,024（146 行「每個 client 1,024 個等待中的操作」＝EN 169）；「至多請求一次取消」（158 行）＝"at most once per task" |

## 檢查結果

### 1. 自洽性 ✅

- 「受理」雙語境分流正確：動詞自然化（146 行「拒絕後續受理」＝admission）vs 名詞「受理順序（admission order）」B 詞括注（譯註-1；concepts/adapters.md 成稿）——receipt 詞彙裁決複驗成立。
- A 詞保留一致：quote／trade／order book／bar 正文不出現「訂簿」（185、207、225 行等，譯註-3 慣例）；factory／hook／client／wheel／builder 保留；宿主（host）／處理器（handler）／所有權（ownership）B 詞括注統一。
- 「單一次節點運行」（166 行粗體）＝「one node run」沿 concepts/adapters.md 成稿；「核心是交易狀態的唯一寫入者」（195 行）與唯讀快取視圖（172 行）、v1 對照表「快取寫入→排隊…由核心套用變更」（318 行）三處所有權敘事一致。

### 2. 矛盾性 ✅

- 兩條鐵律貫穿：建構子不得啟動任務（115 行粗體三禁令）↔ 排程背景工作經 `self.create_task`（136 行）↔ 斷線 join（142、156 行）——分工不重疊；「取消不是完成」warning（162-164 行）與 158 行「至多請求一次取消…屆期會回報未完成的清理，而不是再次發出取消」相容。
- 啟動模式表（121-124 行）兩列與 concepts/python.md 執行模式表同源同形（事件迴圈／訊號所有權（ownership）兩欄語義一致，跨頁無矛盾）；「在作用中的事件迴圈裡呼叫阻斷式的 `run()` 會拋出例外」（128 行）與表格無衝突。
- 資料庫快取後備 warning（130-132 行）與剩餘限制第五條（330 行，含兩連結）重述一致；修訂 bar 條（331 行）「快取會取代較晚 `ts_event` 的 bar／跳過較舊」與「v1 `Bar.is_revision` 仍未提供」並存不矛盾。

### 3. 順序（對照 EN）✅

32 標題同序同級；註冊→啟動關閉→唯讀快取→資料 hook→執行 hook→v1 遷移→獨立套件七大節＝EN；:::warning×4（序列化後的憑證／資料庫快取後備／取消不是完成／使用已安裝 wheel 的 model 類別）同型同位。

### 4. 自包含 ✅

- 全部連結解析（corpus 全綠）；兩個中文錨點 slug 推導正確（見證據表）；範本連結 `examples/live/_template/README.md` ×2 存在；`MIGRATION_V2.md#known-limitations` 錨點在 EN 檔驗存在。
- 檔頭三鏈一致。

### 5. 精準度 ✅（config 鍵與 API 名零偏差；1 個 🟢 為 token 重組）

- factory 查找規則（71 行）：「先比對完整的 client 名稱，再比對第一個連字符之前的前綴。顯式提供的 factory 優先於可 import 配置內的 factory 描述器」＝EN 75-76 逐義；三條規則 bullet（75-77 行：原生共存／名稱重複即失敗／建構失敗保留註冊）粗體與限定詞在位。
- `_handle_report` 邊界（213 行）：「`fills` list 僅伴隨 `OrderStatusReport` 出現」「帳戶身分／大量狀態（mass status）client／venue 身分／巢狀回報的所有權（ownership）都必須與已註冊的 client 相符」＝EN 249-252。
- 對帳（reconciliation）hook 四方法＋`_generate_mass_status(lookback_mins)` 預設原生組合＋「**向上傳播的回報失敗會使啟動對帳（reconciliation）失敗**」粗體（283 行）＝EN 333-334；`venue=None`（272 行）、`quote(instrument_id, index=0)`（191 行）、`initialize(reload=False)`（249 行）逐字。
- v1→v2 表 13 列逐欄＝EN 365-379（`LiveDataClient` 匯入路徑、`book_depth` 深度訂閱、`_handle_response(typed_response)`、`cancel_pending_tasks`→受監督斷線等）。

### 6. Signal/Noise ✅

- 導讀一段完成三面一體定位（樹內 Rust／使用者概念／本頁樹外 Python）＋兩條鐵律預告＋SJ/Shioaji 消費點；譯註四條皆可操作（詞彙對齊含 concepts/adapters.md 過時措辭的揭露、錨點慣例、A 詞宣告、新詞清單）。
- 8 個 code block 原文保留（可執行範例不稀釋）；表格逐欄譯且方法名/鍵名原樣；無投機括注。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟢 | 精準度（token 重組，receipt 已宣告） | 92 | `` `ImportableConfig.json()` `` 拆為「`ImportableConfig` 的 `json()`」——唯一行內 token 差異，三方法名各自在場、語義等價；如需機械對齊可改回 `` `ImportableConfig.json()` ``、`parse()` 與 `create()`。 |
| 🟢 | 順序（corpus 慣例，跨頁） | 22、330 | 同頁錨點採譯文中文標題錨點，與 callback_dispatch（EN 路徑＋EN 錨點）兩慣例並存；Final 波收斂議題（同 behavioral_models receipt 登記）。另 concepts/adapters.md:8「細節見未譯的 EN 頁」措辭因本頁譯出而過時——receipt §8 已登記、屬他頁，本工單未動。 |

## 改善建議

1. （🟢 可選）92 行 token 形復原為 `` `ImportableConfig.json()` `` 以達行內 token 100% 機械對齊；非必要（語義等價已立）。
2. （🟢 跨頁）concepts/adapters.md:8「未譯」措辭更新與錨點慣例收斂，併 Final 波處理。
