# 文檔品質檢查報告 — dst.md

**檔案**: `ai-analysis/docs-zh/concepts/dst.md`（685 行，working tree 未 commit 版本，W2a 批次三剛完成對帳）
**基準**: EN `docs/concepts/dst.md`（828 行，blob `cd4d2b949a020a0fe43b0c5c65445b0de770ebe3`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2a 對帳後複驗
**整體評分**: **96/100**

## 機械驗證證據

| 檢查 | 命令 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object docs/concepts/dst.md` | `cd4d2b949a020a0fe43b0c5c65445b0de770ebe3` ＝ 檔頭記錄 blob → **對齊新鮮** |
| 對齊 commit | `git log -1 55c0e82053` | 存在（Release Rust crates 0.66.0 and Python package 2.0.0rc7） |
| 引用路徑存在性 | 逐一 `[ -e ]` 30 個 repo 相對路徑 | 全部 OK（hook 腳本、soak 腳本、25 個 crate 源碼/測試路徑、glossary、README、nightly-tests.yml、clippy.toml） |
| 跨檔錨點 | `rg '^#'` 於目標檔 | `#adapter-dst-contract`、`#simulated-http-and-websocket-transport`、`#signal-handling`、`#network-seed-soaks`、`#implementation-notes`、`#logging-runs-on-real-os-threads`（dst.md EN）；`#deterministic-simulation`（developer_guide/adapters.md）；`#deterministic-simulation-testing`（docs/integrations/okx.md:1541）全存在 |
| hook 規則範圍 | 讀 `.pre-commit-hooks/check_dst_conventions.sh` | `IN_SCOPE_CRATES` 17 項與文檔 16+backtest 清單**逐一相符**；`RULE5_FILES`＝2 檔（`crates/live/src/execution/manager.rs`＋`crates/execution/src/matching_engine/mod.rs`）；`RULE7_CRATES`＝恰好 9 crate＋`ADAPTER_PATHS`＋`crates/network/src/websocket/client.rs`；規則 1-4/6 的 `GLOBS`＝17 crate＋`ADAPTER_PATHS`——與文檔 L165-167 逐條對應 |
| 煙霧閘門：Makefile | 讀 `Makefile` L205-214、L453-458、L503-505、L1085-1089 | `SIM_PACKAGES`＝6 套件（common/core/event-store/network/execution/live）、`SIM_ADAPTER_PACKAGES`＝okx/coinapi/derive、`SIM_HIGH_PRECISION_PACKAGES`＝common+execution、`cargo-test-sim`＝**恰好三個 nextest 呼叫**（feature/套件集/`-E 'test(dst::)'` 與文檔三組表逐格相符）；`check-code-sim` 兩腿（`--features simulation`＋adapter `--no-default-features`）；`pre-flight-steps` 順序 check-code-sim > cargo-test-sim > cargo-test-extras ＝ 文檔 L614 |
| 煙霧閘門：workflow | `rg` 於 `.github/workflows/nightly-tests.yml` | job 名 `dst smoke (cfg madsim)`（L225）、`MADSIM_TEST_NUM: "5"`（L236）、`MADSIM_TEST_SEED=$((GITHUB_RUN_NUMBER * MADSIM_TEST_NUM))`（L263）、`make check-code-sim`→`make cargo-test-sim`（L259/265）——與文檔 L613/L652 宣稱一致；舊 `dst.yml` 已不存在（工作流目錄僅 nightly-merge/nightly-tests），**遷移宣稱成立** |
| 舊宣稱殘留 | `rg "Betfair\|Polymarket\|reqwest\|cargo-test-doc\|dst\.yml\|各自的 madsim\|三個路由"` | **0 命中**（exit 1）——W2a 刪除項無殘留 |
| 識別碼逐字 | `rg` 於源碼 | `test_dst_wall_clock_advances_with_virtual_time`（crates/common/src/live/dst.rs:285）、`test_init_under_madsim_skips_writer_thread_and_forces_bypass`（logger.rs:3317）、`duration_since_unix_epoch`（crates/core/src/time.rs:84）、`TimeHandle::try_current`（time.rs:120）、`send_ctrl_c`（live/dst.rs）、`NAUTILUS_TURMOIL_SOAK_{START,COUNT,PROGRESS_INTERVAL}`＋預設 0/無上限/100（soak 腳本 L13-15）全存在且逐字相符 |
| 標題對位 | `rg '^#{2,4} '` 兩檔比對 | EN 12 個 `##` 全 1:1 同序同級；ZH 僅增 導讀/正文/譯註（corpus 包裹層）；Status 五小節與 smoke gate 八個 `####` 順序完全一致，無跳級 |

## 檢查結果

### 1. 自洽性 ✅

術語全頁統一：宣示路徑（L140/144/145/149/685）、切片、wire（wire 身分/欄位/記錄/位元組）、接縫（seam）、門面（facade）、閘門（gate）、掛鐘（wall-clock）、單調、種子、煙霧測試（smoke test）、soak（譯註固定不譯）。數字跨節一致：16+backtest=17（L165、L196/215、L594 三處）；九 crate（L167）⊆ 17 清單；signal「部分」採用狀態（L77 表、L548、L590 節）三處一致；導讀邊界清單含「傳輸範圍限制」（L10）與 L519 節名一致。

**（工單重點 4）與 dg/adapters 術語一致**：claim→宣示、slice→切片、wire 保留原文三項與已譯 `developer_guide/adapters.md` 確定性模擬節（L130「未被宣示的能力，在有一個切片證明它們之前，保持在合約之外」＝ dst.md L152 同構句）完全同族；「adapter DST 合約」名稱與錨點兩頁互指一致；接縫/門面/閘門/掛鐘/撮合引擎/對帳均為 glossary 條目（glossary.md L75/101/116/127/164/167）。譯註 L685 對「宣示路徑」淵源的宣稱經查屬實（adapters.md L810「宣示該能力」、L343「宣示的能力」）。

### 2. 矛盾性 ✅

**（工單重點 1）「傳輸範圍限制」宣稱反轉後全鏈一致**：

| 環節 | 位置 | 宣稱 |
| --- | --- | --- |
| 反轉後的新宣稱 | L530 | 模擬傳輸**為受支援的明文路徑供應 Madsim 串流**；原始 socket client、TLS、Redis 與 SQL 保持在那條邊界之外 |
| 傳輸節本文 | L223-245 | 模擬交換的涵蓋面與明確不保證項（交握金鑰、幀遮罩、TLS 記錄、OS TCP 排程…）；「網路測試涵蓋傳輸行為，但不為任何 adapter、產品或通道建立端到端的一致性驗證」 |
| Adapter 合約 | L150 | 跨新程序證明「完整比較位於下游」 |
| runtime 驗證限制 | L601-605 | 「驗證涵蓋接縫（seam）測試與靜態檢查。本 repository 不會跨新程序比較完整的 adapter 執行。」（EN 引文塊與新 EN 逐字同步） |

四個環節構成閉合語義：模擬傳輸存在（供應 Madsim 串流）≠ 端到端驗證存在（上游只做接縫測試＋靜態檢查）；無任何「I/O 完全未模擬」舊語義殘留（殘留掃描 0 命中，含「不受影響」舊句式已不存在——僅存的「不影響」為 L232 環境 HTTP 代理句，係新 EN 原文）。

**（工單重點 2）規則 1-7 範圍列舉互斥完備**：範圍桶「規則 1 至 4 與 6」（17 crate＋ADAPTER_PATHS）／「規則 5」（2 已稽核檔）／「規則 7」（9 crate＋adapter 檔＋websocket/client.rs）——聯集＝{1..7}、兩兩不相交、每條規則恰好落一桶；規則表編號 1-7 連續且 reject 內容與 hook 腳本檔頭註解逐條對應；16+backtest=17 清單與 `IN_SCOPE_CRATES` 逐項相同；規則 7 的九 crate 全部是 17 的子集。與 hook 腳本實作（`GLOBS`/`RULE5_FILES`/`RULE7_CRATES`）三組範圍機械相符。

其餘無矛盾：合約必要條件表（L129-136）與做法/靜態強制/實作備註的規則編號互相印證（LocalSet→規則 4、spawn_blocking→規則 4、AHash→規則 5、TcpStream→規則 6、門面繞過→規則 7）；Turmoil 與 Madsim「分開建置」（L241 編譯錯誤宣稱）與規則 6 turmoil 替換語義相容。

### 3. 順序（對照 EN）✅

章節結構與 EN 完全同序同級（機械比對）：What DST is→Goals→Approach→Determinism contract（+Required conditions/Adapter DST contract）→Static enforcement（+In-scope crates）→Simulated HTTP and WebSocket transport→Network seed soaks（四小節）→Implementation notes（13 個小節）→Scope boundaries（七小節，含 Transport scope limits）→Relationship→Status（五小節，smoke gate 八個 `####` 全同序）→Further reading。ZH 的 導讀/正文/譯註 為 corpus 包裹層，非偏差。無跳級、無編號斷裂。

### 4. 自包含 ✅

檔頭 blob 與當前 EN hash-object 相等（fresh）；對齊 commit 存在。30 個 repo 相對連結全存在（唯一需辨明者：crate 目錄實為 `crates/event_store/` 底線形式，文中引用的是 Cargo 套件名 `nautilus-event-store`，與 Makefile `-p` 名一致，正確）；8 個跨檔錨點全存在；目錄連結（../../README.md）實體為 `ai-analysis/README.md` 且已索引本頁（L45 dst 列）。譯註自帶決策理由（soak 不譯、單調/種子 corpus 先例——「單調遞增」（backtesting/execution-flow.md:126、event_sourcing.md:321）與「單調的 nonce」（adapters.md:1768）經查屬實）。讀者無需額外資訊可理解。

### 5. 內容精準度 ✅

- **（工單重點 3）煙霧測試閘門節全項機械命中**：進入點表（nightly-tests.yml＝check-code-sim > cargo-test-sim；make pre-flight＝check-code-sim > cargo-test-sim > cargo-test-extras）＝ workflow L259/265 與 Makefile pre-flight-steps L503-505；check-code-sim 六套件清單＋`--no-default-features` adapter 腿＝ Makefile L457-458；三組 nextest 表（標準 6 套件/每個已稽核 adapter 僅 `dst::` 整合測試/高精度 common+execution）＝ Makefile L1085/1087/1089 三呼叫逐格相符；`GITHUB_RUN_NUMBER * MADSIM_TEST_NUM` 五連種子＝ workflow L236/263；job 名 `dst smoke (cfg madsim)` 逐字；`QuantityRaw`（u64/u128）與 `PriceRaw`（i64/i128）＝ EN 逐字。
- API/路徑符號逐字：`nautilus_common::live::dst`、`nautilus_network::dst::net`/`dst::time`、`madsim::time::TimeHandle::try_current()`、`TransportBackend::Tungstenite`、`HttpRedirectPolicy` Follow/Reject、兩個釘住測試名、soak 三環境變數與預設、`scripts/soak-network-turmoil.sh` 等全與源碼/EN 相符。
- 規則 reject 模式列舉（`jiff::Zoned::now()`、`Uuid::new_v4()`、`biased;` 前三行、`shift_remove()` 等）與 EN 及 hook 腳本一致。

### 6. Signal/Noise Ratio ✅

High signal 充分：合約表＋必要條件表＋Adapter 合約七列＋逐規則範圍列舉＋seam↔原始碼映射＋例外處置表＋邊界宣稱，皆為可對照源碼驗證的承重內容。5 條 EN blockquote（L31/118/514/569/604）為 zh 側「合約語句保留原文」慣例（receipt 載明），抽驗 L31 與 L604 兩條與當前 EN 逐字同步。無 API 簽名傾倒、無 >5 行範例（僅 2 行 soak 命令）。譯註 6 條皆為決策記錄（術語淵源、DST 歧義警示、上下游頁關係），非流水。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 自洽（新術語括注） | L642 | 「車道」缺（lane）首現括注——receipt 新術語待辦宣稱「首現已括注」但此條未落實；全 corpus 無「車道」先例，單次出現讀者難立即映射 CI lane 概念（term_gate 未攔，因非 glossary B 表詞） |
| 🟢 | 自洽（注記密度） | L239 | 「交握金鑰」無（handshake keys）括注而同句「半關閉（half-close）」有注——同句注記不一致；「交握」裸用有 networking.md 先例（L74/189/190），實際影響僅 receipt 宣稱與檔案狀態的落差 |
| 🟢 | 精準（直譯晦澀） | L616 | 「另一條 `--no-default-features` 腿位於標準精度核心腿內」忠實直譯 EN 同樣晦澀的 "in the standard-precision core leg"；EN 側語義（adapter 腿掛在標準精度核心腿建置下）未展開，可考慮譯註補一句語義說明 |

## 改善建議

1. （🟢）L642 補「車道（lane）」括注——單字修改，同時使 receipt 的「首現已括注」宣稱成立。
2. （🟢，可選）L239 補「交握金鑰（handshake keys）」括注，或接受 networking.md 裸用先例、修正 receipt 待辦清單的括注宣稱，二擇一。
3. （🟢，可選）L616 加譯註：說明 adapter `--no-default-features` 腿在 check-code-sim 中與標準精度核心腿同腿建置（adapter 依賴不帶預設 feature 的核心）。

## 複核聲明

本次為 READ-ONLY 檢查（僅寫入本報告）；未修改目標文檔、未 commit。EN blob 驗證為當前值，若上游 `docs/concepts/dst.md` 後續變動，本報告的新鮮度結論即失效。機械驗證僅覆蓋文檔可靜態核對的宣稱（路徑存在性、清單成員、識別碼、順序）；「三組 nextest 呼叫」與 hook 規則行為的執行期語義未實跑（屬 /doc-health 或 CI 範疇）。
