# NautilusTrader v2 Blueprint（fork-local 知識庫）

> 形態：scaffold 非成品——🤖 為機械可推導的半滿內容、👤 為待人類裁定的留白、📋 為已枚舉待生成的區塊。
> 讀者：在這個 fork 上消費 NT v2 的人（mosaic v2 遷移、Rust 學習、adapter 開發）。
> 語言慣例：錨點一律 path + symbol（本 fork 持續 rebase on upstream nightly，裸行號會漂）。

## 問題 → 入口

| 你的問題 | 入口 |
|---|---|
| v2 整體架構與 crate 分層 | [crates/AGENTS.md](../../crates/AGENTS.md)（分層真相源，本目錄不重複） |
| 我想走讀程式碼（冷啟動） | [.tours/archived/](../../.tours/archived/)（主題式導讀 30 條）＋[.tours/arch/](../../.tours/arch/)（chain 排查 14 族，LiveNode 族 01 為 primary 前門）＋[.tours/learn/rust/](../../.tours/learn/rust/)（C++/Python→Rust 遷移對照學習，learn 層） |
| 這入口失敗去哪查（build／run／test） | [callstack-plan.md](callstack-plan.md) 入口軌（ops） |
| 為什麼擋單／改這模組誰受影響 | [callstack-plan.md](callstack-plan.md) 機制軌（mech） |
| 這流程端到端怎麼走 | [callstack-plan.md](callstack-plan.md) 主題軌（edu） |
| 中文對照文檔 | [../docs-zh/](../docs-zh/)（concepts／developer_guide／how_to） |
| 領域術語 | [../glossary.md](../glossary.md) |
| 行為契約（capability）以哪為準 | [docs/AGENTS.md](../../docs/AGENTS.md)：docs 決定 capability、source 顯示 implementation |

## 讀者路徑

- **onboarding 5 分鐘**：crates/AGENTS.md 分層表 → .tours/ 第 01 條（LiveNode 生命週期）
- **開新設計先盤 UC**：見下方「UC 矩陣 👤」——先裁定消費場景再動手
- **排研究工作**：callstack-plan.md 的優先序欄（P0 先行）

## 區塊狀態

### 架構 🤖
單一真相在 crates/AGENTS.md（L0-L7 分層）與 root Cargo.toml（workspace members＋內部依賴）。本目錄只經 plan 錨點引用，不複製分層表。

### Callstack ✅
[callstack-plan.md](callstack-plan.md)（三軌枚舉；edu 軌經重複度盤點降 P3† 不生成——docs×corpus 雙層覆蓋）。已生成 **14 鏈**落地 [`.tours/arch/`](../../.tours/arch/) 14 族（推薦動線 `01-`~`04-` 前綴＋10 族人類標題）；文檔源 [callstack/](callstack/)（英文 slug md 每鏈一篇，含 🟡🟢 findings）。全 corpus 106 tours validate 0 fails。

### UC 矩陣 👤（未裁定）
「mosaic 要消費 NT 的哪些面、以什麼優先序」——需人類意圖，不機械推導。誘導問題：
- mosaic 回測先吃哪條鏈（backtest kernel？catalog 資料鏈？）
- live 上線還早多少——adapter 整合投資現在對嗎？
- mosaic 指標 crate（自訂 indicator）先於 adapter 嗎？
- 純 Rust 路徑（不經 Python）是目標形態還是過渡？

### 研究素材 🤖
- .tours/README.md 的 Findings 段（v2 事實／陷阱／命名變遷，生成期實證）
- ai-analysis/docs-zh/（概念中文對照）
- ai-analysis/execution-plans/（既有 EP 歸檔）
