# DST／madsim 測試入口與機械閘門（ops-5）

> **讀者**：排查「模擬測試沒生效」（測試都在跑但根本沒模擬——**雙開關只設一個，靜默 fallback 回真 tokio**）的人；以及想確認 `make cargo-test-sim`／`make check-code-sim` 閘門實際跑了什麼的人。
> **定位**：callstack-plan ops-5 限縮版——機械閘門排查子場景（[plan](../callstack-plan.md)）；DST 概念／契約／scope 邊界由 [docs/concepts/dst.md](../../../docs/concepts/dst.md) 承載，本鏈不重寫，只給排查鏈。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[.tours/README.md](../../../.tours/README.md) Findings #24（seed 兩層次／雙開關／4 子模組）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `make check-code-sim` | 機械閘門（lint） | clippy `--features simulation` ＋ `RUSTFLAGS=$(SIM_RUSTFLAGS)` 跑五個 SIM_PACKAGES（Makefile:435-440） |
| `make cargo-test-sim` | 機械閘門（測試） | 兩段 feature-coherent nextest：standard precision → `simulation,high-precision`（Makefile:996-1004） |
| `make pre-flight` | 廣域本地驗證 | 順序含 `check-code-sim` → `cargo-test-doc` → `cargo-test-sim`（Makefile:477-479） |
| `.github/workflows/dst.yml` | CI（nightly push＋手動 dispatch） | `make check-code-sim` → `make cargo-test-sim NEXTEST_PROFILE=ci`；seed 窗口由 `GITHUB_RUN_NUMBER × MADSIM_TEST_NUM` 計算 |
| `RUSTFLAGS=--cfg madsim`（`SIM_RUSTFLAGS` 另含 `-Aclippy::drop_non_drop`，Makefile:210） | build cfg 開關 | 與 `--features simulation` **並用才生效**——見下方警語 |
| `MADSIM_TEST_SEED`／`MADSIM_TEST_NUM` | env（madsim runtime seed 層） | 每個 `#[madsim::test]` 以 base seed 起跑、`NUM` 展開連續 seed 視窗；本地重播：`MADSIM_TEST_SEED=<n> MADSIM_TEST_NUM=5 make cargo-test-sim` |
| `NAUTILUS_TURMOIL_SOAK_*` | env（turmoil seed soak 層） | `scripts/soak-network-turmoil.sh` 掃網路重連 seed——**turmoil 是另一顆 feature，不在 sim 閘門內** |

**環境警語（本鏈頭號症狀）**：
- ⚠ **雙開關缺一即靜默 fallback**：`--features simulation`（引入 madsim 依賴）與 `RUSTFLAGS=--cfg madsim`（啟動 cfg 替換）**必須同時設**。只設 `--features simulation` 直接跑 `cargo nextest run`／`cargo test`——測試照樣編譯照樣跑，但所有 cfg(all(...)) 分支走 `not` 枝＝真 tokio，**無錯誤無警告**。
- ⚠ **繞過 make target 就沒有 RUSTFLAGS**：`RUSTFLAGS` 是 target 內 `export`（Makefile:436/:998），只在該 recipe 生效；shell 直接呼 cargo 不會帶到。「測試都在跑但根本沒模擬」最常見的入口就是這裡。
- ⚠ **pinning 測試會跟著靜默消失**：釘樁測試本身掛 `#[cfg(all(feature = "simulation", madsim))]`（dst.rs:315／time.rs:880）——缺 cfg 時它們**不編譯進 binary**，nextest 少跑幾個測試不會報錯。偵測法：`RUSTFLAGS=--cfg madsim cargo nextest list --features simulation -E 'test(~virtual_time)'` 對照開關前後的測試清單（`~` 是顯式 contains 匹配，非否定）。
- ⚠ **madsim seed 與 event_store seed 是兩層、無自動橋接**：`MADSIM_TEST_SEED` 只控制 madsim scheduler；`RunIdentity.seed` 是 event_store 持久化宣告欄位（見場景 4）。

## 2. 主 call stack

### 場景 1：madsim facade cfg 替換機制（Layer 1——runtime shim 鏈與 signal 枝）

替換面＝`nautilus_common::live::dst` 四個子模組（`time`:62／`task`:78／`runtime`:90／`signal`:152）；`sync`/`io`/`fs`/`net`/`select!` 不換。下樹為 runtime 子模組的 Builder 假鏈（fluent 串接序）＋ signal 家族成員。

```
new_multi_thread() crates/common/src/live/dst.rs:111  # runtime shim 鏈起點：multi_thread 宣告被接受但與 new_current_thread 等價
├── worker_threads() crates/common/src/live/dst.rs:116  # no-op：回 &mut self——執行緒數被靜默丟棄
├── enable_all() crates/common/src/live/dst.rs:126  # no-op：madsim 單執行緒 scheduler 無獨立 IO/time driver
└── build() crates/common/src/live/dst.rs:133  # 終點：任何 Builder 組合都產 madsim::runtime::Runtime（deterministic scheduler）
terminate() crates/common/src/live/dst.rs:176  # signal sim 枝：std::future::pending 永不完成——SIGTERM 分支在 sim 內只能靠 Handle::send_ctrl_c／stop handle 觸發
```

### 場景 2：雙開關靜默 fallback 的確切分岔點（wall-clock seam 三態分流＋偵測幀）

分岔有**兩層**：外層 `cfg(all(feature = "simulation", madsim))`（缺任一開關→直接 `SystemTime::now()`）；內層 `TimeHandle::try_current()`（雙開但 runtime 外——如 plain `#[rstest]`——也落 `SystemTime::now()`）。只有「雙開＋runtime 內」才吃虛擬時鐘。

```
test_dst_wall_clock_advances_with_virtual_time() crates/common/src/live/dst.rs:317  # 偵測幀：虛擬睡 60s 後 wall-clock 必須前進 60s——cfg 分岔壞掉時 elapsed≈0 必炸
└── nanos_since_unix_epoch() crates/core/src/time.rs:134  # seam u64 nanos 版（LiveClock／kernel 時間戳消費端）
    └── duration_since_unix_epoch() crates/core/src/time.rs:84  # seam 公開入口；pre-epoch 系統時間走 expect panic
        └── wall_clock_now() crates/core/src/time.rs:108  # 分岔核心：cfg(all) 內 TimeHandle::try_current 分流；其餘一切情況 SystemTime::now()
```

### 場景 3：機械閘門欽點的測試入口（SIM_FILTERSET 針對性選擇）

`cargo-test-sim` 的 filterset（Makefile:205-208）：common／network／execution 三 crate **全量**；live 只點名 `test_startup_reconciliation_times_out_waiting_for_mass_status`；core 只選名字含 `virtual_time` 的 seam 釘樁。

```
test_startup_reconciliation_times_out_waiting_for_mass_status() crates/live/tests/integration/node.rs:3961  # filterset 點名的 live 回歸：reconciliation 逾時走虛擬時鐘才能秒級完成（真 timer 會拖 timeout_reconciliation=50ms 的實際等待）
├── live_node_with_startup_mass_status_client() crates/live/tests/integration/node.rs:785  # 受測 node 組裝（StartupMassStatusBehavior::Pending 注入永不回應的 mass status client）
└── run() crates/live/src/node/mod.rs:912  # LiveNode::run 主 loop——dst::time/signal 最大消費端（select! biased；signal 分支取自 dst::signal）
test_wall_clock_advances_with_virtual_time() crates/core/src/time.rs:882  # filterset 點名的 core seam 釘樁（test(~virtual_time) contains 匹配唯一命中）
```

### 場景 4：seed 兩層次（madsim runtime env seed vs event_store RunIdentity.seed 持久化）

第一層 seed（`MADSIM_TEST_SEED`→madsim scheduler）在 madsim crate 內，repo 無錨點；第二層是 event_store 把 `RunIdentity.seed` 複製進 `RunManifest` 落盤。下樹為釘樁測試驅動的完整持久化鏈。

```
capture_madsim_memory_lifecycle_summary() crates/event_store/src/kernel.rs:1934  # 兩層 seed 接軌釘樁：手動注入 identity.seed=Some(seed)→開 run→斷言 manifest.seed 落盤
├── boot_with_options() crates/event_store/src/kernel.rs:500  # EventStoreLifecycle boot：先 recover_predecessors 掃 crashed predecessor
└── open_run_with_options() crates/event_store/src/kernel.rs:943  # 開 run 主體：backend opener＋encoder registry 解析→建 manifest→開 session（生產入口 EventStoreLifecycle::open() :544 → 此函式）
    └── build_manifest() crates/event_store/src/kernel.rs:1103  # RunIdentity.seed→RunManifest.seed 複製點（run 開啟時持久化）
        ├── RunIdentity crates/system/src/event_store.rs:153  # seed: Option<u64> 欄位定義——「seeded mode」宣告處（讀自 config）
        └── RunManifest crates/event_store/src/manifest.rs:43  # seed 隨 manifest 落盤——seal 後供 replay／下游對照
```

## 3. 分層敘事

- **閘門層（Makefile／CI）**：`cargo-test-sim` 兩段 nextest 共用 `SIM_RUSTFLAGS` export（Makefile:998）與 `check-nextest-installed` 前置（Makefile:735-740）；第一段 `SIM_PACKAGES`＋`simulation`，第二段 `-p nautilus-common -p nautilus-execution`＋`simulation,high-precision`——seam-routed `QuantityRaw`/`PriceRaw` 在 u64／u128 兩種定點寬度各跑一輪。`FAIL_FAST_FLAG` 預設 `--no-fail-fast`（Makefile:157-162）。dst.yml 上 `MADSIM_TEST_NUM=5`，每 nightly 的 base seed＝`GITHUB_RUN_NUMBER × 5`——跨 run seed 視窗不重疊，失敗可本地重播。
- **facade 層**：DST 路徑的 `time`/`task`/`runtime`/`signal` 一律從 `nautilus_common::live::dst` import（production call site 直呼 `tokio::{time,task,runtime,signal}` 會被 pre-commit hook `check_dst_conventions.sh` Rule 7 擋下——僅 9 個 madsim build path crate 適用）。`nautilus-network` 在依賴圖更底層、不能 import common，故有 crate-local 的 `dst::time` 複本（crates/network/src/dst.rs:33）。**process-wide runtime 例外**：`get_runtime()`（crates/common/src/live/runtime.rs:122）與其 `initialize_runtime()`（:72）直接 import 真 tokio——rule 7 allowlist 明列「process-wide real Tokio runtime」；sim 測試跑在 `#[madsim::test]` 自帶 runtime 內，不經此路。
- **seam 層（Layer 2）**：wall-clock 三態分流見場景 2。RNG 同款雙層分流：`UUID4::new_bytes()`（crates/core/src/uuid.rs:67）與 fill model 的 `default_std_rng()`（crates/execution/src/models/fill.rs:228）都先 `Handle::try_current()` 判斷是否在 madsim runtime 內——在內吃 `madsim::rand::thread_rng()`（seeded bytes），在外落 `rand::rng()`（host RNG，標 `// dst-ok`）。plain `#[rstest]` 在 runtime 外吃 fallback 是**設計而非 bug**（dst.md「Common tests」段）。
- **測試雙跑層**：retry 模組用 cfg 切換測試屬性（非 sim＝`#[tokio::test(start_paused = true)]`／sim＝`#[madsim::test]`），顯式推進虛擬時鐘走 cfg-gated `advance_clock()`（crates/network/src/retry.rs:591 sim 枝＝`madsim::time::advance`；:597 非 sim 枝＝`tokio::time::advance`）——同一測試身體覆蓋兩種 runtime。
- **seed 層**：`RunIdentity.seed` 的**唯一生產複製點**是 `build_manifest()`（kernel.rs:1125 `seed: config.identity.seed`）；目前**沒有任何生產 wiring 從 `MADSIM_TEST_SEED` 或其他來源注入 identity.seed**——除 kernel.rs:1943 測試手動注入外，manifest.seed 恆為 `None`。「seed 已隨 run 持久化」的宣稱前先查注入點。
- **偵測層（排查決斷樹）**：懷疑「沒模擬」時按序——① 比對 `cargo nextest list` 在雙開關前後的測試清單（cfg-gated 釘樁測試出現與否）；② 檢查 shell 是否真的帶 `RUSTFLAGS=--cfg madsim`（`make` target 內 export 不外洩）；③ 跑虛擬時間推進斷言（場景 2／3 的釘樁測試）——真 tokio 的 OS jitter 會撞破 sub-ms 上界；④ `cargo tree -e features -i madsim` 確認 `simulation` feature 有傳到位。

## 4. 資料轉換邊界（seed 流動）

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| `MADSIM_TEST_SEED`／`MADSIM_TEST_NUM` env → madsim runtime | env 十進位字串→每個 `#[madsim::test]` 的 scheduler 初始 seed；NUM 展開連續 seed 視窗 | madsim crate 本身（repo 外）；CI 側計算見 .github/workflows/dst.yml:72 |
| `GITHUB_RUN_NUMBER × MADSIM_TEST_NUM` → base seed | CI run 號→不重疊 seed 窗口（nightly 探索用） | .github/workflows/dst.yml:72 |
| `RunIdentity.seed` → `RunManifest.seed` | `Option<u64>` 原樣複製（記憶體 config→落盤 manifest） | crates/event_store/src/kernel.rs:1125 |
| manifest 落盤 → 斷言 round-trip | `manifest.seed == Some(seed)`（注入什麼落什麼） | crates/event_store/src/kernel.rs:1984 |
| madsim seed → `RunIdentity.seed` | **無自動橋接**——identity.seed 由 caller 注入；現僅測試（kernel.rs:1943） | — |

## 5. 不變量與陷阱

- 🟡 **雙開關靜默 fallback**（dst.rs 模組文檔 :26-28 自述「Without both, all paths route to real tokio」）：`simulation` feature 與 `RUSTFLAGS=--cfg madsim` 只設一個＝無錯誤、無警告、測試照跑。唯一防線是「cfg-gated 釘樁測試的存在性」本身——而它消失時 nextest 不會告訴你。
- 🟡 **seed 兩層無橋接**：madsim scheduler seed（env 控制、每 CI run 變動）與 `RunIdentity.seed`（持久化宣告欄位）語意不同且互不自動同步；生產 manifest.seed 恆 `None`（唯一注入在 kernel.rs:1943 測試）。下游若靠 manifest.seed 做 same-seed 對照，目前拿不到資料。
- 🟡 **terminate() 在 sim 下永不完成**（dst.rs:176 `std::future::pending`）：LiveNode 的 SIGTERM 分支在 sim 內測不到自然觸發；adapter binary 仍直呼 `tokio::signal::ctrl_c`（dst.md 明列 out of scope）。signal adoption 是四子模組中唯一 Partial。
- 🟡 **`RUSTFLAGS` 是 build 指紋不是 runtime 旗標**：改動會觸發重編（指紋變更），但「以為設了實際沒設」（未 export／繞過 make target）完全靜默——與上第一條疊加即頭號症狀。
- 🟢 **偵測點內建且雙保險**：common 與 core 各有一顆 `wall_clock_advances_with_virtual_time` 釘樁（虛擬睡 60s→wall-clock 必須前進 60s；fallback 時 elapsed≈0 必炸），且 core 這顆被 filterset 欽點必跑——雙開齊全時 cfg 分岔回歸會被閘門抓住。
- 🟢 **編譯期 surface probe**（dst.rs:199 `mod surface`）：re-export 面（名稱＋非泛型自由函式簽名）在 plain `cargo build` 即驗證——tokio／madsim 兩路 surface 漂移在 upstream 升級時第一時間炸，不需等到測試。
- 🟢 **兩段 feature-coherent nextest**：每段內 feature 只 resolve 一次、u64／u128 定點寬度都覆蓋——避免 feature 組合在同一次 invocation 內不一致。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| facade | `dst::time`／`dst::task`／`dst::runtime`／`dst::signal`（四子模組） | crates/common/src/live/dst.rs:62／:78／:90／:152 |
| facade | `new_multi_thread()`／`worker_threads()`／`enable_all()`／`build()` | crates/common/src/live/dst.rs:111／:116／:126／:133 |
| facade | `terminate()`（sim pending 枝／真 SIGTERM 枝） | crates/common/src/live/dst.rs:176／:164 |
| facade | `surface`（編譯期 re-export probe） | crates/common/src/live/dst.rs:199 |
| network seam | `dst::time`（network-local 複本） | crates/network/src/dst.rs:33 |
| network seam | `net`（turmoil transport swap：`tokio::net`↔`turmoil::net`） | crates/network/src/net.rs:35 |
| wall-clock seam | `duration_since_unix_epoch()`／`wall_clock_now()`／`nanos_since_unix_epoch()` | crates/core/src/time.rs:84／:108／:134 |
| RNG seam | `UUID4::new_bytes()`／`default_std_rng()` | crates/core/src/uuid.rs:67／crates/execution/src/models/fill.rs:228 |
| 真 runtime | `get_runtime()`／`initialize_runtime()` | crates/common/src/live/runtime.rs:122／:72 |
| 消費端 | `LiveNode::run()`（signal 消費在主 loop select!） | crates/live/src/node/mod.rs:912／:1356 |
| 釘樁測試 | `test_dst_wall_clock_advances_with_virtual_time()`／`test_wall_clock_advances_with_virtual_time()` | crates/common/src/live/dst.rs:317／crates/core/src/time.rs:882 |
| 釘樁測試 | `test_startup_reconciliation_times_out_waiting_for_mass_status()` | crates/live/tests/integration/node.rs:3961 |
| 釘樁測試 | `test_dst_sleep_uses_virtual_time()`（network 偵測） | crates/network/src/dst.rs:52 |
| 雙跑機制 | `advance_clock()`（sim／非 sim 枝） | crates/network/src/retry.rs:591／:597 |
| seed 持久化 | `RunIdentity`／`RunManifest`／`build_manifest()` | crates/system/src/event_store.rs:153／crates/event_store/src/manifest.rs:43／crates/event_store/src/kernel.rs:1103 |
| seed 持久化 | `boot_with_options()`／`open()`／`open_run_with_options()` | crates/event_store/src/kernel.rs:500／:544／:943 |
| Cargo feature | `simulation` 定義（madsim 依賴入口） | crates/common/Cargo.toml:42／crates/core/Cargo.toml:25／crates/network/Cargo.toml:27 |
| 靜態執法 | `check_dst_conventions.sh`（Rule 1-7；Rule 7 管 madsim build path） | .pre-commit-hooks/check_dst_conventions.sh |
