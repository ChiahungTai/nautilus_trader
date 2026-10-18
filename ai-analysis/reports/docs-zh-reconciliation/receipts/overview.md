# Receipt：concepts/overview.md（單頁對帳）

> 工單：docs-zh 對帳——單頁 overview（concepts 群入口總覽）· 2026-10-18
> 基準：檔頭舊「最後對齊 `e0493f10cd`」→ 新 `55c0e82053`；EN diff `e0493f10cd..55c0e82053 -- docs/concepts/overview.md` = 54+/51−（與派工 drift 105 行相符）
> 譯文：`ai-analysis/docs-zh/concepts/overview.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: 4ef802223453d700f003b837fab831990dd8f4ee`（＝`git rev-parse 55c0e82053:docs/concepts/overview.md`）

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| ## Introduction 段 1–3、5 | A | 連字符正規化（`‑`→`-`）；段 2 句拆（"with Python serving"→"Python serves"，譯文同步斷句）；資產類別段僅連字符，照舊 |
| ## Introduction 段 4（parity 主張） | **C** | 整段重譯：「無需改 code、research-to-live 一致性」舊命述刪除，改為「同一套 strategy 與執行演算法（execution algorithm）code 可橫跨 backtest 與 live」＋live 六差異面但書（venue／傳輸／時序／持久化／外部活動／對帳（reconciliation），詞形與已對齊 live.md 導讀一致）＋新連結 [回測與 live 差異]→EN live.md#backtest-and-live-differences（錨點＝GitHub slug，標題存在於 EN :13）；blockquote EN echo 同步換新；譯註首條同步改寫（見 §8） |
| ## Features | —（僅連字符） | 譯文照舊 |
| ## Why NautilusTrader? PyO3 句 | A | "Python bindings ... are provided via"→"The Rust-native runtime exposes Python bindings through"（主動語態，語義不變）；譯文重排＋術語對表：`Python 綁定`→`Python 繫結（binding）`（glossary B 詞；本頁既有偏離，因本句在 diff 區內順手改正，與 rust.md／accounting.md 成稿一致） |
| ## Use cases＋:::note | —（僅連字符） | 譯文照舊 |
| ## Distributed | A | 段落重構為「導言＋兩 bullet＋尾句」；資料目錄連結 `data/index.md#data-catalog`→`data/catalog.md`（ZH 改指 `../../../docs/concepts/data/catalog.md`，工作樹存在）；`市場數據`→`市場資料`（glossary C 詞 market data，重構句內順手對表） |
| ## Common core／## Backtesting | —（僅連字符） | 譯文照舊 |
| ## Live trading | A | 句拆（kernel 事件迴圈句與 Tokio runtime 句分立）；"See [Live trading]..."獨立成段；`reconciliation.md`→`execution/reconciliation.md`（ZH 原已指向 execution/ 路徑，無需改）；`執行 對帳`→`執行對帳`（去多餘空白，與 live.md 詞形一致） |
| ## Domain model／## UUIDs | —（無 diff） | 譯文照舊 |
| ## Timestamps | A | `UNIX nanoseconds` 加粗（譯文 `**UNIX 奈秒**`）；連字符正規化 |
| ## Data types 清單 `OrderBookDepth10` 列 | **B** | 派工追蹤項且 diff 觸及該行→順手改正：`OrderBookDepth10`（每邊固定 10 檔深度）→`OrderBookDepth`（可變深度快照（depth snapshot），行內容量十檔）——括注沿 glossary B 詞對（variable-depth snapshot 條），詞形與 message_bus.md 成稿一致；「行內容量（inline capacity）」為新描詞（見 §3） |
| ## Data types 其餘＋## Bar aggregations | —／A | 僅連字符與段落 reflow（分號→句號）；譯文語義已同，照舊 |
| ## Account types | **B** | 新增列 `- Wallet 多貨幣（區塊鏈錢包；執行客戶端開發中）`（EN "blockchain wallets, with execution client in development"；區塊鏈＝C 詞、執行客戶端＝C 詞，與 accounting.md :21/:71 詞形一致） |
| ## Order types／## Value types | —（僅連字符） | 譯文照舊 |
|（zh 專屬）導讀 | — | 照舊（未引用 parity 主張，無需改） |
|（zh 專屬）譯註首條 | — | 改寫：記錄本輪 EN 主張弱化（完全等價→同 code 可跑）與 mosaic 引用邊界（見 §8） |

統計（節級）：**C 類 1**（Introduction 段 4）、B 類 2（OrderBookDepth 列、Wallet 列）、A 類 6（Introduction 其餘、PyO3 句、Distributed、Live trading、Timestamps、Bar aggregations reflow）、無 diff 照舊 7＋zh 專屬 2。EN 內容無移往他頁者（Distributed 僅連結目標變更非內容搬移），無「### 待分流」。

## 2. C 類重譯要點（最易錯三件事）

1. **Introduction 段 4**：① 舊命述「無需改 code／research-to-live parity」已從 EN 刪除，譯文殘留即錯譯（殘留複驗 0 命中，僅譯註引號內歷史引文 1 處屬刻意保留）；② 主張方向不可反轉——新 EN 是「同 code 可跑」＋「live 仍引入差異」的但書結構，非「完全等價」；③ 六差異面清單（venue／傳輸／時序／持久化／外部活動／對帳（reconciliation））逐項與已對齊 live.md「回測與 live 差異」節 bullet 一一對應，順序不變。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| inline capacity | 行內容量 | 本頁 OrderBookDepth 列描詞（EN "with inline capacity for ten levels"）；struct 行內儲存語境，dst.md「行內 `// dst-ok`」先例同形不同語境——建議 glossary 評估收錄 |
| blockchain wallet | 區塊鏈錢包 | 區塊鏈＝C 詞既有；組合詞自然化，accounting.md :28/:71 先例，列此備查 |

## 4. 待分流清單

**無**。EN 側無整節消失；Distributed 的 catalog 連結改指新頁 `data/catalog.md` 屬路徑變更，EN 內容本頁未搬移（data/index.md 的「EN 去向」暫存譯文屬 data-index 頁工單範圍，本頁不觸）。

## 5. 未涵蓋變更

**零**。EN@55c0e82053 全部 19 個文件標題（1 個 `#`、14 個 `##`、4 個 `###`）皆已譯出且 1:1 對應（zh 另加導讀／正文／譯註 3 個 corpus 慣例節，`grep -cE "^#{1,4} "` EN=19、zh=22）；inline backtick token 集合 diff EN-only=0（zh-only 僅檔頭 hash/blob、譯註 mosaic 路徑與 `crates/`、`crates/data` 既有引用）；數字逐字核對（時間戳範例 `2024-01-05T15:30:45.123456789Z`、UUID 範例、`8-4-4-4-12`、精度表 i128/u128/i64/u64 與 16/9 位、極值 17,014,118,346,046／34,028,236,692,093／9,223,372,036／18,446,744,073、TIF 七枚、order 九型、BarAggregation 十八法、PriceType 四項、帳戶六配置）皆照舊未動；RFC 3339／RFC 9562 外部連結照舊。

## 6. 驗證輸出節錄（2026-10-18）

- `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` → `[OK] link_check: 1832 link(s) all resolve`，exit=0（corpus 全綠；含本頁新增 live.md 錨點與 data/catalog.md 兩連結）。
- `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` → `[OK] term_gate: 319 strict B-pairs, 0 bare occurrences`，exit=0（corpus 全綠 ⇒ **本頁 0 findings**，硬要求達成）。
- 殘留複驗：`rg "OrderBookDepth10|無需改 code|市場數據|每邊固定|執行 對帳|Python 綁定"` → 1 命中＝譯註首條「無需改 code」歷史引文（引號內描述舊 EN，刻意保留）；其餘 0。
- 硬 gate `--drift --en-ref` 依派工禁跑（工作樹 dirty 亦 fail-closed）；提交後由主 session 統一驗。

## 7. 並行變更聲明

工作期間 working tree 另有多頁未提交修改（W2a 批次遺留與本輪並行工單，`git status` 所見 concepts/ 多檔 M 狀態），均非本工單觸碰；本工單僅改 `ai-analysis/docs-zh/concepts/overview.md` 與本 receipt。gate 計數解讀：link_check 1832／term_gate 319 詞對皆 corpus 總值（含並行頁面貢獻），本頁隔離判定＝兩 gate 輸出無任何 overview.md 條目、殘留 rg 僅譯註歷史引文 1 命中。

## 8. 模板反饋（含譯註改寫說明）

- 派工預告的 order_book_depth10 殘留項：本輪 diff 觸及該行（EN 清單列改名），已順手改正為 `OrderBookDepth`＋新敘述——追蹤項就此收束，無待辦遺留。
- 譯註首條改寫：舊條以「research-to-live 一致性是 v2 核心價值主張」為背景支撐 mosaic 四端等價約束；本輪 EN 將該主張弱化（同 code 可跑＋六面差異但書），舊條若不改將以本頁名義背書一個 EN 已撤回的宣稱——改寫後明示引用邊界應改依 live 頁差異節。
- 無其他模板反饋；單頁工單流程（分類→套用→雙 gate→receipt）本輪無阻礙。
