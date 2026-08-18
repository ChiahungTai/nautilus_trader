# NT v2 docs-zh 翻譯術語表（glossary）

> 全 corpus 統一譯名依據。翻譯前必讀；**新術語先入表再用**（衝突時改文檔不改表）。
> 三類規則沿襲 [afml glossary](../../mlfinlab/ai-analysis/afml/glossary.md)（mlfinlab repo）：**A 保留英文** · **B 中譯＋每次全形括注**（「譯名（English term）」，含標題與表格）· **C 自然化中譯**（不括注）。zh-TW 用語優先。

## 翻譯決策原則

1. 同一英文詞全 corpus 只用一個處理方式與譯名（本表唯一權威）
2. **機械規則（A 類上級）**：任何 Rust/Python **型別名、函數名、方法名、欄位名、crate 名、config 鍵**（大駝峰或蛇形，如 `MessageBus`、`on_bar`、`venue_order_id`、`nautilus-common`）一律保留原文，不逐列於詞表
3. 三類歸屬判準：① 高頻 jargon、zh quant 社群慣用英文 → A ② 中頻域詞、EN 對照有助回查 → B ③ 已完全中文化 → C
4. **機械驗收 gate**（同 afml）：A 類出現該詞中譯 = finding；B 類裸譯名（無「（English）」括注）= finding；C 類出現括注 = finding；**longest-match-first**（先剝除較長複合詞再查組成詞）

## A. 保留英文（不翻譯）

| EN | 說明 |
|----|------|
| bar / bars | OHLCV 聚合單位（afml 慣例：不譯「棒」） |
| tick / quote tick / trade tick | 逐筆數據 |
| order book | 訂簿（與 `OrderBook` 型別一致，保留英文） |
| actor | NT 元件模型核心詞（`Actor`） |
| strategy | （`Strategy`） |
| venue | 交易場所（保持英文——與 `Venue` 型別族群一致；prose 首現可括注「venue（交易場所）」一次） |
| catalog | 資料目錄（`ParquetDataCatalog` 語境） |
| live | 即時執行環境形容詞（live execution / live trading 中的 live 保留；名詞環境見 B「即時交易（live trading）」）|
| sandbox | 沙箱環境（保留） |
| emulated / emulation | 訂單模擬機制（`OrderEmulator` 語境） |
| reconciliation | 對帳（保留——`Reconciliation` 型別語境高頻） |
| PyO3 / maturin / cargo / crate / trait | Rust 生態詞 |

## B. 中譯＋每次括注

| EN | 譯名 |
|----|------|
| message bus | 訊息匯流排（message bus） |
| domain-driven design | 領域驅動設計（domain-driven design） |
| event-driven | 事件驅動（event-driven） |
| ports and adapters | 埠與轉接器（ports and adapters） |
| crash-only design | 崩潰即恢復設計（crash-only design） |
| publish/subscribe | 發布/訂閱（publish/subscribe） |
| order | 委託（order） |
| position | 部位（position）（afml 慣例繼承） |
| fill | 成交（fill） |
| instrument | 金融商品（instrument） |
| execution engine | 執行引擎（execution engine） |
| data engine | 資料引擎（data engine） |
| risk engine | 風控引擎（risk engine） |
| backtesting | 回測（backtesting）——作為過程/方法論時；「跑一個 backtest」名詞語境用 C 類「回測」 |
| handler | 處理器（handler）（如 `on_bar` handler） |
| callback | 回呼（callback） |

## C. 自然化中譯（不括注）

| EN | 譯名 |
|----|------|
| backtest（名詞） | 回測 |
| node | 節點 |
| engine（泛指） | 引擎 |
| cache | 快取（泛指快取機制時；指 `Cache` 型別依機械規則保留原文） |
| subscribe / unsubscribe | 訂閱／退訂 |
| request | 請求 |
| config / configuration | 配置 |
| logger / logging | 日誌 |
| component | 元件 |
| account | 帳戶 |
| commission / fee | 手續費 |
| slippage | 滑價 |
| latency | 延遲 |
| throughput | 吞吐量 |
