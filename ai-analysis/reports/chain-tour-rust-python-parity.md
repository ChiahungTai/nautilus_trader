# Chain Tour Rust/Python Carrier Parity 報告

**範圍**：`.tours/arch/` 14 群組 / 76 篇 chain_tour corpus，Rust carrier 重產 vs committed（Python carrier 產出）逐檔對照。
**結論搶先**：**PASS**——76/76 檔的差異完全落在 `steps[].pattern` 欄位的 regex escape 方言（桶 A），**桶 B 為零**；587/587 pattern 差異經三重機械驗證語義等價。無工具 regression、無需 corpus 修正。

- 比較時點：2026-08-26；NT repo @ `fd48803`（working tree clean）
- Committed corpus：2026-08-24 Python carrier 產出，anchor `f96b9d44`
- Rust carrier：`~/.cargo/bin/code-reality`（code-reality repo @ `2b4d12b`，2026-08-26 18:29 建）
- 免 worktree 根據：`git diff f96b9d44..HEAD -- crates/ python/ examples/` 零變動，HEAD 源碼行號與原生成時等價（前置 session 已驗證）

## 比較設定

- **輸出隔離**：重產至 `.agent-tmp/tour-parity/<stem>/`（`.tours/` 樹外）。14 發皆印
  `[WARN] manifest skip: out-dir 不在 .tours/ 樹內…（暫存/dry-run 目錄零 manifest 副作用）`——manifest 與 committed corpus 全程零變動。
- **group→stem 映射**：由 `.tours/manifest.toml` 機械導出（每條 `[tour."arch/<group>/NN.tour"]` 的 `sources`），14 群組恰各對應一個 `ai-analysis/blueprint/callstack/<stem>.md`，與 corpus 檔名前綴一致。
- **graph.db**：8/25 重建版（晚於 8/24 原生成；read-only 消費）。原列為 confound——若 moved/same 重錨統計漂移會造成 description 差異——**實測零漂移**：所有 description（含內嵌「graph 重錨分佈」統計）byte-identical，例如撮合核心兩側皆為 `moved:30 / not-in-graph:2 / same:20`。

生成命令（每發秒級；livenode-startup 追加 `--primary 1` 對齊 committed isPrimary）：

```bash
code-reality chain_tour ai-analysis/blueprint/callstack/<stem>.md \
  --repo ~/Github/nautilus_trader \
  --out-dir ~/Github/nautilus_trader/.agent-tmp/tour-parity/<stem>   # livenode 另加 --primary 1
```

## 比較方法

分類器為 **JSON field-walk**（非 textual diff）：逐檔 `json.loads` 後遞迴比對，key 順序不敏感、逐欄位歸桶——

- **桶 A**：diff path 以 `.pattern` 結尾（已知 escape 方言，推定語義等價，下方背書）
- **桶 B**：任何其他差異（title/description/file/line/steps 結構/檔數/isPrimary…）

語義等價驗證三腿：

1. **Per-pattern both-match**：每個 pattern 差異，取該幀 `file`+`line` 的實際源碼行，新舊 regex 分別以 Python `re` 編譯並匹配該行。
2. **tour_validate（新 corpus）**：Rust 端錨驗證。
3. **tour_validate --manifest（committed corpus）**：新治理面回驗舊 corpus（含 archived 30 條）。

加**否證測試**（防止 validator 空轉綠燈）：將 scratch 一份 copy 的 pattern 改為 `^ZZZ-NEVER-MATCH$` → `[FAIL] … 步1 pattern 未命中（unverified）`、`fails=1`、exit 1。證明 `fails=0` 有牙齒。

## 結果

### 全域

| 指標 | 值 |
|---|---|
| 檔案 verdict | 76/76 `pattern-only`；`identical` 0、`other`（桶 B）0 |
| pattern 欄位差異 | 587（全部 both-match、全部 unescape-equal） |
| step 總數 | 588（587 帶 pattern ＋ 1 無 pattern，見下） |
| 檔案集合差異 | 14 群組全部 `none`（檔名、檔數一致） |
| isPrimary | `arch/LiveNode 啟動與狀態機/01.tour` 舊 `true` ↔ 新 `true`（`--primary 1` 對齊成功） |

### 每群組

| 群組 | stem | 檔數 | pattern 差異 | 桶 B |
|---|---|---|---|---|
| 01-nautilus CLI 營運入口 | nautilus-cli | 5 | 18 | 0 |
| 02-wheel 建置與 stub 生成鏈 | wheel-build-chain | 4 | 37 | 0 |
| 03-風控擋單判定鏈 | risk-engine | 4 | 53 | 0 |
| 04-MessageBus 路由機制 | msgbus-routing | 5 | 43 | 0 |
| Adapter 聯試入口 | adapter-tester-entry | 4 | 42 | 0 |
| Backtest 執行鏈 | backtest-execution | 4 | 49 | 0 |
| Cache 狀態落地機制 | cache-state-persistence | 6 | 50 | 0 |
| DST 模擬測試入口 | dst-madsim-testing | 4 | 19 | 0 |
| LiveNode 啟動與狀態機 | livenode-startup | 6 | 60 | 0 |
| 實數型別算術邊界 | value-types-arithmetic | 8 | 37 | 0 |
| 序列化三軌 | serialization-tracks | 9 | 42 | 0 |
| 撮合核心共用機制 | matching-core | 4 | 52 | 0 |
| 時鐘與計時器 | clock-timers | 7 | 39 | 0 |
| 網路用戶端層機制 | network-clients | 6 | 46 | 0 |

每群組「場景數 = 檔數、幀數 = pattern 差異數」自洽（如 livenode 6 場景/60 幀 ↔ 6 檔/60 pattern）。

### 桶 A：regex escape 方言（唯一差異形態）

以 `crates/cli/src/bin/cli.rs:29`（nautilus-cli 01.tour 步1）為例：

```
舊（Python re.escape，全字元轉義）：
  ^[ \t]*async\ fn\ main\(\)\ \->\ ExitCode\ \{[ \t]*$
新（Rust regex::escape，僅轉義 metachar）：
  ^[ \t]*async fn main\(\) \-> ExitCode \{[ \t]*$
```

機械特性（587/587 全數成立）：

- **unescape-equal**：兩側去除全部反斜線轉義後字串相同——差異**純粹**是 escape 方言，無任何實質 pattern 內容差異。
- **both-match**：新舊 regex 各自匹配錨定源碼行成功（`\ ` 與 ` ` 在 regex 語義上都匹配字面空格）。

歸因：Python 舊式 `re.escape` 連空格都轉義；Rust `regex::escape` 只轉義 metachar（`(`、`)`、`{`、`}`、`-` 等仍保留轉義，僅空格類剝除）。這是 carrier 移植到 Rust regex 引擎的必然結果，非語義變更。兩方言在 Rust 引擎皆合法——`tour_validate --manifest` 對含舊方言的 committed corpus `fails=0` 即為反證佐證。

### 驗證紀錄

| 腿 | 對象 | 結果 |
|---|---|---|
| tour_validate `--tours-dir` | 重產 76 檔（scratch） | `[OK] 76 tours \| links=0 \| fails=0` |
| tour_validate `--repo --manifest` | committed 106 tours（arch 76 + archived 30） | `[OK] 106 tours \| links=165 \| fails=0` |
| negtest（改壞 pattern） | scratch copy 1 檔 | `[FAIL] pattern 未命中`、`fails=1`、exit 1（預期失敗，證 validator 有效） |

兩次正式驗證各帶 10/12 條 `[WARN] 單括號非 link 文字`（如 `[venue]`、`[pyclass(...)]`）——來自 step 註解文字中的方括號，**新舊 corpus 皆同、非本次差異**，屬 corpus 既有無害噪音。

## 意外發現（均非工具 bug、非差異）

1. **588 步中恰 1 步無 `pattern` 鍵**：`02-wheel 建置與 stub 生成鏈/03.tour` 步1（`import _libnautilus` @ `python/nautilus_trader/__init__.py:27`，description 標「graph 未索引；substring 判定 drift」）。.py 幀不在 CRG graph，carrier 以 substring 錨替代、不生成 pattern——**新舊兩側完全一致**，屬 `.tour` 契約既有形態。
2. 過程記錄：首輪 livenode-startup 調用失敗（`unrecognized arguments: --primary 1`）——成因是 zsh 對未引號變數不做 word splitting（`$extra` 整串成一個參數），環境因素非工具問題，明確寫死 flag 後成功。

## 結論

Rust carrier 重產與 Python committed corpus **語義等價**：唯一差異是 587 個 pattern 的 escape 方言（新方言更精簡且為 Rust regex 原生形態），三重機械驗證（both-match 587/587、新 corpus fails=0、舊 corpus fails=0）加上否證測試全部支持。**未發現 code-reality 工具任何 regression；committed corpus 無需重生成**（若日後要統一為新方言，已證明可安全一鍵重產）。

## 附錄：重現步驟

1. 映射導出：解析 `.tours/manifest.toml` 的 `[tour."arch/…"]` 條目 `sources` 欄（本文「每群組」表即結果）。
2. 重產 14 發：上方生成命令；`fd -e tour . .agent-tmp/tour-parity | wc -l` → 76。
3. 分類：JSON field-walk（`pattern` 欄位 vs 其他；本文所有數字出自該機械輸出）。
4. 驗證：`tour_validate --tours-dir <scratch>` 與 `tour_validate --repo <repo> --manifest`；negtest 如上。
5. 收尾：`rm -rf .agent-tmp`；`git status` 僅餘本報告（untracked），manifest/corpus 零變動。
