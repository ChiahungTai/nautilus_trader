# consistency 六維單檔檢查：concepts/event_sourcing.md

- ZH 頁：`ai-analysis/docs-zh/concepts/event_sourcing.md`（全文完整讀取 559 行，非僅 diff；working tree 未 commit 之 W2a 對帳版本）
- EN 對照：`docs/concepts/event_sourcing.md`（662 行）
- 對齊基準：檔頭 `55c0e82053`（v2.0.0rc7）／EN blob `ceb446b4808974c3833d080af06ca55fb17a33fd`——兩者機驗屬實且新鮮（見證據節 3）
- 檢查日期：2026-10-17 · W2a 對帳後單檔複核（HEAD＝`5ceada854b` W2a batch 3）

## 總評

**9.7 / 10 — Gate PASS（0 🔴 / 0 🟡 / 3 🟢）**

工作單四個重點全部機械覆核通過：

1. **forward-price→option-chain reference price**：`rg "forward|遠期|ForwardPrice|forward_price"` 全頁 0 hit（exit 1）；新類別詞「選擇權鏈參考價格（option-chain reference price）」僅 L68（正文擷取規則）＋L556（譯註）兩處，與 EN 單處正文出現（:68-69）對應；EN 改名源頭 commit `148e7cf6ce`（Refine option chain reference pricing）已確認納入對齊。無舊類別名殘留。
2. **Cache replay 第 4 payload 與 What the store records 一致**：L330「金融商品（instrument）收盤，以與 live 執行相同的方式結算二元選擇權部位…作廢（void）會更新其委託（order），但不更新已結算的部位」逐句對應 EN :383-384；與 L69 擷取規則「每個發布的 `InstrumentClose` 都會被擷取，因為合約到期會結算部位」（EN :71-72）內部一致——後者是一般理由、前者是快取重放語境的特定 instantiation，分工與 EN 同構。支援 payload 清單恰 4 項（合成事件／委託清單／完整資料回應／收盤結算），與 EN :380-184 逐項對應；book／option-chain reference price／自訂資料回應不在清單內、「其餘是檢視記錄」（L68）與「`TimeEvent` 與原始 venue 回報在此路徑上是檢視記錄」（L341）三方口徑無矛盾。
3. **Data marker sidecar 兩個新 H3 完整**：`### 排序與身分`（L364-378）＝EN :425-451 逐段齊備（`marker_seq`／`event_seq_before` 語義、`event_seq_before + 1` 推導與共享排序兩條分析規則、`DataCursorSnapshot`／`StreamCursor`（`slot`/`ts_init_hi`/`count`）／`StreamDictEntry`／`data_cls` 列舉、`HiFiMarker` 全欄位、`same_ts_ordinal`＋`record_fingerprint` 消歧與 catalog 壓實限制）；`### 驗證與重放邊界`（L380-386）＝EN :453-464 逐段齊備（缺口計入覆蓋、穩定合約四要素、停用時不裝寫入器、快取重放與 live 重啟不讀邊車）。H3 層級與位置（邊車 H2 內、`Overflow`/`WriterClosed` 缺口記錄之後）與 EN 同構。
4. **BookDepth 改名無殘留**：全頁僅 L375 一處，位於 `data_cls`（`BookDeltas`、`BookDepth`、`Quote`、`Trade`、`Bar`）列舉內，與 EN :443 逐字一致；`OrderBookDepth`／`OrderBookDeltas` 全頁 0 hit，且 `git log -S` 證實 EN 檔案全歷史從未出現 `OrderBookDepth`（此 EN 檔的 `BookDepth` 由 commit `853c988458`「Refine event sourcing marker sidecar docs」引入）——ZH 無任何舊名殘留。

## 六維小節

### 1. 自洽性（10/10）

- **域詞全頁統一**：事件儲存（event store）、高水位（high-watermark）、快照錨點（snapshot anchor）、前身（predecessor）、故障即停（fail-stop）、邊車（sidecar）、資料標記（data marker）家族、游標快照／高保真標記——每次出現皆帶一致的中英對照，無漂移。
- **譯註宣稱機驗全屬實**：L556 七個域詞宣稱 glossary 已收錄 → `ai-analysis/glossary.md:208-214` 全命中；「選擇權鏈參考價格…glossary 尚未收錄」→ 0 hit 屬實。L559 內部連結改指原文路徑的宣稱與 L68／L543 實際連結形態一致。
- **兩軸閱讀框架貫徹**：導讀 L8「`seq` 是重放順序唯一權威、快取是直寫投影」與正文 L146（條目模型）、L288（重放輸入）、L325（快取重放）、L386（驗證與重放邊界）五處口徑一致。
- **缺口語義三方一致**：L359-362（`Overflow`/`WriterClosed` 缺口記錄）↔ L382（標記驗證把缺口計入覆蓋）↔ L454（warning：背壓下丟失標記仍驗證為 clean）。
- **兩個 EN pull-quote 引文**（L22-23、L290）與正文原則句（L16-17、L288）逐字一致，且為 corpus 家族慣例（cache.md 4 處、dst.md 3 處、architecture.md 2 處同式）。

### 2. 矛盾性（10/10）

未發現矛盾。重點複核：

- **擷取 vs 重放分工**：L66-69 兩條擷取規則（資料回應全擷取、`InstrumentClose` 因結算擷取）↔ L327-330 快取重放四類支援 payload ↔ L341 檢視記錄——「被擷取」與「被套回快取」的集合關係與 EN 同構，無過度宣稱。
- **故障即停不中斷 run**（L107）↔ 恢復掃描封存（L109、L268-275）↔ 停機信號 run 級範圍（L246）三方一致。
- **`clean` 判定三條限制**（L451-455：blob 僅錨點驗證、缺口計入覆蓋、fail-stop 後無所言之）與保留規劃「驗證界限」（L444）互相呼應，無張力。
- **標記不消耗 `seq`**（L366）與條目模型「`seq` 決定重放順序」（L146）、快照尾部重放仍按 `seq`（L386）一致。
- admonition 計數 ZH 8＝EN 8（3 warning＋4 note＋1 info），種類與位置一一對應。

### 3. 順序（10/10）

- **19 個共享 H2 與 EN 逐一同序**：EN「Why → Terms → What the store records → Boundaries → Capture flow → Lifecycle options → Entry model → Correlation model → Run files and manifests → Run lifecycle → Recovery sealing → Replay inputs → Cache replay → Data marker sidecar → Snapshot-anchored recovery → Retention planning → Integrity and verification → Verification coverage → Relationship to DST」在 ZH 全部同相對順序（L29→L543）；ZH 僅插入 corpus 慣例 scaffolding（頂部 導讀 L6／正文 L10、尾部 譯註 L554）。
- **兩個 H3 嵌套正確**：`### 排序與身分`（L364）與 `### 驗證與重放邊界`（L380）均掛在 `## 資料標記邊車（sidecar）`（L343）之下、`## 快照錨定的恢復`（L388）之前，與 EN :425／:453 位置同構，無跳級。
- 表格、清單、mermaid 圖的相對位置全部與 EN 對應（圖文交錯順序未動）。

### 4. 自包含（10/10）

- **6 個 markdown 連結目標全存在**：EN 原文 `docs/concepts/event_sourcing.md`、glossary `../../glossary.md`→`ai-analysis/glossary.md`、目錄 `../../README.md`→`ai-analysis/README.md`、architecture `../../../docs/concepts/architecture.md`、dst `../../../docs/concepts/dst.md`、EN 錨點 `#cache-replay`（EN :364 `## Cache replay` 存在）。外部連結 2 個（GitHub README、docs.rs）依譯註 L559 保持原樣。
- 檔頭連結式（`../../glossary.md`·`../../README.md`）與家族慣例一致（cache.md／architecture.md／order_book.md 同式），`docs-zh/` 下無另行放置的 glossary/README，路徑解析無歧義。
- 讀者不需要 EN 原文即可理解：所有 EN 關鍵術語首次出現帶括號原文，識別碼與程式碼塊完整保留。

### 5. 精準（9.5/10）

- **程式碼／圖表 byte-identical**：mermaid 5 圖、text 輸出 3 塊（clean line、corrupt line、run 檔案路徑）、rust 1 塊、bash 2 塊抽出 diff → **11/11 IDENTICAL**（含 `corrupt run_id=... quarantine=not-performed` 全行、`env NAUTILUS_EVENT_STORE_VERIFY_TIMEOUT_SECS=120`、`scan_range(1, high_watermark, ScanDirection::Forward)`）。
- **識別字/事件名逐字 spot check 通過**：`RunStarted`/`RunEnded`/`Running`/`Ended`/`CrashedRecovered`/`Quarantined`、`InstrumentClose`、`TimeEventHandler::run`、`EventStoreConfig::replay_from_run_id`、`load_state=true`、`CatalogSliceSelector`/`ReplayCatalog`/`ReplayInputs`/`CatalogReplayRecord`、`nautilus_event_store::ParquetReplayCatalog`、`DataCursorSnapshot`/`StreamCursor`/`StreamDictEntry`/`HiFiMarker`/`DataMarkerConfig.high_fidelity`、`same_ts_ordinal`/`record_fingerprint`、`Bounded { keep_last }`/`SnapshotAnchored`、`halt_threshold`、manifest 全欄位（`binary_hash`…`status`）、`cfg(madsim)` 皆 verbatim。
- **導讀型別宣稱機驗屬實**：`EventStoreWriter`（`crates/event_store/src/writer/mod.rs:166`）、`EventStoreReader`（`reader/mod.rs:70`）、`RedbBackend`（`backend/redb.rs:64`）、`Verifier`（`verifier/mod.rs:55`）四者皆有 `pub struct` 實體。
- **對齊基準新鮮**：`git hash-object` 現行 EN＝檔頭宣稱 blob；`git diff --stat 55c0e82053 HEAD -- docs/concepts/event_sourcing.md` 為空。
- **🟢-1**：L8 導讀「原文**兩處** warning 尤其值得先記住」——本頁實有**三處** :::warning（L106 故障即停、L171 標頭傳播、L450 clean 判定）；原句是「挑兩處強調」語意，但快讀易誤為總數宣稱。
- **🟢-2**：L330「成交（fill）或成交（fill）作廢（void）」對應 EN "a replayed fill or fill void"——重複「成交（fill）」讀來拗口（fill void 是名詞短語「成交作廢」）；語義與術語保留正確，非錯譯。

### 6. S-N（9.5/10）

- High signal 充分：設計理由（擷取在派發邊界分接、非同步擷取非接受閘門、fail-stop 不中斷 run、邊車以完整性換隔離、`clean` 的三條證據界限）、邊界宣稱（不取代 catalog／無 OLAP／無共識日誌）、fallback 語義（`MemoryBackend` 模擬安全路徑）全數保留並有導讀的兩軸閱讀框架收斂。
- Noise 僅鏡像 EN 源頭（rust/bash/text 區塊、manifest 欄位清單、verify 輸出示例）——對照式譯文以忠實為先，屬繼承非新增；ZH-only 增量（導讀＋譯註＋2 個 EN 引文）皆為家族慣例且資訊密度高（導讀一段完成定位／互補頁／消費端銜接；譯註四條各承載獨立事實且機驗屬實）。
- 無裝飾性空話、無版本號/日期類元資訊（檔頭對齊基準行為 corpus 慣例的 provenance 記錄）。
- 扣分點：🟢-1 的計數模糊屬 micro-noise（讀者需回正文數 warning 才能校正理解）。

## 證據（命令＋exit code＋計數）

1. `rg -n "forward|遠期|ForwardPrice|forward_price" ai-analysis/docs-zh/concepts/event_sourcing.md` → exit 1（0 hit，重點 1 無殘留）。
2. `rg -n "BookDepth|BookDeltas|OrderBookDepth|OrderBookDeltas|Depth" <同檔>` → 僅 L375 一處；`git log -S 'OrderBookDepth' -- docs/concepts/event_sourcing.md` → 空（EN 全歷史無此名）；`git log -S 'BookDepth' ...` → `853c988458`（引入點）。
3. `git hash-object docs/concepts/event_sourcing.md` → `ceb446b4808974c3833d080af06ca55fb17a33fd`（＝檔頭宣稱）；`git diff --stat 55c0e82053 HEAD -- docs/concepts/event_sourcing.md` → 空（基準新鮮）；`55c0e82053`＝"Release Rust crates 0.66.0 and Python package 2.0.0rc7"（實存 commit）。
4. mermaid 5 圖＋text 3 塊＋rust 1 塊＋bash 2 塊逐塊抽出 diff（`.agent-tmp/consistency/{zh,en}-{mermaid,text,rust,bash}.txt`）→ 11/11 IDENTICAL。
5. heading 對照：`rg -n "^#{1,3} "` 兩檔 → ZH 19 共享 H2 與 EN 逐一同序；H3 僅 2 個且位於邊車 H2 內（L364/L380 ↔ EN :425/:453）。
6. 連結盤點：`rg -n "\]\(" <ZH>` → 8 個連結（6 相對＋2 外部）；相對路徑 6 目標 `ls` 全存在，`#cache-replay` 錨點對到 EN :364 標題。
7. `rg -n "事件溯源|高水位|快照錨點|前身|故障即停|邊車|資料標記|選擇權鏈參考價格" ai-analysis/glossary.md` → 七域詞命中 :208-214，「選擇權鏈參考價格」0 hit（譯註宣稱屬實）。
8. 型別宣稱：`rg "pub struct (Verifier|EventStoreWriter|EventStoreReader|RedbBackend)" crates/event_store/src/` → 四者全命中（verifier/mod.rs:55、writer/mod.rs:166、reader/mod.rs:70、backend/redb.rs:64）。
9. admonition 計數：`rg -c ":::(note|warning|info)"` → ZH 8＝EN 8。
10. `rg -n "TODO|FIXME|W2a|PENDING|待補|XXX" <ZH>` → exit 1（0 hit，無對帳殘留標記）。
11. `git log -S 'option-chain reference' -- docs/concepts/event_sourcing.md` → `148e7cf6ce`（EN 類別改名源頭，W2a 對齊已納入）；`git status --porcelain` → ZH 檔 `M`（受檢版本＝剛完成對帳之 working tree 版本）、EN 檔 clean。

## 建議

1. **🟢-1（L8）**：「原文兩處 warning 尤其值得先記住」→「原文三處 warning 中，兩處尤值得先記住」，一行修改，消除總數誤讀。
2. **🟢-2（L330）**：可改「成交（fill）或成交作廢（fill void）」貼合 EN 名詞短語；非必改（現譯語義正確）。
3. **🟢-3（外部追蹤項）**：「選擇權鏈參考價格（option-chain reference price）」glossary 收錄——譯註 L556 已自記為 receipt 待辦，今日機驗仍 pending；待 receipt 流程收斂，非本檔缺失。
