# 文檔品質檢查報告 — developer_guide/benchmarking.md

**檔案**: `ai-analysis/docs-zh/developer_guide/benchmarking.md`（266 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/developer_guide/benchmarking.md`（294 行，blob `6db6b5157ba6946e5eaf470451d918585a9d585b`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **95/100**（🔴 0／🟡 1／🟢 2）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `6db6b515…`，EN 檔乾淨 → **對齊新鮮** |
| code blocks | fence 抽取 byte diff | **14/14 IDENTICAL**（text×2／toml×1／rust×2／bash×9；107/166/704/154/128/114/57/97/176/39/83/71/70/85 bytes）——含 `setarch "$(uname -m)" -R cargo bench --profile bench-lto …`、`CARGO_BUILD_JOBS=16 cargo test --locked -p nautilus-backtest --test integration canonical_backtest_workloads::`、mermaid 無、flamegraph sudo 警告後指令 |
| 標題對位 | 腳本 `^#{1,6} `（略過包裹層） | **12/12 同序同級**（工具總覽→目錄佈局→撰寫 Criterion→撰寫 iai→在本地執行 bench→標準回測工作負載→為發布量測 Criterion→產生火焰圖→Linux→macOS→範本）；`---` 水平線分隔全保留（譯註 2） |
| directive | `:::` 行 | 1 組 `:::warning`（macOS sudo root-owned files）同序同位，內容逐義對應 |
| inline code／數字 | 腳本反查 | **0 missing / 0 missing**（`CI_BENCH_CRATES`、`CODSPEED_BENCH_TARGETS`、`cargo-codspeed-build/run`、`bench-lto`、`target/criterion/report/index.html`、100 ns、10,000 列、`1_000`、perf 值 1/2 等） |
| CodSpeed 新列（工單重點） | 表格對照 | 工具表新列「模擬的 CPU 成本與快取行為／確定性 CPU 工作的穩定 pull request 比較」＝EN L19 逐義；執行表兩新列（建置／檢查 CodSpeed 子集）＝EN L137-138；`make install-tools` 新段（釘選 `cargo-codspeed`、本地不上傳、`codspeed-benchmarks` job 量測上傳）＝EN L145-147 |
| 退役詞族自然化（工單重點） | `rg` | 「退役 CPU 指令」自然化（L25），「（retired instructions）」括注 0 命中；glossary C 表 L443 retirement＝退役 ✓——receipt「依 C 表落實」宣稱屬實 |
| 舊形殘留 | `rg "（retired instructions）\|（wall-clock time）\|要加入 nightly\|1\. \*\*把 setup\|2\. \*\*把輸入"` | **0 命中**（receipt 殘留清單復驗屬實） |
| 事實抽查 | `rg`／`ls` | Makefile L1303 排除清單註解 "CodSpeed excludes iai, iter_custom, with_filter, OS-dependent, and concurrent benchmarks" ✓、L1305 `CODSPEED_BENCH_TARGETS` ✓、L1332/1336 `cargo-codspeed-build/run` ✓；`crates/backtest/tests/integration/canonical_backtest_workloads.rs` 存在 ✓；`MIGRATION_V2.md:980` `## Compare backtest performance` 錨點在位 ✓；`BENCHMARKING.md`／`crates/backtest/benches/BENCHMARKS.md`／`docs/dev_templates/{criterion,iai}_template.rs` 經 link_check 全解析 |
| EN 引文塊同步 | 逐句比對 | L31 引文與當前 EN L23-24 逐字同步（"Compare iai results only under the same code generation assumptions, and use Criterion when elapsed time is the required result."）；L14 開場引文同步 |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve） |
| glossary 收詞 | `rg` | wall-clock＝B169 ✓、flamegraph＝B183 ✓、fingerprint＝B184 ✓、smoke test/run＝B166 ✓、hot path＝B157 ✓、fixture＝B133 ✓、效能基準＝C415 ✓、retirement＝C443 ✓；quiesce／cache-cold **未收**——與 🟡-1 相關 |

## 檢查結果

### 1. 自洽性 ✅

- 詞形貫穿：「效能基準」（benchmark 自然化）全頁 15+ 處零變體；「掛鐘（wall-clock）」逐次括注（L24／L62）、「退役」自然化、「熱路徑（hot path）」（L72／L216）、「冷快取（cache-cold）」（L72）、「夾具（fixture）」（L144×2）括注一致；專名（Criterion／iai／CodSpeed／Cachegrind／ASLR／LTO）全頁保留英文。
- 導讀（L8）四工具定位＋CodSpeed 描述與工具表（L26）互相印證；「（含 nightly CI 效能工作流與 CodSpeed 子集）」預告目錄佈局節內容，正文 L62 兌現。

### 2. 矛盾性 ✅

- **（工單重點）CI 註冊條件句三層結構正確**（L62＝EN L54-58）：①「要**使用** nightly CI 效能工作流，先註冊該效能基準」（動詞＝use 非 opt into，註冊對象未誤導為工作流）；②「若 workspace `Makefile` 的 `CI_BENCH_CRATES` 未包含所屬 crate，把它加進清單」；③「**在 CPU 模擬能保留該效能基準想量測的內容時**，把確定性的 Criterion 目標加入 `CODSPEED_BENCH_TARGETS`」——when 條件句在位，未弱化為無條件建議、也未強化為「唯有…才」；④否定清單四項俱全（iai／`iter_custom` 或 `with_filter` API／依賴作業系統的工作／並行的掛鐘（wall-clock）時間效能基準），與 Makefile L1303 實況一致。
- 工具表與後文呼應：iai「穩定計數＋不需主機噪音控制」（L29）↔ 發布節末「執行 iai 不需要 Criterion 的噪音控制」（L196）；CodSpeed「確定性 CPU 工作的穩定比較」↔ 否定清單排除非確定性／並行項——無衝突。
- 標準回測工作負載節：語意檢查→測試模式兩步順序、`run_preloaded`／`load_build_run` 兩案例分工（`iter_custom` 期間外載入 vs 含載入與 `BacktestEngine::run`；兩者都排除投影與指紋驗證但逐迭代檢查結果）——分支完備不混用。
- Measure 清單四步＋記錄格式塊＝EN；「iai 在 Cachegrind 的虛擬 CPU 模型下執行，因此主機靜置（quiesce）、頻率調節與 ASLR 都不影響其指令數」與前段 Linux 專屬控制項（governor／ASLR）標示的適用範圍一致（那些控制屬 Criterion 量測路徑）。

### 3. 順序（對照 EN）✅

12 個內容標題與 EN 完全同序同級（機械比對）；`---` 分隔與 EN 佈局鏡像；Measure 清單四項全 `1.` 起頭＝EN 原樣（譯註 3 記錄 markdown 自動編號）；flamegraph 清單 1.2.3.＝EN；導讀/正文/譯註為包裹層。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；全部相對連結目標存在（`/BENCHMARKING.md`、`crates/backtest/benches/BENCHMARKS.md`、`MIGRATION_V2.md#compare-backtest-performance` 錨點、`docs/dev_templates/` 兩範本——逐一驗證）；外部 URL（docs.rs／iai／codspeed.io／flamegraph-rs）為工具官網；譯註 4 條附詞語處理依據；term_gate／link_check 全綠。

### 5. 內容精準度 ⚠️

- 14/14 code blocks 與 EN 逐位元組一致；數字全對（100 ns／10,000／16／10,100,1_000／123,456／1,2）；表格逐格對照（工具表 4×3、執行表 9×2）；效能數值與單位（`ns`／`us`）零漂移。
- **（工單重點）退役詞族自然化落地**：「Cachegrind 下的退役 CPU 指令」＝EN "Retired CPU instructions under Cachegrind"，詞族（退役）全頁一致、無括注殘留。
- 唯一精準缺口：譯註 4 的 glossary 狀態陳述過時（見 🟡-1）——正文譯文本身無誤。

### 6. Signal/Noise Ratio ✅

High signal 充分：工具選型決策依據（何者量什麼、iai 比較前提）、CI 註冊條件句與否定清單、發布級量測程序（bench-lto 繼承鏈／靜置／ASLR／記錄要求）、flamegraph 時機與 sudo 副作用警示、profile 取捨理由（bench vs bench-lto vs release）——全與 EN 對位。EN 引文塊＋譯文兩處為 corpus 慣例；譯註 4 條皆決策記錄。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 譯註過時宣稱 | L266（譯註 4） | 譯註 4 以「未登錄 glossary 的詞……（建議已列於翻譯報告，待裁決）」統攝 wall-clock／flamegraph／fingerprint／smoke run——四詞**現均已在 glossary B 表**（L169／L183／L184／L166；推測為並行 glossary 批次後收），僅 quiesce／cache-cold 確實未收。正文譯形（中譯加括注）恰與 B 詞對一致故無 gate 問題，但譯註狀態陳述失真——同型缺陷 dg-python 工單已自修（其偏差 2），本頁未修 |
| 🟢 | 跨頁觀察（glossary 側） | glossary.md L443 | retirement 條目註記「benchmarking.md 未對齊頁亦有裸用」——本頁現已對齊且自然化落地，該註記過時；屬 glossary owner 順手更新項，本頁無動作 |
| 🟢 | 單複數形式 | L62 vs EN L57 | 「`with_filter` API」譯 EN "`iter_custom` or `with_filter` APIs"（複數→單數）——機械詞層級差異，語義零影響 |

## 改善建議

1. （🟡）譯註 4 改寫為現況：wall-clock／flamegraph／fingerprint／smoke run 標注「已入 glossary B 表」，僅 quiesce（靜置）／cache-cold（冷快取）留待裁決——單點編輯，本檢查唯讀不代改。
2. （🟢）glossary L443 註記由 glossary owner 於下輪更新時移除「未對齊頁」語；本頁無動作。
3. （可選）L62 「`with_filter` API」改「`iter_custom` 或 `with_filter` API」對齊 EN 複數語境；極輕微。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。暫存輸出（`.agent-tmp/w2b-consistency/`）已清理。EN blob 驗證為當前值（三相一致），上游 `docs/developer_guide/benchmarking.md` 後續變動則新鮮度結論失效。機械驗證覆蓋：blob 三方一致、code block 逐位元組（14/14）、標題 12/12 與 directive 對位、inline token／數字零缺失、舊形殘留掃描（receipt 六模式 0 命中）、Makefile／測試檔／錨點／範本五點事實抽查、EN 引文塊逐字同步、term_gate／link_check 兩 gate、glossary 收詞查證（含 🟡-1 的現況判定）；receipt 關鍵宣稱（退役 C 化依據、Makefile 事實、殘留清單）經獨立復驗屬實。bench 實際執行（cargo bench／CodSpeed）未跑——屬 CI 範疇，本檢查以文檔對 EN＋repo 實體靜態取證為界。
