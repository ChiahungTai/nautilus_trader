# consistency 六維單檔檢查：concepts/rust.md

- ZH 頁：`ai-analysis/docs-zh/concepts/rust.md`（全文完整讀取 517 行，非僅 diff）
- EN 對照：`docs/concepts/rust.md`（500 行）
- 對齊基準：檔頭 `55c0e82053`（v2.0.0rc7，"Release Rust crates 0.66.0 and Python package 2.0.0rc7"）／EN blob `f9f2b891ac528f6b84dc3fde9f1dd7eb0a6dc22b`——兩者機驗屬實且新鮮（見證據 1、2）
- 檢查日期：2026-10-17 · 依 receipt `receipts/rust-concepts.md`（W2a 尾批 A：C 類 11 節／B 2／A 4／A＋B 混合 1／無 diff 5＋zh 專屬 2）

## 總評

**9.5 / 10 — Gate PASS（0 🔴 / 1 🟡 / 2 🟢）**

工作單四個重點全部機械覆核通過：

1. **三→兩路徑重構後三表一致**：能力矩陣（19 列）Rust/Python 兩欄與 EN 逐列 identical；Adapters 表（18 列）與 Live trading 範例表（18 列）名稱、順序 identical（36/36）；全頁「三條路徑」殘留 0 hit。矩陣 Controller 列（`-`/✓）與其配套 :::note（runtime 以 Rust 實作、註冊路徑 Python-only）與導讀／譯註的「兩條路徑」框架四方一致。
2. **版本與 feature 殘留**：`rg -i 'bitmex|0\.61|stubs'` → exit 1（0 hit）；全頁 0.6x 版本僅 `0.65`×8（crates.io 區 5＋live 區 2＋譯註 1）；`test-support` 全頁 5 處（兩 toml 區＋git 區＋feature 表）無任何 `stubs` 變體。
3. **新「快取與時鐘存取」節（L254-264）語彙**：與 `developer_guide/rust.md` 及 glossary 逐詞一致——借用（不括注，dg 同形）、門面（facade）（glossary L103）、快取（glossary L359：泛指譯快取、`Cache` 型別保留——本頁泛指與型別兩種用法均符合）、回呼（callback）（glossary L67）、`anyhow::Result`（dg L271）、panic（dg L287 起）、`try_*`（dg L371-375）；dg 的 `OrderLookupError`／`try_order_ref()` 是 Cache 存取器另一 API 面，與本節門面 `try_*` 的 `Access` 變體互補不矛盾。
4. **BitMEX 孤兒引用**：0 hit（含 Adapters 表與 Live trading 表，兩表均無該列且無內文提及）。

唯一 🟡 為 L505-506 重複括註（HEAD 既有、非本次 W2a 引入——同型「（order）（order）」已在本次收斂，此處漏網），一行之刪可修。

## 六維小節

### 1. 自洽性（10/10）

- **三表一致（工作單重點 1）機械通過**：能力矩陣 19 列 Rust/Python 欄 `identical=True`；Adapters 18 列＝Live trading 範例表 18 列（名稱＋順序全對）；對比腳本產出的 DIFF 全落在兩表之後的非 adapter 表譯名表頭（巨集（macro）／撰寫路徑／原生方法等，屬預期翻譯差異）。
- 兩路徑框架全頁一致：導讀「兩條實作路徑（純 Rust、Python on Rust）」＝L25「兩條路徑」＝選擇路徑兩 bullet＝譯註註 1/註 2「兩條路徑」；「三條」殘留 0 hit。
- TWAP：矩陣列（TWAP/TWAP）＝譯註註 2「兩條路徑目前皆僅內建 TWAP」一致。
- `add_builtin_strategy`「不是一級擴充路徑」聲明（L392）＝譯註註 3＝`add_builtin_actor` 同規則句（L422）一致。
- 譯名：委託（order）／門面（facade）／回呼（callback）／處理器（handler）／撮合引擎（matching engine）／資料目錄（data catalog）／執行演算法（execution algorithm）／功能旗標（feature flag）／即時交易（live trading）／回測（backtesting）全頁統一且逐一對上 glossary；`帳戶` 無括注＝glossary L365（`| account | 帳戶 |`）同形，非不一致。

### 2. 矛盾性（10/10）

- 「快取與時鐘存取」節（`try_*`→`Access` 變體／`get()` 走 `anyhow::Result`／不可失敗存取器 panic）與 `DataActorNative` 小節（`try_cache_ref()`/`try_clock_mut()`→`ComponentAccessError::ReadConflict`/`WriteConflict`/`NotRegistered`）為不同 API 面之互補描述，語義無衝突；兩節對「衝突不延後回呼（callback）、不改遞送順序」與重入診斷連結的指向一致。
- MSRV：文檔 **1.99.0**（L127、譯註註 4）＝repo `Cargo.toml:54` `rust-version = "1.99.0"`，無矛盾。
- 譯註註 4「版本號會隨版本演進」的浮動宣告與對齊 commit 為 crates 0.66.0 release 而文檔範例寫 0.65 的落差相容（文檔忠實跟隨 EN；EN blob 已機驗）。

### 3. 順序（10/10）

- 章節順序鏡像 EN：系統實作（能力矩陣→Adapters→選擇路徑）→專案設定（功能旗標（feature flag）→記憶體配置器（memory allocator））→Actors（處理器（handler）方法）→Strategies（委託（order）管理→快取與時鐘存取→核心接線巨集（macro）→原生 trait→`DataActorNative`/`StrategyNative`/`ExecutionAlgorithmNative` 方法→執行 Rust 元件（純 Rust→從 Python 使用內建範例））→回測（`BacktestEngine`→`BacktestNode`）→即時交易（live trading）→相關指南——全部同相對順序。
- ZH 僅插入 corpus 慣例 scaffolding：頂部 導讀、`## 正文` 包裹、尾部 譯註——與 sibling（`developer_guide/rust.md`、`concepts/architecture.md`）同構。
- 標題層級無跳級；EN 結構怪癖（`####` native-method 三小節直接掛 `### 原生 trait` 下）忠實保留。

### 4. 自包含（10/10）

- **16 個本地引用路徑全部存在**：`docs/concepts/python.md`、4 個 how_to、`docs/developer_guide/rust.md`、`docs/concepts/architecture.md`、`docs/developer_guide/callback_dispatch.md`、`MIGRATION_V2.md`、`crates/trading/src/examples/actors/imbalance`、`.../strategies/ema_cross`、`.../strategies/grid_mm`、`crates/backtest/examples/engine_ema_cross.rs`、`.../node_ema_cross.rs`、`ai-analysis/glossary.md`、`ai-analysis/README.md`；另 `crates/live` 與 `crates/adapters/okx`（live toml 範例所指）存在。
- **2 個錨點連結解析**：`architecture.md#memory-allocation` → `### Memory allocation`（:731）；`callback_dispatch.md#reentrancy-and-dispatch-diagnostics` → `## Reentrancy and dispatch diagnostics`（:539）。
- 檔頭 EN blob 宣稱＝`git hash-object` 實算；對齊 commit `55c0e82053` 存在且 EN 自該 commit 起零 diff（新鮮）。

### 5. 精準（9/10）

- **9 個 fenced code block 全部 byte-identical**（toml×4：crates.io 相依／live crate／git 相依／mimalloc；rust×2：allocator 註冊／純 Rust 範例；python×1：`GridMarketMakerConfig`；bash×2：cargo run 指令）——版本 `0.65`、`test-support`、`examples`、git URL、MSRV `1.99.0` 全逐字。
- 技術名 spot check 逐字：`DataActorCore`/`StrategyCore`/`ExecutionAlgorithmCore`、`nautilus_actor!`/`nautilus_strategy!`/`nautilus_execution_algorithm!`、`RefMut<'_, dyn Clock>`、`Rc<RefCell<Cache>>`、`ComponentAccessError::ReadConflict/WriteConflict/NotRegistered`、handler 表 15 列方法名＋資料型別、`OrderApi` 13 個方法、內建配置兩表（6 strategy＋2 actor）皆 verbatim。
- **🟡-1（本檔唯一實質缺失）**：L505-506「回測（backtesting）概念與撮合引擎（matching engine）／（matching engine）行為」——`（matching engine）` 跨行重複兩次；EN 僅 "matching engine behavior" 一次。HEAD 既有（非 W2a 引入；同型「（order）（order）」已於本次 W2a 收斂，此處漏網）。
- **🟢-2**：L44 能力矩陣 `撮合引擎（matching engine）` 列 pipe 間距與鄰列不一致（`✓  ` 雙空格）；Markdown 渲染無影響，純源碼整潔。

### 6. S-N（9/10）

- 517 對 500 行差額可歸因於有功能的 ZH-only 增量：導讀（定位＋與 how_to/dg 分工）、譯註 4 條（兩路徑框架＋MIGRATION_V2 指引／TWAP 範圍／builtin-only 規則／MSRV 與版本浮動警示——各自承載獨立事實且全數查證屬實）、5 個 EN 關鍵句引文（L16-17/L150/L281/L315-316/L394-395）。
- EN echo blockquote 為 corpus 既定慣例（sibling `developer_guide/rust.md` 6 處、`concepts/architecture.md` 2 處同形），非本頁雜訊。
- admonition（warning/note/tip）數量與位置與 EN 一一對應；無重複正文內容的贅段。重複括註造成的字面冗餘已計入 🟡-1（精準維）。

## 證據（命令＋exit code＋計數）

1. `git hash-object docs/concepts/rust.md` → `f9f2b891ac528f6b84dc3fde9f1dd7eb0a6dc22b`（＝檔頭宣稱）。
2. `git diff --stat 55c0e82053 HEAD -- docs/concepts/rust.md` → 空（exit 0；EN 對齊基準新鮮）；`git cat-file -t 55c0e82053` → commit。
3. `rg -n -i 'bitmex|0\.61|stubs' ai-analysis/docs-zh/concepts/rust.md` → exit 1（0 hit）。全頁 `0.6\d` 掃描＝`0.65`×8、無其他版本號。
4. `rg -n '三條|三個路徑|三條路徑|三路徑' <同檔>` → exit 1（0 hit）。
5. 三表機械對比腳本：能力矩陣 19 列 Rust/Python 欄 `identical=True`；Adapters＋Live trading 36 列名稱順序 identical；DIFF 僅出現於兩表後之譯名表頭（預期）。
6. Code block 機械 diff：9/9 `identical=True`（lang 與內容逐 byte）。
7. 引用路徑存在性迴圈：16/16 OK、0 MISS。
8. 錨點：`rg '^#+ '` 對到 `### Memory allocation`（architecture.md:731）與 `## Reentrancy and dispatch diagnostics`（callback_dispatch.md:539）。
9. `rg -n 'rust-version' Cargo.toml` → :54 `rust-version = "1.99.0"`（＝文檔 L127）。
10. 重複括註掃描（合併換行後 regex）：working tree 1 hit＝`（matching engine）（matching engine）`（L505-506）；HEAD 版本 2 hit＝`order`＋`matching engine`——order 型已由本次 W2a 收斂（receipt §1 Order management 行），matching engine 為 HEAD 既有。
11. dg 語彙對照：`rg '借用|try_|Access|anyhow|panic|回呼|存取器|時鐘|快取門面|ComponentAccessError'` 於 `ai-analysis/docs-zh/developer_guide/rust.md` 命中清單與本頁「快取與時鐘存取」節逐詞相容（明細見總評重點 3）；glossary 命中：facade:103／callback:67／data catalog:76／feature flag:101／matching engine:118／live trading:120／execution algorithm:277／account:365／borrow:376／cache:359。
12. EN echo 慣例：`rg -c '^> [A-Z]'` → `developer_guide/rust.md`:6、`concepts/architecture.md`:2、本頁 5——corpus 慣例確立。

## 建議

1. **🟡-1 修法（L505-506）**：刪除跨行重複的第二個括註——「…概念與撮合引擎（matching engine）／（matching engine）行為」→「…概念與撮合引擎（matching engine）行為」（合併為一行或保留換行刪 `（matching engine）` 六字）。一行之刪，建議隨本次 W2a working tree 一併修。
2. **🟢-1（corpus 層級，非本頁必改）**：glossary 補錄 `indicator → 指標`（或本頁矩陣補括註），使矩陣內譯名括註策略全列有據。
3. **🟢-2（可選）**：L44 pipe 間距整理；渲染無影響，非必改。
