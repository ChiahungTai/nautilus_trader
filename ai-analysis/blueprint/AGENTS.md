# ai-analysis/blueprint/ — 治理

職責：fork-local 知識庫骨架與 callstack 三軌枚舉。上游擁有的內容（docs/、crates/、Makefile、python/）只引用不維護。

## 真相源映射表

| 檔案 | 真相源 | drift 速度 | 更新時機 |
|---|---|---|---|
| README.md 問題→入口表 | crates/AGENTS.md、.tours/README.md、callstack-plan.md | 慢（結構級） | corpus 重錨或 plan 軌新增鏈時 |
| callstack-plan.md 入口軌 | Makefile targets、crates/cli（opt.rs Commands）、python/pyproject.toml、examples/ 入口 | 中（build 佈局變動） | build 鏈或 CLI 子命令增刪時 |
| callstack-plan.md 機制軌 | root Cargo.toml workspace 依賴（hub 統計＝被依賴 crate 數） | 慢（crate 依賴重構） | workspace members 或內部依賴重構時 |
| callstack-plan.md 主題軌 | docs/concepts 章節、各 crate 職責（crates/AGENTS.md 導航表） | 慢 | concepts 新章節或新子系統時 |
| callstack/（未生成；生成後） | 逐幀實讀源碼（生成時落實 path:line，實讀非估算） | 快（rebase 漂移） | 符號名重錨（LSP workspaceSymbol），不逐行修行號 |
| graph_audit 結果 | ai-guide `code-reality graph_audit`（`code-reality graph_audit --repo <repo> [--json]`；rust-analyzer symbols ↔ graph.db 對帳；重跑即重算） | 每次 graph build/rebase | 每次鉤子觸發時重跑，缺差清單不落檔（即時報告制） |
| SCIP refs | ai-guide `code-reality scip_refs`（`code-reality scip_refs <query> --index <scip>`／`--audit --repo <repo> --index <scip>`；rust-analyzer `scip` 索引查詢端——type-aware、impl 消歧；CRG 缺差符號的 refs 真相源） | 中（rebase 漂移；索引重建約 8 分鐘） | rebase 大跳後更新索引；「假 0 callers」判定：graph_audit 缺差 → `--audit` 對照 |

## 更新紀律

- **消化重編非機械 patch**：內容變更重寫該段，不疊補丁
- **單一真相不重複**：架構分層只在 crates/AGENTS.md；blueprint 只放 pointer 與錨點
- **退役制**：整鏈重生成原地寫回 `callstack/`（目錄一律無版號）；棄用鏈移 `callstack/_done/`
- **狀態宣稱帶出處**：plan 每行錨點＝path + symbol；宣稱「誰受影響」附 Cargo 統計或 graph 證據
- **錨點紀律**：本 checkout 持續 rebase on upstream nightly——plan 與文檔禁裸行號錨；生成期幀行的 path:line 是即時實讀快照，宣告於檔頭

## 更新鉤子（掛既有流程）

| 流程事件 | 本目錄動作 |
|---|---|
| EP 涉及新入口（新 adapter、CLI 子命令、Makefile target、example 入口） | plan 入口軌補行（或 probe 索引行） |
| rebase on upstream nightly 大跳（>50 commits） | 對齊覆核：抽查 plan 錨點 symbol 仍在（rg 每軌首鏈）；跑 ai-guide `code-reality graph_audit --repo <repo>`；SCIP 索引更新走 code-reality 工具鏈（repo-local `.code-reality/scip/`——輕量同步 `code-reality refresh --repo <repo>`、大跳或 features/config 變更 `code-reality build --repo <repo>`），更新後以 `code-reality freshness --repo <repo>` 驗證索引身分與工作樹一致（更新命令成功 ≠ 查詢證據 fresh；dirty tree 不因 HEAD 相同視為 fresh）；graph rebuild 後亦跑 graph_audit |
| .tours/ corpus 重錨／重建決策 | 走 tour-bootstrap 的 curated 保護流程（manifest generator=manual 不可盲目覆蓋）；blueprint 不直接動 .tours/ |
| callstack 生成完成 | plan 狀態推進 📋→🤖→✅；README 地圖按三軌更新 |

## 邊界

- root AGENTS.md 是上游檔——blueprint 相關觸發不寫入 root，以本目錄為進入點
- .tours/ 是 curated 資產（30 條 generator=manual）；corpus 與 callstack 是兩種載體，重錨決策分開做
- ai-guide（曾名 ai-rules）工具鏈（`code-reality` CLI 等）的 Rust 支援缺口以反饋形式回 ai-guide repo 固化，不在本 repo 修
