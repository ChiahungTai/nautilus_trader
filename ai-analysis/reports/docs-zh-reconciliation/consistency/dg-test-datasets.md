# Consistency 六維單檔檢查：developer_guide/test_datasets.md

- ZH 頁：`ai-analysis/docs-zh/developer_guide/test_datasets.md`（全文 315 行完整讀取，非僅 diff）
- EN 對照：`docs/developer_guide/test_datasets.md`（341 行）
- 對齊基準：檔頭 `55c0e82053` · EN blob `55fcc8d26a4d52aee54f4a0c7c49253f1fc99b72`（`git hash-object` 實測＝檔頭聲明，**fresh**）
- 檢查日期：2026-10-17 · 依 receipt `receipts/dg-test-datasets.md`（本報告命名沿用 receipts 之 dg- 前綴慣例）

## 總評

**9.4 / 10 — Gate PASS（0 🔴 / 0 🟡 / 3 🟢）**

工單重點三項全數過關：(1) `ensure_test_data_exists` 反轉語義（只檢查、缺失即 fail 指名設定指令、不下載）在 L27 精確落地，且全頁**無任何**與之衝突的「自動下載」暗示——唯一同類敘述（L197/L203-206 pytest skip）屬 user-fetched 分布模式，範圍限定詞分明；(2) `prepare-test-data` 指令（L22-23）與 `crates/testkit/bin/prepare_test_data.rs`＋`Cargo.toml:128-129` 相符；(3) 刪節後孤兒引用＝零（EN 各節全在、所有指涉檔案實存）。語義反向點已對源碼逐行複驗。

## 六維小節

### 1. 自洽性（10/10）

- 三種分布模式的邊界貫徹全頁：小型（L17，check in＋無網路可用）／大型（L19-27，R2＋checksums＋fail-fast）／user-fetched（L29-35，受限再散布＋skip）。L146-150「不要」清單、L138-144 優先順序、L154-162 新增流程與三模式定義無一矛盾。
- `fail` vs `skip` 語義分工自洽：L27「需要缺失夾具的測試**會失敗**」（大型資料，有明確修復指令）vs L197「以清楚訊息**跳過**」（user-fetched，無公開修復途徑）——兩者各自綁定分布模式，非矛盾而是模式差異的正確反映（EN 同構）。
- `metadata.json`（溯源／授權權威）vs `manifest.json`（抓取輸入／輸出權威）的權威分工（L177）與 L74「`target_files` 是本機輸出檔案的權威」互補一致。
- 譯註 3（L315）的術語處理與正文實踐核對：`check in`（L17）、`hosting`（L19）、`manifest`/`slug`/`pipeline` 保留英文✓；`編整（curate / curated）`、`權限（entitlement）`、`校驗和`、`列群組（row group）`、`再散布`、`供應商`、`儲存桶` 中譯✓——一處例外見 🟢-2。

### 2. 矛盾性（10/10）

- 高風險點複核：
  - L25「保持 manifest 不變」vs L219「Commit `checksums.json` 與 `metadata.json`」——前者指 prepare 指令執行期唯讀 manifest，後者指再生成流程中由**人**更新後 commit，主詞不同，非矛盾。
  - L74「`file`/`sha256`/`size_bytes` 可省略」vs L39「至少包含」六欄——L74 明確限定「沒有單一 committed 或鏡像產物時」的 user-fetched 例外，範圍限定詞完整。
  - L17「< 1 MB 直接 check in」vs legacy 表（L300-307）CSV（入庫）項——legacy 節 L298 明言「早於本政策」，時間邊界清楚。
- 反轉語義全頁掃描：`ensure_test_data_exists` 僅 L27 出現一次，語義（檢查/fail/不下載）與 `crates/testkit/src/common.rs:75-83`（`assert!` + 訊息指名 `cargo run --locked -p nautilus-testkit --bin prepare-test-data`）逐元素對應；「下載」動詞全頁只授予 prepare 指令（L25）與 user-fetched 抓取腳本（L133），無越權。

### 3. 順序（10/10）

H2 結構與 EN 一一映射：類別 → 必備 metadata → 儲存格式 → 命名 → 編整工作流（H3×3）→ 新增資料集 → 再生成（H3×2）→ 教學測試資料（H3×3）→ 舊版資料集。無跳級。譯註 1（L313）宣稱的編號改寫核對屬實：Adding 七項（L156-162）／Regenerating 六步連續編號（L214-219，EN 為重複 `1.`）／Curation 各清單維持數字標記（L123-126、L132-136、L140-142）。

### 4. 自包含（10/10）

- 指涉檔案逐一實存：`scripts/curate-dataset.sh`、`crates/testkit/src/common.rs`、`test_data/large/checksums.json`、`docs/tutorials/backtest_orderbook_binance.py`、`backtest_orderbook_bybit.py`（ls 逐項）；`prepare-test-data` bin＝`crates/testkit/Cargo.toml:128-129` `[[bin]]` → `crates/testkit/bin/prepare_test_data.rs`。
- 外部 URL（NASDAQ EMI、Tardis datasets、Binance data portal、Bybit CDN、histdata.com）為下載來源引用，非相依性連結，形式完整。
- L13 舊版資料集連結 `../../../docs/developer_guide/test_datasets.md#legacy-datasets` 解析成功（EN :325 `## Legacy datasets`）；corpus `link_check.py` 1835 links all resolve，exit 0；`term_gate.py` 319 B-pairs 0 bare，exit 0。

### 5. 內容精準度（10/10）

四項關鍵宣稱對源碼複驗全數成立：

| 宣稱（ZH 行） | 源碼證據 |
| --- | --- |
| `ensure_test_data_exists()` 只檢查、fail 指名指令、不下載（L27） | `crates/testkit/src/common.rs:75-83`：`assert!(filepath.is_file(), "... Run `cargo run --locked -p nautilus-testkit --bin prepare-test-data` ...")`，無任何下載路徑 |
| prepare 指令：下載缺失＋驗證全部＋替換不符快取＋manifest 不變＋拒絕移除不符下載（L25） | `crates/testkit/src/files.rs:118-146`：既有檔 checksum 不符 → `remove_file`＋重下載（:137-140）；下載不符 → `remove_file`＋`bail!`（:141-144）；manifest 只讀（:120-121） |
| 設定與測試都遵守 `TEST_DATA_ROOT_PATH`（L27） | `crates/core/src/paths.rs:53` `get_test_data_path()` 讀該 env var；bin（`prepare_test_data.rs:16`）與測試（common.rs:76）同走此函數 |
| `1M row groups`／ZSTD level 3（L87） | EN 同文（儲存格式參數，EN 為 oracle） |

### 6. Signal/Noise（9/10）

- L91-93 金句 blockquote（EN 原句保留＋中譯）＝corpus 明文慣例（`ai-analysis/README.md:25`「金句 blockquote」），非噪音。
- 🟢 減分項見下表：L13 頁內節指往 EN 原文錨點（讀者彈跳）；譯註 3 術語清單含本頁未出現的 `feed`。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
| --- | --- | --- | --- |
| 🟢 | 自包含 | L13 | 「舊版資料集」連結指 EN 原文錨點，而 ZH 頁本身即有同節（L296）；譯註 3 已聲明為 corpus 慣例的刻意選擇，連結有效，僅記錄讀者彈跳成本 |
| 🟢 | 自洽/S-N | L315 | 譯註 3 的保留英文詞清單列有 `feed`，但 `feed` 一詞未出現於本頁正文（rg -w 僅命中譯註自身）——術語清單與頁面詞彙表不重合 |
| 🟢 | S-N | L313 | 譯註 1 為編號改寫（EN 重複 `1.` → 連續編號）立據；與 bar-execution 頁「保留重複 `1.`」的處理相反——兩頁各自宣告、各自一致，屬 corpus 層級風格變異，非本頁缺陷 |

## 改善建議

1. L13 可考慮改指本頁 `#舊版資料集legacy-datasets` 錨點（或維持慣例，僅供 corpus 慣例裁決時一併考量）。
2. 譯註 3 詞彙清單刪去 `feed`（或註明屬翻譯報告建議清單而非本頁詞彙）。
