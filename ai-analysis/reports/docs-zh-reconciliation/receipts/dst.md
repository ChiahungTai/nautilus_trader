# Receipt：concepts/dst.md 對帳（W2a 批次三）

- 目標頁：`ai-analysis/docs-zh/concepts/dst.md`（EN `docs/concepts/dst.md`）
- 對齊基準：`986369abda` → `55c0e82053`（EN blob `cd4d2b949a020a0fe43b0c5c65445b0de770ebe3`）
- diff 規模：264+/168−（EN 側）；檔頭已寫入新基準＋blob
- 日期：2026-10-17

## 逐節分類→處置

分類統計：A×17｜B×5｜C×12（共 34 節；節級就高原則已套用——同一 subsection 內混 A+C 者整節按 C）。

| 節 | 類 | 處置 |
| -- | -- | ---- |
| 檔頭/intro（guide defines 清單） | A | 不連字號正規化（seed‑controlled→seed-controlled），譯文不變 |
| DST 是什麼 | C | 整節重譯：交錯句主詞改為種子本身；madsim 連結 github→crates.io |
| 目標 | A | Every→Each，譯文「每次回退」已相容，不變 |
| 做法／第一層：runtime 替換 | C | 尾段重寫：刪「傳遞 crate 不受影響」宣稱，改傳輸邊界句＋錨點連結 |
| 第二層（掛鐘／單調／網路本地／迭代／select） | A | 僅排版正規化與 Every→Each，不變 |
| 確定性合約＋必要條件 | A | blockquote 連字號同步；bold 強調同步；LocalSet 列句式微調（語義不變） |
| Adapter DST 合約 | B | 新節全文翻譯（七列要求表＋首尾段） |
| 靜態強制（主體） | C | 規則範圍改逐規則列舉；新增 `ADAPTER_PATHS`；新增 `dst::net` 段 |
| 範圍內的 crate | C | 「不在範圍內」加 unless 條件＋已稽核切片定義＋新增 :::warning |
| 模擬的 HTTP 與 WebSocket 傳輸 | B | 新節全文翻譯 |
| 網路種子 soak（含四小節） | A | Turmoil 連結 github→crates.io；句式重排，不變 |
| 迭代順序接縫（帳戶餘額／交易演算法／Order emulator／WebSocket 訂閱／無序限制） | A | remain→stay、連字號，不變 |
| 金融商品（instrument）儲存 | C | EN 刪 Betfair/Derive/Polymarket 列舉，zh 同步刪，改泛化句 |
| 時間接縫 | A | 連字號，不變 |
| 隨機性接縫（intro＋重連抖動） | C | 「三個路由呼叫點」計數移除；「傳輸層例外」整節改寫為「重連抖動（jitter）」runtime 分流 |
| Tokio 子模組劃分 | C | intro 改門面（facade）語意；相依清單 reqwest→hyper-util/hyper-rustls；全域替換段重寫 |
| 原生執行緒逃逸規則／模擬下的日誌測試 | A | 句式重排，不變 |
| 範圍邊界 intro／Python 與 FFI／平台範圍限定／未替換的相依 | A | 連字號與 remain→stay，不變 |
| 傳輸範圍限制（原「傳輸層 I/O 未被模擬」） | C | 節名改＋宣稱反轉；相依清單更新；測試模組清單新增 2 條＋path 變更 |
| 訊號處理／日誌在真實 OS 執行緒 | A | remain→stay、via→through，不變 |
| Adapter | C | 「crate 不在範圍內」改「端到端行為在上游模擬測試範圍外；未稽核路徑包含…」 |
| 與其他測試層的關係 | A | blockquote 分號→句號同步 |
| 狀態（runtime 替換／非確定性替換／靜態強制狀態） | A | 連字號，不變 |
| runtime 驗證限制 | C | 整節重寫＋EN 引文塊替換 |
| 模擬煙霧測試（smoke test）閘門（gate） | C | workflow 檔名／pre-flight 順序／兩組→三組／event-store／PriceRaw 寬度／adapter 列 |
| `nautilus-common` 測試 | A | 連字號，不變 |
| Event store 測試 | B | 新小節翻譯 |
| live 啟動對帳（reconciliation） | A | 句式重排，不變 |
| `nautilus-network` 測試 | B | 新增兩段翻譯（simulation.rs 測試、MADSIM_TEST_SEED 種子策略） |
| `nautilus-execution` 測試 | A | thus 句式，不變 |
| `nautilus-core` 接縫（seam）測試 | A | 無變更 |
| Adapter 測試 | B | 新小節翻譯 |
| 整體閘門（gate）覆蓋 | C | 覆蓋清單加已稽核 adapter；「端到端確定性」→「端到端的 adapter 確定性」 |
| 延伸閱讀 | A | 無變更（madsim/turmoil 的 github 連結在 EN 未改） |
| 導讀（zh 側） | — | 隨頁結構更新：加 adapter DST 合約與模擬傳輸、邊界清單改「傳輸範圍限制」 |
| 譯註（zh 側） | — | 保留 5 條＋新增第 6 條（宣示路徑對齊 adapters.md 譯法） |

## C 類重譯要點（每節最易錯三件事）

1. **第一層：runtime 替換**
   - 舊譯「傳遞 crate（tokio-tungstenite 等）不受影響」的宣稱已被 EN 刪除——殘留即錯
   - 新增傳輸邊界連結錨點 `#simulated-http-and-websocket-transport`（頁內連結走 EN 路徑慣例）
   - 「It does not replace Tokio inside dependencies」否定詞不可弱化（不在相依內部替換）
2. **靜態強制**
   - 規則範圍從「1–6＝17 crate／7＝9 crate」改為逐規則列舉；規則 1–4、6 才涵蓋 adapter 檔案，規則 5 只涵蓋兩檔——不可沿用舊的「規則 1 至 6 適用於全部 17 crate」
   - `ADAPTER_PATHS` 為新 API 名，逐字核對
   - 規則 7 範圍新納入 adapter 檔案＋`crates/network/src/websocket/client.rs`
3. **範圍內的 crate**
   - 「不在範圍內」新加 unless 條件（除非整合指南記錄已稽核切片）——條件句漏譯即語義反轉
   - :::warning：靜態涵蓋≠runtime 適用性（被涵蓋檔案可能服務切片外路徑）
   - 「整合指南」＝integration guide，對齊 adapters.md／okx.md zh 用語
4. **金融商品（instrument）儲存**
   - EN 刪除 Betfair／Derive／Polymarket 三條列舉——zh 必須同步刪除（殘留＝虛假列舉）
   - 泛化句主詞仍是「這些 adapter」（發布 `DataEvent::Instrument` 者）
5. **隨機性接縫（seam）**
   - 「三個路由呼叫點」的計數宣稱已移除（數字類）——改「下列接縫（seam）」
   - 「傳輸層例外（`// dst-ok` 標記）」整節改寫為「重連抖動（jitter）」runtime 分流（madsim::rand::thread_rng vs rand::rng）——語義從「被標記的例外」變「被路由的接縫」
   - 新宣稱：同種子重啟 runtime 會重啟模擬抖動序列（可重現性語義）
6. **Tokio 子模組劃分**
   - 相依清單：reqwest 移除、hyper-util／hyper-rustls 加入（API 類）
   - 「更大替換需對墊片化 TcpStream 重建相依」改寫為「全域替換會影響相依；本地邊界以供應串流避開」
   - 「TLS 保持在其模擬範圍之外」是新的範圍宣稱，不可省略
7. **傳輸範圍限制（原傳輸層 I/O 未被模擬）**
   - 節名變更＋宣稱反轉：從「I/O 未模擬」改為「模擬傳輸為明文路徑供應 Madsim 串流；raw socket/TLS/Redis/SQL 在外」
   - 測試模組清單：新增 `http/client.rs::tests`、`http/tests.rs`；`tests/websocket_proxy.rs`→`tests/integration/websocket_proxy.rs`
   - 舊句「一般傳輸確定性需要每個 crate 各自的 madsim 墊片」已刪——殘留即錯
8. **Adapter**
   - 主詞從「Adapter crate 不在範圍內」改為「端到端行為保持在上游模擬測試範圍外」
   - 列舉的四類呼叫點掛在「未稽核路徑」之下（不再是整個 crate 的屬性）
9. **runtime 驗證限制**
   - 舊宣稱「不對範圍內應用路徑跑同種子端到端 diff…沒有回歸閘門驗證」整段棄用
   - 新宣稱兩句：驗證涵蓋接縫（seam）測試與靜態檢查；不跨新程序比較完整 adapter 執行
   - zh 既有 EN 引文塊必須替換為新句（否則引用已不存在的原文）
10. **模擬煙霧測試（smoke test）閘門（gate）**
    - `.github/workflows/dst.yml`→`nightly-tests.yml`；pre-flight 順序移除 `cargo-test-doc`；「dedicated workflow」→「nightly workflow」
    - 「兩組」→「三組」nextest 呼叫；表格新增 adapter 列；check-code-sim 套件集加 `nautilus-event-store` 與 `--no-default-features` 腿
    - 定點寬度宣稱新增 `PriceRaw`（`i64`／`i128`）——數字類，逐字核對
11. **整體閘門（gate）覆蓋**
    - 覆蓋清單加入「已稽核 adapter」
    - 「不驗證端到端確定性」→「不驗證端到端的 adapter 確定性」（限定詞不可丟）
12. **DST 是什麼**
    - 交錯句主詞從動作（改變/重用種子）改為種子本身（不同的種子探索…／同一個種子選中…）
    - madsim 連結 github→crates.io（本節與 soak 節兩處；Further reading 的 github 連結 EN 未改，zh 保持）

## 新術語待辦（glossary 未收，禁自改；首現已括注）

- 宣示路徑（claimed path）——與 adapters.md zh「宣示能力」同族（claim→宣示）
- wire 記錄（transcript）
- 跨新程序證明（fresh-process proof）
- 指令失敗分類（command-failure taxonomy）——adapters.md zh 用「指令失敗的分類」／`CommandFailure` 證據類別
- 模擬的 HTTP 與 WebSocket 傳輸（simulated HTTP and WebSocket transport，節名）
- 交握金鑰（handshake keys）／半關閉（half-close）——networking.md「交握」先例
- 重定向（redirect）——adapters.md zh「重定向」先例（不用「重導向」）
- 車道（lane，smoke lane；CI matrix 語境）
- 沖刷（flush）——corpus 未統一，首現括注

## 待分流清單

無（EN 內容無移往他頁者）。

## 未涵蓋變更＝零聲明

本次 `986369abda..55c0e82053` 對 `docs/concepts/dst.md` 的所有 hunk 均已分類處置，無遺漏。

## 驗證輸出節錄

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py`
  - exit 0；`[OK] link_check: 1793 link(s) all resolve`（修正前 1780，新增錨點後 1793）
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py`
  - exit 1（corpus）；findings 4 筆全在 `concepts/live.md`，**本頁 `concepts/dst.md` 0 findings**（硬要求達標）
  - 初跑曾出現本頁 3 筆「抖動」裸用（glossary B 表 jitter 條），補「（jitter）」括注後歸零
- 依模板禁跑 `--drift --en-ref`（dirty tree fail-closed）；commit 後由主 session 統一驗
- 數字／API 殘留機械核對（zh vs 新 EN 逐 token 計數）：`nautilus-event-store` 3=3、`hyper-util` 2=2、`hyper-rustls` 2=2、`ADAPTER_PATHS` 1=1、`nightly-tests.yml` 2=2、`MADSIM_TEST_SEED` 1=1、`GITHUB_RUN_NUMBER` 1=1、`TransportBackend::Tungstenite` 1=1、`HttpRedirectPolicy` 1=1、`dst/stream.rs` 1=1、`http/simulation.rs` 2=2、`integration/websocket_proxy.rs` 1=1、`i64`/`i128` 1=1、crates.io madsim/turmoil 各 1=1、`reqwest` 0=0（已移除）；已刪內容殘留＝0（Betfair/Derive/Polymarket、cargo-test-doc、dst.yml 均無）；`check-dst-conventions` zh 5 次＝EN 4 次＋導讀 1 次（zh 側編輯層，預期）

## 並行變更聲明

工作期間 working tree 另有他人未提交變更：`ai-analysis/docs-zh/concepts/architecture.md`、`concepts/live.md`（245+/39−）、`concepts/strategies.md`、`developer_guide/spec_data_testing.md`（W2a 批次並行 worker）。term_gate corpus exit 1 的 4 筆 findings 位於 live.md 的並行未提交版本——該等語句（「明確成交作廢事件」「本波對帳」等）經查不存在於 HEAD，屬並行變更引入，非本頁、非預存。gate 計數差異已先歸因再解讀。

## 模板反饋

- 「jitter」類 B 詞在頁域預判時易漏（搜尋時以為是普通名詞）：建議派工單對高風險頁附「本域 B 詞快查清單」（如此頁的 抖動／閘門／門面／接縫／掛鐘／巨集／漂移），可省一輪 gate 往返。
- EN blockquote 引文（zh 側自加的原文引錄）在 EN 改句時不會出現在 diff 的刪除側脈絡之外，需逐條人工比對——本次 5 條引文中 3 條需同步（bitwise-identical 連字號、DST complements 分號→句號、runtime verification limit 整句替換）。
