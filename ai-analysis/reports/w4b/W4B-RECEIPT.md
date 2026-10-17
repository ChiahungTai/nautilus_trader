# W4b 回執——NT 資料面自理（純 producer 重建＋舊庫清除）

- 日期：2026-08-28
- HEAD：`c4693ea1ce`（`.code-reality.toml` 未動；全程零 tracked 檔變更，`git status` 僅 `?? ai-analysis/reports/`）
- 刷鏈時序：`rust-analyzer scip`（1.97.1 直呼 binary，351.5s）→ `scip_refs --stamp-meta`（`c4693ea`）→ `scip_refs --build-cache`（70,471 symbols／756,846 occurrences）→ `graph_db build --repo ~/Github/nautilus_trader`（**未跑 import_legacy**）

## 1. 重建數字對照（新舊）

| 面向 | 舊（mixed db） | 新（純 producer） | 差異 |
|---|---|---|---|
| nodes 總數 | 111,106 | 63,224 | −47,882（legacy universe 全數退役） |
| nodes 組成 | scip 63,224（全 Function）＋legacy 47,882（Test 22,229／Function 16,671／Class 5,816／File 3,166） | scip 63,224 | scip 面零差 |
| edges 總數 | 1,387,720 | 232,052 | −1,155,668 |
| edges 組成 | scip REFERENCES 232,052＋legacy 1,155,668（CALLS 678,829／TESTED_BY 333,915／CONTAINS 84,227／IMPORTS_FROM 43,651／REFERENCES 7,833／IMPLEMENTS 6,984／INHERITS 229） | REFERENCES 232,052（CALLS 0） | TESTED_BY 歸零 |

**Producer 面逐位相同驗證**（新 db vs 舊 mixed db 的 scip 子集，sqlite set-diff）：
- node symbol 集：0 差；`kind`／`name`／`file_path`／`qname`：0 差
- edge triple 集（kind+caller+callee）：0 差；edge row 級（含 file_path+line）：0／0 差

## 2. 事故記錄：rust-analyzer toolchain 誤解析（已修復，未影響最終態）

第一次刷鏈誤用 1.96.0 生成 index，被 set-diff gate 攔下（+322 nodes／-5 edges）；根因與修復：

- `rust-analyzer`（PATH）是 rustup proxy，**依當下 cwd 解析 toolchain**
- 從 slot cwd（`~/.mosaic/code-reality/scip/nautilus_trader/`）呼叫 → 走 rustup default 鏈 → 解析到 **1.96.0**；NT repo `rust-toolchain.toml` pin 的是 **1.97.1**
- 1.96.0 產物差異形態：泛型 impl 自型別渲染 `impl#[`X<S>`]m()` → `impl#[_]m()`（128 符號改名）＋覆蓋面差異（±450/±128，抽樣 3 符號皆存在源碼——非幻覺，是版本間分析差異）
- 修復：直接路徑呼叫 repo pin binary（`~/.rustup/toolchains/1.97.1-aarch64-apple-darwin/bin/rust-analyzer`）重跑整條鏈 → index **byte-size 280,867,623 = 舊 index 逐位相同**，set-diff 全零
- **教訓（ai-rules 端收编建議）**：scip index 重生的標準程序應直呼 repo-pin binary 或從 repo cwd 執行（輸出再移 slot）；rustup proxy 的 cwd 解析是靜默降級點

## 3. 對照歸因清單（同組查詢對基準）

| 查詢 | baseline（mixed） | 新（純 producer） | 歸因 |
|---|---|---|---|
| `graph_query hub --limit 20` | 榜首 `model/data::clone` 7,086；test helper `testing::wait_until_async` 3,620、`cache::borrow` 2,509 在列 | 純 scip hub 度數逐位不變（`price::from` 6,553／`nanos::from` 5,590／`quantity::from` 4,830）；`wait_until_async` 3,620→1,196、`cache::borrow` 跌出榜外 | legacy CALLS/TESTED_BY 度數通膨移除＝hub 重整化 ✅ |
| `graph_query communities` | 43+ 社群；`generated-order` 49,454；`data-py` 15,155／`events-id` 3,829／`src-scan` 2,886 等 | 27 社群；`generated-order` 29,361（−20,093≈legacy universe 規模）；`data-py` 等 legacy-only 社群消失，`instruments-py` 10,688／`reconciliation-order` 等純 rust 社群浮出 | communities 排除 legacy-only 成員 ✅ |
| `graph_query impact_radius`（`crates/model/src/types/price.rs` 絕對路徑） | `total_impacted` 50,131（truncated） | 10,985（truncated）＝**−78%** | TESTED_BY 測試衝擊邊消失＝impact 縮小 ✅ |
| `chain_tour`（LiveNode 族＋`--primary 1`） | 6 場景／60 幀／60 步／skipped 0；重錨 `{moved:16, same:44}` | 同幀數；重錨 `{not-in-graph:17, same:43}` | scip 錨幀維持 same；17 幀＝baseline 錨在 legacy 節點（scip node set 已證零差，算術封閉） ✅ |

備註：impact_radius 相對路徑回空（`--files` 需絕對路徑形態）；chain_tour 對 `.tours/` 樹外 out-dir 正確走 manifest-skip（零 tracked 副作用）。

## 4. 舊庫刪除＋煙霧確認

- `rm -rf ~/Github/nautilus_trader/.code-review-graph`（3.0G：graph.db＋graph.db.bak-scip-inject）——刪前查證目標與 kickoff 描述相符；刪後 `test -d` = GONE
- 煙霧：`graph_query hub --limit 3` exit 0（讀鏈零依賴）；`scip_refs` 首行 `[SRC] scip index @ c469ea（2026-08-28） · repo HEAD @ c469ea`（無漂移警告）
- `.code-reality/`（現役 db）經由工具鏈重建，未手動介入

## 5. 觀察回報（ai-rules 端參考）

1. **carrier 表示層版本差**（graph_db build binary Aug 28 15:09 vs mixed db build Aug 27 23:48）——非 producer 差異：`language` `rust`→`Rust`（32,332 nodes）、`line_end` 塌縮為 `line_start`（31,874）、`parent_name` 清空（22,834）。消費端若有依賴這三欄需注意。
2. **chain_tour/graph_query 冒 `[WARN] working tree has uncommitted changes under crates/`**——`git status --porcelain crates/` 機械驗證為空，判定誤報（觸發邏輯待查）。
3. rust-analyzer 兩版覆蓋差異：1.96.0 對 binance python 層／blockchain erc20 tests 覆蓋較廣但泛型自型別渲染退化——版本釘選（repo pin）是必要紀律（見 §2 教訓）。

## 6. 產物清單（皆 untracked，`ai-analysis/reports/w4b/`，39M）

- `baseline/`：mixed db 四查詢輸出＋db 組成 cross-tab＋LiveNode 重錨 tours
- `new/`：純 producer 同組輸出＋tours
- `scip-regen.log`（1.96.0 事故留存）／`scip-regen-1971.log`／`graph-db-build.log`（1.96.0）／`graph-db-build-1971.log`
- 對照用 mixed db 備份已於歸因完成後刪除（診斷值已提煉進本報告）

——回執終。ai-rules 端：roadmap W4b 打勾；W5 終拔 relay 前 gate（六 repo 全清）此 repo 已清。
