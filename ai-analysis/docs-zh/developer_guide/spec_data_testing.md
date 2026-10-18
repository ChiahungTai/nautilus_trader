# 資料測試 Spec（Data Testing Spec）

> 原文：[docs/developer_guide/spec_data_testing.md](../../../docs/developer_guide/spec_data_testing.md) · 最後對齊 `55c0e82053` · EN blob: `ce1c234cf5c084c07d7757945202da6d4e6f94a4`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NT 資料面 spec 測試的完整測試矩陣，與 [執行測試 Spec](../../../docs/developer_guide/spec_exec_testing.md) 成對：以 Rust `DataTester` actor（Python 端經 `DataTesterConfig` 內建暴露）逐項驗證 adapter 的資料功能——金融商品（instrument）載入與訂閱、order book 各訂閱模式、quote／trade／bar 串流與歷史請求、衍生性商品資料（derivatives data）——標記價格（mark price）、指數價格（index price）與資金費率（funding rate）——、狀態與收盤事件、選擇權 greeks 與選擇權鏈，到生命週期與自訂參數，共 9 個群組；每張測試卡附前置條件、事件序列、通過準則與跳過條件，頁尾並附 `DataTesterConfig` 全參數速查表。測試矩陣之外另設兩個驗證專節：「時間戳尺度」規定 `ts_event`／`ts_init` 的 Unix 奈秒尺度檢查；「Order book 同步符合規範（conformance）」定義 `BookStreamChecker` 的 book 串流契約、L0-L4 驗證層級、故障目錄與強制技術、oracle 與壓力 harness、帶內驗證。對學習 NT 測試方法論的讀者，這頁示範「測試卡＋回呼（callback）斷言」方法論的資料面半邊——測試群組按資料衍生程度由低到高分層驗收 adapter，資料連通性先於執行測試（執行面見 spec_exec_testing）。

## 正文

使用這套測試矩陣，以 Rust `DataTester` actor 驗證 adapter 的資料功能。Python 將它作為內建 actor 暴露，透過 `nautilus_trader.testkit.DataTesterConfig` 配置。Rust 程式碼則從 `nautilus_testkit::testers` import。測試案例採帶前綴的 ID（例如 TC-D01），並按功能分組。

**每個 adapter 都必須通過與其支援資料型別相符的測試子集。**

> Each adapter must pass the subset of tests matching its supported data types.

測試群組按資料衍生程度由低到高排序：先金融商品（instrument）與原始 book 資料，再 quote、trade、bar 與衍生性商品資料（derivatives data）。通過群組 1-4 的 adapter 視為資料面基線合規。

> Test groups are ordered from least derived to most derived data: instruments and raw book data first, then quotes, trades, bars, and derivatives data. An adapter that passes groups 1-4 is considered baseline data compliant.

adapter 專屬資料行為（自訂頻道、節流（throttling）、快照語義等）記錄在 adapter 自己的指南中，而不是這裡。

> Document adapter-specific data behavior (custom channels, throttling, snapshot semantics, etc.) in the adapter's own guide, not here.

## 前置條件

執行資料測試前：

- 目標金融商品（instrument）可用，且可經由 instrument provider 載入。
- 當 venue 對受測資料要求認證時，已透過環境變數（`{VENUE}_API_KEY`、`{VENUE}_API_SECRET`）設定 API 憑證。
- 若 venue 提供 demo／testnet 模式，使用為該環境建立的憑證。demo 與 production 的 API key 通常各自獨立、不可互換。用錯憑證會產生認證錯誤（如 HTTP 401）。

**Python node 設置**：

使用 `nautilus_trader.live.LiveNode`。需要在 node 建構前註冊 adapter client factory 時，呼叫 `LiveNode.builder(...)`。

```python
from nautilus_trader.common import Environment
from nautilus_trader.config import LiveDataEngineConfig
from nautilus_trader.live import LiveNode
from nautilus_trader.model import TraderId
from nautilus_trader.testkit import DataTesterConfig

node = (
    LiveNode.builder("TESTER-001", TraderId("TESTER-001"), Environment.SANDBOX)
    .with_data_engine_config(LiveDataEngineConfig(time_bars_build_with_no_updates=False))
    .add_data_client(None, adapter_data_client_factory, data_client_config)
    .build()
)

tester_config = DataTesterConfig(
    client_id=client_id,
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
)
node.add_builtin_actor("DataTester", tester_config)
# Register remaining components, then start or run
```

**Rust node 設置**（參考：`crates/adapters/{adapter}/examples/node_data_tester.rs`）：

```rust
use nautilus_testkit::testers::{DataTester, DataTesterConfig};

let tester_config = DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .build()?;
let tester = DataTester::new(tester_config);
node.add_actor(tester)?;
node.run().await?;
```

## 時間戳尺度（timestamp scale）

Nautilus 以 Unix 奈秒（nanoseconds，`UnixNanos`）儲存 `ts_event` 與 `ts_init`。每個帶有這些欄位的資料訊息都必須使用該尺度，而不是殘留未轉換的秒、毫秒或微秒。

- 低於 `10^16` 的值不是合理的 Unix 奈秒時間戳（`10^16` ns 約為 1970-01-01 之後 116 天），通常表示 adapter 未轉換 venue 的原始尺度。
- 正確轉換的秒級（second-precision）venue 時間以 `000000000` 結尾且仍然通過：那是粗精度，不是尺度錯誤。
- live 串流的 `ts_event` 應接近該 session 的掛鐘（wall-clock）時間。歷史請求的結果可能較舊，但只要尺度是奈秒就仍有效。
- `ts_init` 是 Nautilus 建立該物件時的本地時鐘。當 venue 時鐘較快時，可能出現輕微的 `ts_event` > `ts_init` 偏斜。

`DataTester` 會在下列資料型別（含各自的歷史批次）上，於 `ts_event` 或 `ts_init` 未通過尺度檢查時提出警告：

- 金融商品（instrument）、金融商品（instrument）狀態與金融商品（instrument）收盤。
- book deltas 與 book 深度。
- quotes、trades 與 bars。
- 標記價格（mark price）、指數價格（index price）與資金費率（funding rate）。
- 選擇權 greeks。

它不檢查 `on_book` 中重建的 book。對產生該訊息的案例，應將警告視為失敗。

---

## Order book 同步符合規範（conformance）

從 venue 串流維護 book 的 adapter，必須在 venue 與網路故障下保持輸出有效。單元與整合測試套件無法重現 venue 的時序。因此，對 book 同步與恢復機制的變更，需要同時進行確定性模型檢查與針對真實 venue 的 live 驗證。

此處的 **live 驗證** 指僅針對市場資料的觀察：訂閱、請求與故障注入；驗證期間不要下任何委託（order）。**暗訂簿（dark book）** 指已訂閱但從未收到資料的 book。

### book 串流契約

`nautilus_live::book::conformance` 中的 `BookStreamChecker`（由 `nautilus-live` 的 `test-support` feature 啟用）對每個發出的 `OrderBookDeltas` 批次套用以下契約：

- 批次以 `F_LAST` 結尾。每個 `F_LAST` 結束一個事件群組，且 book 必須在每個群組後通過其完整性檢查，因為消費端是在這些邊界上觀察它。
- 快照群組是一個 `Clear` 後接多個 `Add` delta，全部帶 `F_SNAPSHOT` 旗標。單獨一個 `Clear` 是空快照。
- 增量群組既不帶 `F_SNAPSHOT` 也不含 `Clear`，且接在快照之後。
- 當 venue 序號在某個快照事件段（episode）內單調時，每個增量群組的序號必須大於前一個。OKX 的 `seqId` 可能重置。Polymarket、Hyperliquid、Betfair 與 AX Exchange 的 book 不帶 venue 序號。因此這些 venue 的 checker 略過此規則，依賴 oracle。
- 退訂落定後，book 不再發出任何內容。

### 驗證層級

層級要對準變更中風險最高的面向。較高層級涵蓋其下各層級的全部門檻。

| 層級                             | 觸發條件                                                                                          | 方法                                                                     | 驗收                                                                                              |
| -------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| L0 模型                          | 對 `BookSync`、`BookRecovery` 或 adapter 對其用法的任何變更                                        | 對逐 book 狀態機對照參考模型做屬性測試（property test），加上植入的回歸     | 屬性測試（property test）通過，且還原一個已知修復（如缺口所有權（ownership）規則）會使它失敗      |
| L1 符合規範（conformance）       | 對先前已驗證之同步／恢復程式碼的任何變更                                                          | 重跑該 venue 的壓力 harness 或既有 oracle                                | 以文件記錄的門檻 PASS，零 checker 違規、零暗訂簿（dark book）、零未解釋錯誤                       |
| L2 邊界探針（edge probe）        | 邊界行為變更（逾時、停用路徑、預算耗盡、重試上限）                                                | 針對性的邊界情境，包含每個新的調校極值                                   | 每個情境都通過。停用的路徑保持安靜。耗盡的預算會觸及上限值，而遲到的快照仍能恢復 book               |
| L3 競爭情況（race condition）探針 | 併發或順序變更（閘門（gate）、世代（epoch）、重連交互作用），或任何 live 上發現的競爭情況（race condition）修復 | 在獨立 oracle 之下進行故障注入加上訂閱攪動（churn）      | 數十次強制恢復全部完成且零暗訂簿（dark book）。被回報的競爭情況（race condition）情境通過且不再復發 |
| L4 完整驗證                      | 新的同步／恢復實作                                                                                 | L1-L3 加上持續攪動與重連故障 soak                                        | 較低層級的全部門檻在整個 soak 期間維持。恢復延遲保持有界                                          |

L0 屬性測試（property test）是 `crates/live/src/book/sync.rs` 中的 `schedule_keeps_sync_contract`。隨變更一併記錄層級、venue、oracle 與結果。live 驗證發現的修復，從發現它的層級重新開始：重跑必須通過同樣的門檻，而不是更輕的。

### 故障目錄

每個 adapter 無論屬於哪個[恢復家族](../../../docs/developer_guide/adapters.md#order-book-recovery-ownership)，都必須產生以下結果：

| 故障                 | 必要結果                                                                                                                                  |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| 序列缺口             | 輸出止於缺口，且只在新的快照替換 book 後才恢復。                                                                                            |
| 快照缺失或遲到       | 快照截止時間啟動或重試恢復。兩次嘗試之間被接受的快照會結束它。                                                                             |
| 恢復無法啟動         | book 保持無人擁有，並在下一個幀再次請求恢復。被拒絕的 task 會取消其認領的事件段（episode）。                                                |
| 替換遭拒             | 恢復重試。被分類器標記為永久的錯誤會略過預算，改在上限值重試。                                                                             |
| 重試預算耗盡         | 記一條錯誤日誌，然後在上限值持續重試，直到某個快照被接受。                                                                                |
| 恢復中重連           | 執行中的恢復保留其預算、所有權（ownership）與在途（inflight）寫入，且其下一次上限等待立即結束。其他 book 從新的快照重新同步。               |
| 恢復期間退訂         | 恢復與其擱置中的寫入停止，book 不再發出任何內容。                                                                                          |

### 強制技術

偏好不同的順序組合，而非原始數量。一個探針（probe）只有在能強制出套件無法產生的順序（恢復中重連、快照與閘門（gate）開啟競爭、退訂與在途（inflight）訂閱競爭）時，才值得一席之地。僅訊息數量不足以構成探針（probe）的理由。

| 技術                                                         | 施加壓力                                     | 已證有效的數字                                                                     | 實務上抓到的問題                                                |
| ------------------------------------------------------------ | -------------------------------------------- | ---------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| 訂閱攪動（churn）（輪替退訂／重訂，加上週期性完全震盪（flap）） | 恢復啟動、閘門（gate）／世代（epoch）輪替、在途（inflight）取消競爭 | 10-15 分鐘的 run 中以 20 秒為 tick。數十次（40+）強制恢復，零暗訂簿（dark book） | 無法恢復的重複訂閱缺陷（迫使設計重審）                          |
| 流量凍結（STOP 隧道約 40 秒）                                 | 死連線偵測、重連重放、重連後恢復             | 每次 run 2-3 次凍結，間隔數分鐘                                                    | 證明總封包遺失下的重連恢復。尚未抓到缺陷                       |
| proxy 故障注入（按規則丟棄／持有／切斷幀）                    | 缺口處理、被持幀釋放、oracle 符合規範（conformance） | 每次 run 數千（6k+）個 oracle 批次、逐輪缺口計數                          | 逾時縮放的 harness 競爭情況（race condition）（固定觀察窗口對上新預設值） |
| 調校極值（0 加上一個短的非預設值）                            | 停用截止時間的分支、參數端到端貫通           | 每個極值一次短 run（4-5 分鐘），期間保持攪動                                       | 確認了 review 發現的零逾時修復在 live 成立。證明參數貫通       |
| 由 client 發起的重連（公開重連指令，隨後鍛鍊）                | 不動 host 網路的重連恢復                     | 連續 5+ 次重連／對帳（reconciliation）往返                                         | 證明無 host 故障的恢復。尚未抓到缺陷                           |
| 競爭情況（race condition）情境的序列重複                      | 排程器敏感度                                 | 連續 5+ 次 live 通過。確定性 harness 以 100 倍重複                                 | 通過一次但極少失敗的 flake                                     |

將每個 venue 經由它服務的網路位置路由。Polymarket 依地區限制存取。OKX、Lighter、Binance、Hyperliquid 與 AX Exchange 可直連驗證。在長跑之前先確認該路由確實遞送 venue 資料：socket 可能連上，而 venue 保持沉默。venue 在 live 永不產生的分支，屬於以擷取 wire 資料驅動的確定性 harness，不屬於 live run。

### Oracles

oracle 是對 venue 真值的獨立重建，透過 `BookStreamChecker::verify` 與發出的 book 比較：

- 從另一條連線或 REST 快照建構它，絕不從 adapter 自身的狀態。
- 在對齊的 venue 序號上比較。略過無法對齊的樣本；它不算一次通過。
- 快照事件段（episode）在快照之後的比較成功時，即計為已驗證。帶 `Coverage::Episodes` 的 harness（如 OKX）在每個批次抵達時驗證，且除非每個事件段（episode）都獲驗證，否則該 session 視為失敗。帶 `Coverage::Samples` 的 harness（如 Binance）在事後依 update ID 匹配 oracle 樣本。因此它回報的是 oracle 檢查數與未匹配樣本，而不是事件段（episode）覆蓋率。

### 壓力 harness

壓力 harness 是 book 同步與恢復程式碼變更的開發工具。它們不屬於發布的 crates，也不在 CI 中執行。它們使用的 `BookStreamChecker` 隨 `nautilus-live` 的 `test-support` feature 出貨，讓其他測試也能套用同一契約。

使用共享 book 機制的 adapter，將它的 live harness 保存在 `crates/adapters/<venue>/tests/stress/book_stress.rs`，註冊為名為 `<venue>-book-stress` 的測試 target：

```toml
[[test]]
name = "okx-book-stress"
path = "tests/stress/book_stress.rs"
harness = false
test = false
required-features = ["examples"]
```

`harness = false` 讓該 target 擁有自己的 runtime 與參數；`test = false` 讓它不出現在預設的 `cargo test` 與 nextest 執行中。在該 crate 的 dev-dependencies 加入帶 `test-support` feature 的 `nautilus-live`。

共享機制是 `crates/live/tests/book/stress/` 的測試原始碼，各 harness 以 path include 將它編入：

```rust
#[path = "../../../../live/tests/book/stress/mod.rs"]
mod stress;
```

共享模組負責執行 harness，venue 只需實作 `StressVenue` 提供自己的部分：

- 一個 `WireCodec`，將每個 venue 幀分類為 book 快照、book 更新或退訂確認（acknowledgment）。它在任何故障套用之前，先把該幀記入 oracle。它也能改寫幀以植入序列缺口或帶內（in-band）不符，並以 venue 拒絕回應 adapter 的訂閱。
- proxy 路由、資料 client 配置，以及任何額外的 proxy 路由（如 REST 快照 proxy）。
- 對每個發出批次的 oracle 比較、健康 book 的條件，以及啟動自檢。
- 以 `Session` 為對象撰寫的情境。

`FaultProxy` 將 adapter 的 WebSocket 流量轉送到 venue。對上游 URL 不是 WebSocket URL 的路由，它以 raw TCP 轉送 CRLF 定界的行。行路由只服務 proxy 位址，venue 的 `WireCodec::connect` 自行開啟上游連線（例如經由 TLS）。

proxy 套用逐 book 的 `Fault` 規則（丟棄快照或更新、損壞、持有、靜默、退訂時切斷、拒絕訂閱）與全連線範圍的切斷與凍結。`Session` 把每個發出的批次送過 `BookStreamChecker` 與 oracle，並等待 book 治癒。關閉時，它檢查所有 socket 與重連 handle 都已釋放。

各 harness 接受相同的旗標，venue 可再加自己的。`--help` 會列出：

| 旗標              | 意義                                                            | 預設           |
| ----------------- | --------------------------------------------------------------- | -------------- |
| `--scenario NAME` | 要執行的情境。                                                  | `churn`        |
| `--timeout SECS`  | `book_snapshot_timeout_secs`。`0` 停用快照截止時間。            | `10`           |
| `--rounds N`      | 壓力輪數。                                                      | venue 預設     |

明確執行 harness，並剝除 adapter 環境變數：

```bash
CARGO_BUILD_JOBS=16 bash scripts/strip-adapter-env.bash \
  cargo test -p nautilus-okx --features examples --test okx-book-stress -- --timeout 10 --rounds 18
```

Betfair 只對已登入帳戶串流市場資料，因此它的 harness 在設定 Betfair 憑證之下執行。見 [live 恢復驗證](../../../docs/integrations/betfair.md#live-recovery-validation)。AX Exchange 的市場資料同樣需要認證，因此它的 harness 從環境讀取 sandbox 憑證，不經該 wrapper 執行。

harness 對每個事件在 stderr 寫一行，各行以固定字詞開頭：

| 行        | 意義                                                          |
| --------- | ------------------------------------------------------------- |
| `START`   | venue 與參數。                                                |
| `CHECK`   | 啟動自檢或某個情境探針（probe）通過。                         |
| `ROUND`   | 一個壓力輪完成，附其計數器。                                  |
| `SHUTDOWN` | 一個 session 乾淨停止，附其計數器與 oracle 覆蓋率。           |
| `PASS`    | run 結束。恆為通過 run 的最後一行。                           |
| `FAIL`    | 某項檢查失敗或任何執行緒 panic。行程以狀態 1 結束。           |

截止時間失敗會回報每個 proxy 路由收到的 venue 幀，以區分沉默的路由與 adapter 的失敗。

**自檢**：`harness = false` 的 target 無法執行 `#[test]` 函式，因此 venue 在任何 venue 流量之前，於 `StressVenue::self_check` 證明其 wire 解析與 oracle。共享的 proxy、參數解析與 wire book 帶有單元測試，位於 `nautilus-live` 的 `book` 測試 target。以 `cargo nextest run -p nautilus-live --features test-support --test book` 執行它們。

**harness 文件**：在 adapter 的整合指南加入 `Live recovery validation` 標題，涵蓋其檢查、注入的故障、執行指令、情境、旗標與必要端點。OKX、Binance、Lighter、Polymarket、Hyperliquid、Bybit、Betfair 與 AX Exchange 提供 harness。

### 帶內驗證（in-band verification）

當 venue 發布 book 校驗和或 hash 時，驗證它並將不符視為缺口。這能在序列檢查遺漏之處抓到涵蓋資料中的損壞，且無需外部 oracle。

- **Kraken**：在啟用 `validate_l2_checksum` 與 `validate_l3_checksum`（兩者皆為預設）時，對每個 Spot L2 `book` 與 L3 訊息驗證 CRC32 校驗和。
- **Polymarket**：對每個帶 hash 及其完整原像（preimage）的 book 快照驗證該 hash。見[book 快照驗證](../../../docs/integrations/polymarket.md#book-snapshot-validation)。
- **OKX**：`books` 幀帶零值 `checksum`，因此驗證依賴 oracle。

---

以下每個群組以一張摘要表開頭，其後是詳細測試卡。測試 ID 採用留空間的編號，以便插入新測試而不需重新編號。

---

## Group 1：金融商品（instrument）

在測試市場資料流之前，先驗證金融商品（instrument）載入與訂閱。

| TC     | 名稱                             | 說明                                     | 跳過條件                     |
| ------ | -------------------------------- | ---------------------------------------- | ---------------------------- |
| TC-D01 | 請求金融商品（instrument）       | 載入某 venue 的全部金融商品（instrument）。| 永不。                       |
| TC-D02 | 訂閱金融商品（instrument）       | 訂閱金融商品（instrument）更新。          | 無金融商品（instrument）訂閱。|
| TC-D03 | 載入特定金融商品（instrument）   | 以 ID 載入單一金融商品（instrument）。    | 永不。                       |

### TC-D01：請求金融商品（instrument）

| 欄位              | 內容                                                                                          |
| ----------------- | --------------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線。                                                                              |
| **操作**          | DataTester 啟動時請求該 venue 的全部金融商品（instrument）。                                   |
| **事件序列**      | `on_instruments` 回呼（callback）收到金融商品（instrument）清單。                              |
| **通過準則**      | 至少收到一個金融商品（instrument）。每個都有有效的代號（symbol）、價格精度與數量最小變動單位（size increment）。 |
| **跳過條件**      | 永不。                                                                                        |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_instruments=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_instruments(true)
    .build()?
```

### TC-D02：訂閱金融商品（instrument）

| 欄位              | 內容                                                             |
| ----------------- | ---------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                    |
| **操作**          | DataTester 訂閱金融商品（instrument）更新。                       |
| **事件序列**      | `on_instrument` 回呼（callback）收到金融商品（instrument）。      |
| **通過準則**      | 收到金融商品（instrument），帶正確的 `instrument_id` 與有效欄位。 |
| **跳過條件**      | adapter 不支援金融商品（instrument）訂閱。                        |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument(true)
    .build()?
```

### TC-D03：載入特定金融商品（instrument）

| 欄位              | 內容                                                                                      |
| ----------------- | ------------------------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線。                                                                           |
| **操作**          | 透過 instrument provider 以 `InstrumentId` 載入特定金融商品（instrument）。                 |
| **事件序列**      | 載入後金融商品（instrument）可在 cache 中取用。                                            |
| **通過準則**      | 金融商品（instrument）以正確的 ID、價格精度、數量最小變動單位（size increment）與交易規則載入。|
| **跳過條件**      | 永不。                                                                                     |

**注意事項**：

- 這直接測試 instrument provider 的 `load` / `load_async` 方法。
- 驗證金融商品（instrument）已快取，且可透過 `self.cache.instrument(instrument_id)` 取用。

---

## Group 2：Order book

測試 order book 訂閱模式與快照請求。

| TC     | 名稱                       | 說明                            | 跳過條件          |
| ------ | -------------------------- | ------------------------------- | ----------------- |
| TC-D10 | 訂閱 book deltas           | 串流 `OrderBookDeltas` 更新。   | 無 book 支援。   |
| TC-D11 | 定期訂閱 book              | 週期性 `OrderBook` 快照。       | 無 book 支援。   |
| TC-D12 | 訂閱 book 深度             | `OrderBookDepth` 快照。         | 無 book 深度。   |
| TC-D13 | 請求 book 快照             | 一次性 book 快照請求。          | 無 book 快照。   |
| TC-D14 | 從 deltas 建構 managed book | 從 delta 串流建構本地 book。    | 無 book 支援。   |

Python 在這些情境使用 `BookType.L2_MBP`。當 adapter 需要不同的 book 表示法時，Rust builder 可覆寫 `book_type`。

### TC-D10：訂閱 book deltas

| 欄位              | 內容                                                                   |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                          |
| **操作**          | DataTester 訂閱 order book deltas。                                    |
| **事件序列**      | `OrderBookDeltas` 事件在 `on_book_deltas` 收到。                       |
| **通過準則**      | 收到的 delta 帶有效金融商品（instrument）ID。至少一個 delta 含 bid／ask 更新。 |
| **跳過條件**      | adapter 不支援 order book 資料。                                       |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_deltas=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_deltas(true)
    .book_type(BookType::L2_MBP)
    .build()?
```

### TC-D11：定期訂閱 book

| 欄位              | 內容                                                                                  |
| ----------------- | -------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                                          |
| **操作**          | DataTester 訂閱週期性 order book 快照。                                                |
| **事件序列**      | `OrderBook` 事件以配置的間隔在 `on_book` 收到。                                        |
| **通過準則**      | 收到的 book 快照帶 bid／ask 檔位。更新大致以配置的間隔抵達。                           |
| **跳過條件**      | adapter 不支援 order book 資料。                                                       |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_at_interval=True,
    book_depth=10,
    book_interval_ms=1000,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_at_interval(true)
    .book_type(BookType::L2_MBP)
    .book_depth(10)
    .book_interval_ms(1000)
    .build()?
```

### TC-D12：訂閱 book 深度

| 欄位              | 內容                                                                  |
| ----------------- | --------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                        |
| **操作**          | DataTester 訂閱 `OrderBookDepth` 快照。                               |
| **事件序列**      | `OrderBookDepth` 事件在 `on_book_depth` 收到。                        |
| **通過準則**      | 深度快照（depth snapshot）遵守請求的層數上限。價格排序正確。          |
| **跳過條件**      | adapter 不支援 book 深度訂閱。                                        |

選擇 venue 支援的深度；其上限見 adapter 指南。`book_depth` 套用於所有啟用的 book 訂閱以及 book 快照請求。省略它時使用 adapter 預設值。

- 深度與 deltas 或間隔 book 並行時，DataTester 以 `managed=False` 訂閱深度，使它不能覆寫由 delta 管理的 book。
- 只啟用深度時，它的 managed 設定跟隨 `manage_book`。

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_depth=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_depth(true)
    .book_type(BookType::L2_MBP)
    .build()?
```

### TC-D13：請求 book 快照

| 欄位              | 內容                                                        |
| ----------------- | ------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                |
| **操作**          | DataTester 請求一次性 order book 快照。                      |
| **事件序列**      | 透過歷史資料回呼（callback）收到 book 快照。                 |
| **通過準則**      | 快照含帶有效價格與數量的 bid／ask 檔位。                     |
| **跳過條件**      | adapter 不支援 book 快照請求。                               |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_book_snapshot=True,
    book_depth=10,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_book_snapshot(true)
    .book_depth(10)
    .build()?
```

### TC-D14：從 deltas 建構 managed book

| 欄位              | 內容                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、book deltas 串流中。                           |
| **操作**          | DataTester 以 `manage_book=True` 訂閱 deltas。從 delta 串流建構本地 order book。            |
| **事件序列**      | `OrderBookDeltas` 套用到本地 `OrderBook`。book 以配置的深度輸出日誌。                        |
| **通過準則**      | 本地 book 從 deltas 正確建構。bid 檔位遞減、ask 檔位遞增。初始快照後 book 非空。             |
| **跳過條件**      | adapter 不支援 order book 資料。                                                             |

**注意事項**：

- managed book 把每個 delta 套用到由 actor 維護的 `OrderBook` 實例。
- 用 `book_levels_to_print` 控制日誌詳細度。

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_book_deltas=True,
    manage_book=True,
    book_levels_to_print=10,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_book_deltas(true)
    .manage_book(true)
    .book_type(BookType::L2_MBP)
    .build()?
```

`DataTesterConfig` 暴露了 `request_book_deltas`，但 `DataTester` 不會發出該歷史請求。在 tester 實作該請求路徑之前，請透過自訂 actor 測試 adapter 的歷史 book delta 支援。

> `DataTesterConfig` exposes `request_book_deltas`, but `DataTester` does not issue that historical request. Test an adapter's historical book delta support through a custom actor until the tester implements the request path.

---

## Group 3：Quotes

測試 quote tick 訂閱與歷史請求。

| TC     | 名稱             | 說明                                  | 跳過條件           |
| ------ | ---------------- | ------------------------------------- | ------------------ |
| TC-D20 | 訂閱 quotes      | 驗證啟動後 `QuoteTick` 事件流動。     | 永不。             |
| TC-D21 | 請求歷史 quotes  | 請求歷史 quote tick。                 | 無歷史 quotes。    |

### TC-D20：訂閱 quotes

| 欄位              | 內容                                                                |
| ----------------- | -------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                       |
| **操作**          | DataTester 啟動時訂閱 quotes。                                       |
| **事件序列**      | `QuoteTick` 事件在 `on_quote` 收到。                                 |
| **通過準則**      | 至少收到一個 `QuoteTick`，帶有效 bid／ask 價格與數量。bid < ask。    |
| **跳過條件**      | 永不。                                                               |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .build()?
```

### TC-D21：請求歷史 quotes

| 欄位              | 內容                                                          |
| ----------------- | -------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                  |
| **操作**          | DataTester 請求歷史 quote tick。                               |
| **事件序列**      | 歷史 quote 批次透過 `on_historical_quotes` 收到。              |
| **通過準則**      | 收到的 quote 帶有效的時間戳、bid／ask 價格與數量。                              |
| **跳過條件**      | adapter 不支援歷史 quote 請求。                                |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_quotes=True,
)
```

---

## Group 4：Trades

測試 trade tick 訂閱與歷史請求。

| TC     | 名稱             | 說明                                  | 跳過條件           |
| ------ | ---------------- | ------------------------------------- | ------------------ |
| TC-D30 | 訂閱 trades      | 驗證啟動後 `TradeTick` 事件流動。     | 永不。             |
| TC-D31 | 請求歷史 trades  | 請求歷史 trade tick。                 | 無歷史 trades。    |

### TC-D30：訂閱 trades

| 欄位              | 內容                                                                 |
| ----------------- | --------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                        |
| **操作**          | DataTester 啟動時訂閱 trades。                                        |
| **事件序列**      | `TradeTick` 事件在 `on_trade` 收到。                                  |
| **通過準則**      | 至少收到一個 `TradeTick`，帶有效價格、數量與主動方（aggressor side）。|
| **跳過條件**      | 永不。                                                                |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_trades=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_trades(true)
    .build()?
```

### TC-D31：請求歷史 trades

| 欄位              | 內容                                                                  |
| ----------------- | ---------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                          |
| **操作**          | DataTester 請求歷史 trade tick。                                       |
| **事件序列**      | 歷史 trade 批次透過 `on_historical_trades` 收到。                      |
| **通過準則**      | 收到的 trade 帶有效的時間戳、價格、數量與 trade ID。                                   |
| **跳過條件**      | adapter 不支援歷史 trade 請求。                                        |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_trades=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_trades(true)
    .build()?
```

---

## Group 5：Bars

測試 bar 訂閱與歷史請求。

| TC     | 名稱            | 說明                            | 跳過條件          |
| ------ | --------------- | ------------------------------- | ----------------- |
| TC-D40 | 訂閱 bars       | 驗證啟動後 `Bar` 事件流動。     | 無 bar 支援。     |
| TC-D41 | 請求歷史 bars   | 請求歷史 OHLCV bar。            | 無歷史 bars。     |

### TC-D40：訂閱 bars

| 欄位              | 內容                                                                                 |
| ----------------- | ------------------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、bar 型別已配置。                        |
| **操作**          | DataTester 為配置的 `BarType` 訂閱 bar。                                              |
| **事件序列**      | `Bar` 事件在 `on_bar` 收到。                                                          |
| **通過準則**      | 至少收到一個 `Bar`，帶有效 OHLCV 值。high >= low、high >= open、high >= close。      |
| **跳過條件**      | adapter 不支援 bar 訂閱。                                                             |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    bar_types=[BarType.from_str("BTCUSDT-PERP.VENUE-1-MINUTE-LAST-EXTERNAL")],
    subscribe_bars=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .bar_types(vec![bar_type])
    .subscribe_bars(true)
    .build()?
```

### TC-D41：請求歷史 bars

| 欄位              | 內容                                                          |
| ----------------- | ---------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入、bar 型別已配置。   |
| **操作**          | DataTester 為配置的 `BarType` 請求歷史 bar。                    |
| **事件序列**      | 歷史 bar 透過回呼（callback）收到。                             |
| **通過準則**      | 收到的 bar 帶有效 OHLCV 值與遞增時間戳。                        |
| **跳過條件**      | adapter 不支援歷史 bar 請求。                                   |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    bar_types=[BarType.from_str("BTCUSDT-PERP.VENUE-1-MINUTE-LAST-EXTERNAL")],
    request_bars=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .bar_types(vec![bar_type])
    .request_bars(true)
    .build()?
```

---

## Group 6：衍生性商品資料（derivatives data）

測試衍生性商品專屬資料流：標記價格（mark price）、指數價格（index price）與資金費率（funding rate）。

| TC     | 名稱                                 | 說明                     | 跳過條件           |
| ------ | ------------------------------------ | ------------------------ | ------------------ |
| TC-D50 | 訂閱標記價格（mark price）           | `MarkPriceUpdate` 事件。 | 非衍生性商品。     |
| TC-D51 | 訂閱指數價格（index price）          | `IndexPriceUpdate` 事件。| 非衍生性商品。     |
| TC-D52 | 訂閱資金費率（funding rate）         | `FundingRateUpdate` 事件。| 非永續合約。       |
| TC-D53 | 請求歷史資金費率（funding rate）     | 歷史資金費率（funding rate）資料。| 非永續合約。|

### TC-D50：訂閱標記價格（mark price）

| 欄位              | 內容                                                                      |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、衍生性商品金融商品（instrument）已載入。                    |
| **操作**          | DataTester 訂閱標記價格（mark price）更新。                                 |
| **事件序列**      | `MarkPriceUpdate` 事件在 `on_mark_price` 收到。                             |
| **通過準則**      | 至少收到一個 `MarkPriceUpdate`，帶有效金融商品（instrument）ID 與標記價格（mark price）。|
| **跳過條件**      | 金融商品（instrument）非衍生性商品，或 adapter 不提供標記價格（mark price）。|

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_mark_prices=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_mark_prices(true)
    .build()?
```

### TC-D51：訂閱指數價格（index price）

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、衍生性商品金融商品（instrument）已載入。                      |
| **操作**          | DataTester 訂閱指數價格（index price）更新。                                  |
| **事件序列**      | `IndexPriceUpdate` 事件在 `on_index_price` 收到。                             |
| **通過準則**      | 至少收到一個 `IndexPriceUpdate`，帶有效金融商品（instrument）ID 與指數價格（index price）。|
| **跳過條件**      | 金融商品（instrument）非衍生性商品，或 adapter 不提供指數價格（index price）。|

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_index_prices=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_index_prices(true)
    .build()?
```

### TC-D52：訂閱資金費率（funding rate）

| 欄位              | 內容                                                                   |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、永續合約金融商品（instrument）已載入。                   |
| **操作**          | DataTester 訂閱資金費率（funding rate）更新。                            |
| **事件序列**      | `FundingRateUpdate` 事件在 `on_funding_rate` 收到。                      |
| **通過準則**      | 至少收到一個 `FundingRateUpdate`，帶有效金融商品（instrument）ID 與費率。|
| **跳過條件**      | 金融商品（instrument）非永續合約，或 adapter 不提供資金費率（funding rate）。|

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_funding_rates=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_funding_rates(true)
    .build()?
```

### TC-D53：請求歷史資金費率（funding rate）

| 欄位              | 內容                                                                      |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、永續合約金融商品（instrument）已載入。                       |
| **操作**          | DataTester 請求歷史資金費率（funding rate）（預設 7 天回看窗口）。           |
| **事件序列**      | 歷史資金費率（funding rate）透過回呼（callback）收到。                       |
| **通過準則**      | 收到的資金費率（funding rate）帶有效的時間戳與費率值。                                         |
| **跳過條件**      | 金融商品（instrument）非永續合約，或 adapter 不支援歷史資金費率（funding rate）請求。|

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    request_funding_rates=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_funding_rates(true)
    .build()?
```

---

## Group 7：金融商品（instrument）狀態

測試金融商品（instrument）狀態與收盤事件訂閱。

| TC     | 名稱                                 | 說明                      | 跳過條件           |
| ------ | ------------------------------------ | ------------------------- | ------------------ |
| TC-D60 | 訂閱金融商品（instrument）狀態       | `InstrumentStatus` 事件。 | 無狀態支援。       |
| TC-D61 | 訂閱金融商品（instrument）收盤       | `InstrumentClose` 事件。  | 無收盤支援。       |

### TC-D60：訂閱金融商品（instrument）狀態

| 欄位              | 內容                                                       |
| ----------------- | ------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。               |
| **操作**          | DataTester 訂閱金融商品（instrument）狀態更新。              |
| **事件序列**      | `InstrumentStatus` 事件在 `on_instrument_status` 收到。      |
| **通過準則**      | 收到狀態事件，帶有效 `MarketStatusAction`（如 `Trading`）。  |
| **跳過條件**      | adapter 不支援金融商品（instrument）狀態訂閱。               |

**注意事項**：

- 狀態事件可能只在狀態變化時觸發（如暫停交易 -> 恢復交易）。
- 正常交易時段中，訂閱時可能收到一次 `Trading` 狀態。

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument_status=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument_status(true)
    .build()?
```

### TC-D61：訂閱金融商品（instrument）收盤

| 欄位              | 內容                                                         |
| ----------------- | -------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、金融商品（instrument）已載入。                 |
| **操作**          | DataTester 訂閱金融商品（instrument）收盤事件。                |
| **事件序列**      | `InstrumentClose` 事件在 `on_instrument_close` 收到。          |
| **通過準則**      | 收到收盤事件，帶有效收盤價與收盤類型。                         |
| **跳過條件**      | adapter 不支援金融商品（instrument）收盤訂閱。                 |

**注意事項**：

- 收盤事件通常在傳統市場的交易日結束時觸發。
- 24/7 加密 venue 可能不觸發，除非 adapter 合成每日收盤。

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_instrument_close=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_instrument_close(true)
    .build()?
```

---

## Group 8：選擇權 greeks

測試選擇權 greeks 與選擇權鏈訂閱。

| TC     | 名稱                 | 說明                                       | 跳過條件           |
| ------ | -------------------- | ------------------------------------------ | ------------------ |
| TC-D62 | 訂閱選擇權 greeks    | 單一金融商品（instrument）的 `OptionGreeks` 資料。| 無 greeks 支援。 |
| TC-D63 | 訂閱選擇權鏈         | 某序列的 `OptionChainSlice` 快照。         | 無選擇權鏈支援。   |

### TC-D62：訂閱選擇權 greeks

| 欄位              | 內容                                                          |
| ----------------- | --------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、選擇權金融商品（instrument）已載入。            |
| **操作**          | DataTester 訂閱選擇權 greeks 更新。                             |
| **事件序列**      | `OptionGreeks` 事件在 `on_option_greeks` 收到。                 |
| **通過準則**      | 收到的 greeks 帶有效 delta、gamma、vega、theta 值。             |
| **跳過條件**      | adapter 不支援選擇權 greeks 訂閱。                              |

**注意事項**：

- greeks 僅在選擇權金融商品（instrument）上可用。
- 數值依 venue 的定價模型而定，可能在每次 quote 變動時更新。
- 部分 venue（Bybit、Deribit）逐金融商品（instrument）訂閱。OKX 按金融商品（instrument）家族訂閱，再過濾到請求的金融商品（instrument）。
- venue 不提供 `rho` 時，`rho` 可能為零（Bybit、OKX）。
- `underlying_price` 與 `open_interest` 依 venue 頻道可能為 `None`。

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_option_greeks=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_option_greeks(true)
    .build()?
```

### TC-D63：訂閱選擇權鏈

| 欄位              | 內容                                                                  |
| ----------------- | ----------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、該序列的選擇權金融商品（instrument）已載入。            |
| **操作**          | DataTester 為某序列訂閱選擇權鏈快照。                                   |
| **事件序列**      | `OptionChainSlice` 快照在 `on_option_chain` 收到。                      |
| **通過準則**      | 鏈快照含符合該序列之金融商品（instrument）的 greeks。                   |
| **跳過條件**      | adapter 不支援選擇權鏈訂閱。                                            |

**注意事項**：

- 選擇權鏈訂閱由資料引擎（data engine）管理，它會在內部建立逐金融商品（instrument）的 quote 與 greeks 訂閱。
- 動態履約價（strike）範圍需要在金融商品（instrument）訂閱開始前先有 ATM 價格。資料引擎（data engine）會請求一個初始參考價格，否則就等待 live 的選擇權 greeks。
- 尚無法透過 `DataTesterConfig` 配置。需要以 `subscribe_option_chain` 與 `OptionSeriesId` 手動設置 actor。

> Option chain subscriptions are managed by the DataEngine, which creates per-instrument quote and greeks subscriptions internally.

---

## Group 9：生命週期

測試 actor 生命週期行為：退訂處理、退役（retirement）清理與自訂參數。

| TC     | 名稱               | 說明                                     | 跳過條件         |
| ------ | ------------------ | ---------------------------------------- | ---------------- |
| TC-D70 | 停止時退訂         | actor 停止時從 data feed 退訂。          | 無退訂支援。     |
| TC-D71 | 自訂訂閱參數       | adapter 專屬訂閱參數。                   | 不適用。         |
| TC-D72 | 自訂請求參數       | adapter 專屬請求參數。                   | 不適用。         |
| TC-D73 | 退役清理           | 釋放 actor 保留的資料訂閱。              | 不適用。         |
| TC-D74 | DeFi 共享 pool 需求 | 讓共享 pool feed 持續到最終擁有者為止。  | 無 DeFi 支援。   |
| TC-D75 | DeFi 啟動程序取消  | 捨棄已取消之 pool 啟動程序的快照。       | 無 DeFi 支援。   |

### TC-D70：停止時退訂

| 欄位              | 內容                                                            |
| ----------------- | ----------------------------------------------------------------- |
| **前置條件**      | 活躍的資料訂閱（quote、trade、book）。                            |
| **操作**          | 以 `can_unsubscribe=True`（預設）停止 actor。                     |
| **事件序列**      | 資料訂閱被移除。之後不再收到資料事件。                            |
| **通過準則**      | 乾淨退訂。日誌無錯誤。停止後無資料事件。                          |
| **跳過條件**      | adapter 不支援退訂。                                              |

**Python 配置**：

```python
DataTesterConfig(
    instrument_ids=[instrument_id],
    subscribe_quotes=True,
    subscribe_trades=True,
    can_unsubscribe=True,
)
```

**Rust 配置**：

```rust
DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .subscribe_trades(true)
    .can_unsubscribe(true)
    .build()?
```

### TC-D71：自訂訂閱參數

| 欄位              | 內容                                                                    |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | adapter 已連線、adapter 接受額外訂閱參數。                                |
| **操作**          | 以 adapter 專屬 `subscribe_params` 訂閱。                                 |
| **事件序列**      | 訂閱建立且套用自訂參數。                                                  |
| **通過準則**      | 資料在 adapter 專屬參數生效下流動。                                       |
| **跳過條件**      | 不適用（adapter 專屬）。                                                  |

**Rust 配置**：

```rust
use nautilus_core::Params;
use serde_json::json;

let mut subscribe_params = Params::new();
subscribe_params.insert("key".to_string(), json!("value"));

DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .subscribe_quotes(true)
    .subscribe_params(subscribe_params)
    .build()?
```

**注意事項**：

- `subscribe_params` 對 DataTester 不透明，直接透傳給 adapter。
- Python 的 `DataTesterConfig` 建構子不暴露這個 Rust 專屬欄位。
- 支援的參數請查閱 adapter 的指南。

### TC-D72：自訂請求參數

| 欄位              | 內容                                                                  |
| ----------------- | ------------------------------------------------------------------------ |
| **前置條件**      | adapter 已連線、adapter 接受額外請求參數。                               |
| **操作**          | 以 adapter 專屬 `request_params` 請求資料。                              |
| **事件序列**      | 請求被完成且套用自訂參數。                                               |
| **通過準則**      | 歷史資料在 adapter 專屬參數生效下收到。                                  |
| **跳過條件**      | 不適用（adapter 專屬）。                                                 |

**Rust 配置**：

```rust
use nautilus_core::Params;
use serde_json::json;

let mut request_params = Params::new();
request_params.insert("key".to_string(), json!("value"));

DataTesterConfig::builder()
    .client_id(client_id)
    .instrument_ids(vec![instrument_id])
    .request_quotes(true)
    .request_params(request_params)
    .build()?
```

**注意事項**：

- `request_params` 對 DataTester 不透明，直接透傳給 adapter。
- Python 的 `DataTesterConfig` 建構子不暴露這個 Rust 專屬欄位。
- 支援的參數請查閱 adapter 的指南。

### TC-D73：退役清理

| 欄位              | 內容                                                                       |
| ----------------- | --------------------------------------------------------------------------- |
| **前置條件**      | 某個 actor 帶有 venue 支撐的訂閱。兩個 actor 共享一個內部聚合的 bar。       |
| **操作**          | 先退役第一個 actor，再透過 trader 退役第二個 actor。                        |
| **事件序列**      | `on_dispose` 完成。送出退訂指令。該 actor 除籍（deregistered）。            |
| **通過準則**      | 第一次退役保持共享資料活躍。最終的退役釋放保留的路由，且不留任何已退役 actor 的處理器（handler）。 |
| **跳過條件**      | 不適用。                                                                    |

共享 bar 必須在第一個 actor 退役後保持活躍，並在最後一個 actor 退役後停止。

**注意事項**：

- `DataTesterConfig` 不涵蓋多 actor 退役。手動建立兩個 actor，再透過 Python `Controller.remove_actor` 或 Rust `Trader::remove_actor` 移除它們。
- 若 `on_dispose` 失敗，該 actor 必須保持註冊且訂閱完整，讓之後的退役能釋放它們，而不需再次叫用失敗的 hook。
- 失敗的 `on_stop` 或 `on_fault` 不得阻擋退役：銷毀與除籍仍必須從對應的過渡狀態完成。

### TC-D74：DeFi 共享 pool 需求

| 欄位              | 內容                                                                     |
| ----------------- | -------------------------------------------------------------------------- |
| **前置條件**      | 一個 DeFi 資料 client。兩個 actor 經由相同或重疊的訂閱型別訂閱同一個 pool。 |
| **操作**          | 先退役或退訂一個 actor，再處理另一個；兩種順序各做一次。                    |
| **事件序列**      | 第一次釋放不對共享型別送出 client 退訂。最終的釋放退訂並停止 pool 更新器。  |
| **通過準則**      | pool 事件持續送達剩餘的 actor 與 profiler，直到最終的釋放。之後不再流動。   |
| **跳過條件**      | adapter 不提供 DeFi pool 訂閱。                                            |

涵蓋這些重疊：

- 兩個 actor 使用相同訂閱型別，以任一順序退役。
- `SubscribePool` 與每個較窄型別（swaps、liquidity updates、fee collects、flash events）的組合，兩種退訂順序各做一次。只要任一訂閱仍在，較窄的事件過濾就必須保持活躍。
- 同一個 pool 在兩個資料 client 上。各 client 保有自己的需求，pool 更新器持續運作，直到兩者都釋放。

**注意事項**：

- `DataTesterConfig` 不涵蓋 DeFi pool 訂閱。手動建立這些 actor。
- 來自單一 actor 的重複退訂，不得釋放另一個 actor 的需求。

### TC-D75：DeFi 啟動程序取消

| 欄位              | 內容                                                                        |
| ----------------- | ---------------------------------------------------------------------------- |
| **前置條件**      | 一個 DeFi 資料 client。pool 不在 cache 中，因此訂閱會請求 pool 快照。       |
| **操作**          | 訂閱，在 pool 定義抵達前釋放最終擁有者，然後再次訂閱。                      |
| **事件序列**      | 送出兩個快照請求。第一個請求的回應在第二次訂閱之後抵達。                    |
| **通過準則**      | 引擎捨棄第一個回應。只有當前請求的回應會安裝 profiler。                     |
| **跳過條件**      | adapter 不提供 pool 快照。                                                   |

**注意事項**：

- 第二次訂閱只在 pool 不在 cache 中時請求新的快照。第一個請求的 pool 定義一旦抵達，之後的訂閱就改從快取的 pool 建構 profiler，因此本案需要延遲的回應。
- 引擎重置或斷線也會取消擱置中的啟動程序。在之後抵達的回應不得安裝 profiler。

---

## DataTester 配置參考

Python 建構子接受以下參數。預設值為建構後解析出的值。歷史 quote、trade 與 bar 請求使用一小時回看窗口。資金費率（funding rate）請求使用七天。回看窗口無法透過 `DataTesterConfig` 配置。

| 參數                          | 型別                 | 預設值  | 影響群組        |
| ----------------------------- | -------------------- | ------- | --------------- |
| `actor_id`                    | `ActorId?`           | `None`  | 全部            |
| `client_id`                   | `ClientId?`          | `None`  | 全部            |
| `instrument_ids`              | `list[InstrumentId]` | `[]`    | 全部            |
| `bar_types`                   | `list[BarType]?`     | `None`  | 5               |
| `subscribe_book_deltas`       | `bool`               | `False` | 2               |
| `subscribe_book_depth`        | `bool`               | `False` | 2               |
| `subscribe_book_at_interval`  | `bool`               | `False` | 2               |
| `subscribe_quotes`            | `bool`               | `False` | 3               |
| `subscribe_trades`            | `bool`               | `False` | 4               |
| `subscribe_mark_prices`       | `bool`               | `False` | 6               |
| `subscribe_index_prices`      | `bool`               | `False` | 6               |
| `subscribe_funding_rates`     | `bool`               | `False` | 6               |
| `subscribe_bars`              | `bool`               | `False` | 5               |
| `subscribe_instrument`        | `bool`               | `False` | 1               |
| `subscribe_instrument_status` | `bool`               | `False` | 7               |
| `subscribe_instrument_close`  | `bool`               | `False` | 7               |
| `subscribe_option_greeks`     | `bool`               | `False` | 8               |
| `can_unsubscribe`             | `bool`               | `True`  | 9               |
| `request_instruments`         | `bool`               | `False` | 1               |
| `request_book_snapshot`       | `bool`               | `False` | 2               |
| `request_book_deltas`         | `bool`               | `False` | 未實作         |
| `request_quotes`              | `bool`               | `False` | 3               |
| `request_trades`              | `bool`               | `False` | 4               |
| `request_bars`                | `bool`               | `False` | 5               |
| `request_funding_rates`       | `bool`               | `False` | 6               |
| `book_depth`                  | `PositiveInt?`       | `None`  | 2               |
| `book_interval_ms`            | `PositiveInt`        | `1000`  | 2               |
| `book_levels_to_print`        | `PositiveInt`        | `10`    | 2               |
| `manage_book`                 | `bool`               | `True`  | 2               |
| `log_data`                    | `bool`               | `True`  | 全部            |
| `stats_interval_secs`         | `int`                | `5`     | 全部            |
| `log_events`                  | `bool`               | `True`  | 全部            |
| `log_commands`                | `bool`               | `True`  | 全部            |

Rust builder 另外暴露這些參數：

| 參數              | 型別      | 預設值   | 影響群組        |
| ----------------- | --------- | -------- | -------------- |
| `book_type`       | `BookType`| `L2_MBP` | 2              |
| `subscribe_params`| `Params?` | `None`   | 9              |
| `request_params`  | `Params?` | `None`   | 9              |

---

## 譯註

1. 本頁與 [執行測試 Spec](../../../docs/developer_guide/spec_exec_testing.md) 成對：執行面用 `ExecTester` strategy，資料面用本頁的 `DataTester` actor。NT 文檔的驗收順序是資料連通性先由本頁驗證，再跑執行測試。
2. 測試 ID 刻意跳號（D01-D03 之後接 D10-D14，各群組內十位數跳號）是原文採用的 spaced numbering——在既有編號間保留插入空間，便於新增測試而不重新編號，非譯文缺漏。另注意群組 7（狀態／收盤）與群組 8（選擇權）共用 D6x 編號段（D60-D63 連續），是兩個群組共享一段編號空間；群組 9 佔用 D7x 段（D70-D75 連續填滿）。
3. `request_book_deltas` 參數已於 `DataTesterConfig` 暴露，但 `DataTester` 尚未實作發送路徑（原文明言）——測 adapter 的歷史 book delta 支援目前需自訂 actor；配置參考表中該參數的「影響群組」欄標「未實作」即此意。
4. 未登錄 glossary 的詞依以下方式處理（建議已列於翻譯報告，待裁決）：greeks、選擇權鏈沿用 corpus 既有用法（concepts/message_bus.md「選擇權 greeks」「選擇權鏈切片」）；衍生性商品、永續合約、快照自然化；oracle、harness（壓力 harness）、soak、pool、profiler 保留英文（harness、soak 為 glossary A 表；oracle 依 adapters.md 先例）；暗訂簿（dark book）、攪動（churn）、探針（probe）、帶內（in-band）、原像（preimage）、退役（retirement）、除籍（deregistered）首現括注；偏斜（skew）自然化（同 spec_exec_testing「時間戳尺度」節用法）；事件段（episode）每次括注（glossary 註記待補注後升 B）。指數價格（index price）、履約價（strike）、數量最小變動單位（size increment）、節流（throttling）、衍生性商品資料（derivatives data）已登錄 glossary B 表每次括注；遠期價格（forward price）一詞隨 EN 改寫自本頁消失（選擇權鏈改由資料引擎（data engine）請求初始參考價格）。
