# nautilus CLI 營運入口（ops-4）

> **讀者**：用 `nautilus` binary 做 DB／blockchain 維運、或排查「CLI 起不來／子命令失蹤／連線失敗」的人。
> **定位**：callstack-plan ops-4——docs 與 tour corpus 均零覆蓋的營運入口（[plan](../callstack-plan.md)）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)（cli＝旁支獨立 binary）、concepts 無對應章節（本鏈即唯一文檔）。

## 1. 入口總表

| 入口 | 形態 | 觸發 |
|---|---|---|
| `cargo run -p nautilus-cli --bin nautilus -- <cmd>` | 開發直跑 | 唯一 binary `nautilus`（crates/cli Cargo.toml `[[bin]]`） |
| `nautilus database init --host ... --database ...` | 營運 | Postgres schema／角色初始化 |
| `nautilus database drop --host ...` | 營運（危險） | 刪 roles／privileges／全部資料，無 confirm 旗標 |
| `nautilus blockchain sync-blocks --chain ethereum ...` | 維運（需 feature） | 區塊同步進 Postgres cache |
| `nautilus blockchain sync-dex --chain ... --dex UniswapV3 ...` | 維運（需 feature） | DEX pool 發現與同步 |

**環境警語**：
- ⚠ `blockchain` 子命令整組掛 `#[cfg(feature = "defi")]`（crates/cli/src/opt.rs:30）——**預設 build 不含此 feature 時子命令從 help 靜默消失**，不是壞了。
- ⚠ Postgres 五參數（`--host/--port/--username/--password/--database`）全 Option——缺項走 infra 層 default／env 解析。
- ⚠ sync-dex 的 RPC URL 三級 fallback：`--rpc-url` → `INFURA_API_KEY` → `RPC_HTTP_URL` env；三者皆缺是 **panic!** 不是錯誤返回（見 §6）。

## 2. 主 call stack

### 場景 1：CLI 啟動與命令分派

```
main crates/cli/src/bin/cli.rs:29  # tokio main attribute；dotenv → ensure_logging_initialized → clap
└── run crates/cli/src/lib.rs:81  # NautilusCli → Commands 分派（Database／Blockchain）
```

### 場景 2：database 營運（init／drop）

```
run_database_command crates/cli/src/database/postgres.rs:34  # Init／Drop 兩枝分派
├── get_postgres_connect_options crates/infrastructure/src/sql/pg.rs:149  # 五參數→PgConnectOptions（log 走 masked）
├── connect_pg crates/infrastructure/src/sql/pg.rs:184  # 建 PgPool 連線
├── init_postgres crates/infrastructure/src/sql/pg.rs:223  # 建 schema／角色／權限
└── drop_postgres crates/infrastructure/src/sql/pg.rs:579  # 刪除 roles／privileges／資料（不可逆）
```

### 場景 3：blockchain sync-dex（pool 發現與同步）

```
run_blockchain_command crates/cli/src/blockchain/mod.rs:38  # blockchain 四子命令分派
└── run_sync_dex crates/cli/src/blockchain/sync.rs:30  # 鏈／DEX 名驗證＋RPC fallback 鏈＋pool 同步編排
    ├── BlockchainDataClientCore::new crates/adapters/blockchain/src/data/core.rs:169  # 共用 blockchain client（與 live adapter 同顆）
    ├── initialize_cache_database crates/adapters/blockchain/src/data/core.rs:229  # Postgres cache DB 就緒
    ├── initialize_chain crates/adapters/blockchain/src/cache/mod.rs:224  # chain 層 cache 初始化
    ├── register_dex_exchange crates/adapters/blockchain/src/data/core.rs:1371  # 註冊 DEX exchange
    └── sync_exchange_pools crates/adapters/blockchain/src/data/core.rs:1336  # PoolCreated log 掃描→pool 全量同步
```

### 場景 4：blockchain sync-blocks（區塊骨幹同步）

```
run_sync_blocks crates/cli/src/blockchain/sync.rs:126  # 區塊同步入口（from 預設 0；不需 RPC http url）
└── sync_blocks_checked crates/adapters/blockchain/src/data/core.rs:315  # hypersync 抓塊→cache 寫入（範圍檢查版）
```

### 場景 5：pool 分析（analyze）

```
run_analyze_pool crates/cli/src/blockchain/analyze.rs:44  # 單池分析入口（checkpoint／bootstrap 決策）
└── analyze_pool_with_client crates/adapters/blockchain/src/analyze.rs:244  # 分析主體（swap storage→snapshot）
```

（`run_analyze_pools` analyze.rs:111 是多池批次變體——同參數面加 `--address` 重複與 `--addresses-file`、concurrency 預設 4。）

## 3. 分層敘事

- **啟動層**：`main` 先 `dotenvy::dotenv().ok()`（.env 有就吃、沒有不報錯）再 `ensure_logging_initialized()`——log 沒出來時先查這兩行的順序。clap 由 `NautilusCli`（opt.rs:21）derive；`cli_command()`（lib.rs:69）在 defi feature 下額外注入 DEX 註冊表產生的 `after_long_help`（help.rs 的 `augment_blockchain_help`）。
- **database 層**：init 與 drop 共用連線建立路徑（連線字串 log 一律 masked——密碼不落地）。錯誤全走 anyhow（連線失敗／schema 失敗→`main` 接住→`ExitCode::FAILURE`）。
- **blockchain 層**：鏈名與 DEX 名是 case-insensitive 字串→enum 轉換，失敗時 anyhow 訊息**附支援清單**（sync.rs:41-48）。`BlockchainDataClientCore` 是與 live trading adapter **同一顆 core**（crates/adapters/blockchain）——CLI 維運路徑的行為與 live 資料路徑同源，改 core 兩邊都受影響。
- **錯誤路徑**：invalid chain／DEX／未註冊→bail（可讀訊息）；**RPC 三級 fallback 皆缺→panic!**（見 §6）；Postgres 不可達→connect_pg anyhow 錯誤。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| CLI 字串→Chain enum | case-insensitive 名稱解析，失敗附錯誤 | crates/cli/src/blockchain/sync.rs:38 |
| CLI 字串→DexType | case-insensitive＋支援清單錯誤訊息 | crates/cli/src/blockchain/sync.rs:41 |
| block 編號 | clap 直解 u64（from 預設 0、to 預設鏈頭） | crates/cli/src/blockchain/sync.rs:135 |
| 五參數→PgConnectOptions | Option 欄位群→連線選項；**log 輸出前 masked** | crates/infrastructure/src/sql/pg.rs:149 |
| RPC URL→masked log | 最後路徑段視為 API key 上 mask | crates/cli/src/blockchain/sync.rs:85 |

## 5. 不變量與陷阱

- 🟡 **RPC 缺失走 `panic!` 非 anyhow**（sync.rs:77-82）：`main` 的 `ExitCode::FAILURE` 錯誤路徑接不到——進程直接 abort，無 graceful log。與同函式內其他 bail 路徑風格不一致（錯誤處理混用）。
- 🟡 **defi feature 靜默縮減**（opt.rs:30-31）：`blockchain` 的 clap enum variant 掛 `#[cfg(feature="defi")]`——feature 關時子命令**從 help 消失**，使用者看到的是「沒有這個指令」而非「需要 feature」。對照 system 層的 fail-loud 慣例（純 Rust build 遇 controller config 直接 bail），CLI 這裡是靜默縮減。
- 🟡 **drop 無 confirm**：`database drop` 直接刪 roles／privileges／全部資料（opt.rs:71 doc 明言）——CLI 慣例上危險操作應有 `--yes` 旗標；目前一次命中即刪。
- 🟢 **零池靜默的防護**（sync.rs:50-64）：DEX 無 PoolCreated parser 時**連線前**即 bail（註解明言「would otherwise find zero pools silently」）——fail-fast 防靜默空結果的設計典範。
- 🟢 init/drop 共用連線路徑且 log 全 masked——密碼不進 log。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| cli 入口 | `main` | crates/cli/src/bin/cli.rs:29 |
| cli 入口 | `run`／`cli_command` | crates/cli/src/lib.rs:81／:69 |
| cli 選項 | `NautilusCli`／`Commands`／`DatabaseCommand`／`BlockchainCommand` | crates/cli/src/opt.rs:21／:28／:68／:88 |
| database | `run_database_command` | crates/cli/src/database/postgres.rs:34 |
| blockchain | `run_blockchain_command` | crates/cli/src/blockchain/mod.rs:38 |
| blockchain | `run_sync_dex`／`run_sync_blocks` | crates/cli/src/blockchain/sync.rs:30／:126 |
| blockchain | `run_analyze_pool`／`run_analyze_pools`／`analyze_pool_with_client` | crates/cli/src/blockchain/analyze.rs:44／:111／:244 |
| infra | `get_postgres_connect_options`／`connect_pg`／`init_postgres`／`drop_postgres` | crates/infrastructure/src/sql/pg.rs:149／:184／:223／:579 |
| adapter core | `BlockchainDataClientCore::new`／`initialize_cache_database`／`sync_blocks_checked`／`sync_exchange_pools`／`register_dex_exchange` | crates/adapters/blockchain/src/data/core.rs:169／:229／:315／:1336／:1371 |
| adapter cache | `initialize_chain` | crates/adapters/blockchain/src/cache/mod.rs:224 |
