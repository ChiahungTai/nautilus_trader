# rc7 升級收尾 receipt（2026-10-17）

## 範圍

main 自 v2 dev 線快照（≈2.0.0rc3，merge-base `fca9d741cd`）升級至 `upstream/master`
`v2.0.0rc7`（`55c0e82053`），並恢復 fork 分析資產的機械 gate 全綠。

## 動作與證據

1. **結清**：W4B receipts＋callstack-plan graph-face 註記 → commit `a43fcdadee`。
2. **Merge**：`upstream/master` → main＝`ca61072532`。雙邊檔案重疊僅 root AGENTS.md，
   git 三方合併自動調開（upstream 重組小節＋fork 檔尾 Fork-local rules 並存），
   零手動衝突。fork 資產（ai-analysis/、.tours/、13 個 per-module AGENTS.md）全數健在。
3. **docs-zh 連結修復**：upstream 將 `concepts/execution.md` 拆為 `execution/` 目錄、
   `reconciliation.md` 遷入、`order_book_depth10.md` 改名 `order_book_depth.md`、
   BitMEX adapter 自 v2 移除（venue 清單行隨 EN 刪除）。75→0 失效連結
   （1631 全解析）→ commit `45e69d440b`。zh mirror 頁維持拆頁前路徑，
   待 docs-zh 對帳 EP 處理。
4. **code-reality index 重建**：
   - toolchain 1.97.1→1.99.0（merge 帶入）：補 `rustup component add rust-analyzer`。
   - `capnp` schema compiler：`brew install capnp`（1.5.0＝upstream pin）。
   - CR-RUST-ROOT-09 首次上線攔截 205 筆 feature-gated 檔案（python／capnp／
     arrow／hypersync／defi／ffi／fuzz 等 non-default feature 模組）。
   - **根因實驗**：`rust-analyzer scip` CLI 不吃 `rust-analyzer.toml`
     （迷你 crate 對照：features=["extra"] 下 gated 檔未入 index；改 default feature
     則入）、亦無 `--features` flag（unexpected flag）。default features 是唯一槓桿。
   - 處置＝gate 認可選項①：`.code-reality.toml` exclude 33 prefix＋34 單檔
     （以欄位級 SCIP 解析對帳：walk 2930 − docs 2725 ＝ 205，extra=0）。
     Rust↔Python 縫本為記錄盲區（boundary_build.py sidecar），此清單將既有事實
     形式化。
   - build 綠：rust 全量＋python 407 文檔＋ts 1；freshness `fresh:true`、
     `head_drift:false`、base_commit=`45e69d440b`。

## 待辦（下一波）

- **code-reality feedback**（交工具 repo session）：producer 需支援 cargo features——
  證據：scip CLI 忽略 rust-analyzer.toml 與 --features（上述對照實驗）；
  建議方向：producer 以暫存 default-feature 覆寫（shadow worktree）跑第二腿，
  或上游 rust-analyzer CLI 支援 features 後接線；落地後移除本 repo exclude 重建。
- **docs-zh 對帳 EP**：drift 盤點 5 clean／120 drifted／3 manual（鏡像路徑需搬移：
  execution.md、reconciliation.md、order_book_depth10.md）。
  `uv run --project python --no-sync python ai-analysis/scripts/link_check.py --drift`。
- **tours 重錨**：110 tours 錨於 3 個 fork 世代 commit（76×f96b9d44e3＋
  30×61590e4867＋4×fd4880319d），anchored_commit provenance 機制健康，
  重生成驗證屬下一波。
- 環境重建未做（分析語料流程不需要）：`make build-debug`、`uv sync`。
