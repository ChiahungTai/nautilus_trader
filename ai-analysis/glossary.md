# NT v2 docs-zh 翻譯術語表（glossary）

> 全 corpus 統一譯名依據。翻譯前必讀；**新術語先入表再用**（衝突時改文檔不改表）。
> 三類規則沿襲 [afml glossary](../../mlfinlab/ai-analysis/afml/glossary.md)（mlfinlab repo）：**A 保留英文** · **B 中譯＋每次全形括注**（「譯名（English term）」，含標題與表格）· **C 自然化中譯**（不強制括注；罕見詞首現括注為許可的輔助——出現括注不構成 finding）。zh-TW 用語優先。

## 翻譯決策原則

1. 同一英文詞全 corpus 只用一個處理方式與譯名（本表唯一權威）
2. **機械規則（A 類上級）**：任何 Rust/Python **型別名、函數名、方法名、欄位名、crate 名、config 鍵**（大駝峰或蛇形，如 `MessageBus`、`on_bar`、`venue_order_id`、`nautilus-common`）一律保留原文，不逐列於詞表
3. 三類歸屬判準：① 高頻 jargon、zh quant 社群慣用英文 → A ② 中頻域詞、EN 對照有助回查 → B ③ 已完全中文化 → C
4. **機械驗收 gate**（同 afml）：A 類出現該詞中譯 = finding；B 類裸譯名（無「（English）」括注）= finding；C 類出現括注 ≠ finding（不強制括注——罕見詞首現括注為許可的輔助）；**longest-match-first**（先剝除較長複合詞再查組成詞）
5. **碰撞詞為 advisory**：B 類詞的中譯若與日常中文同形（配置/回測/證明/確認/拒絕/駁回/介面/權限/清理/入口/出口/即時/主題/產物/摘要/世代/停損/停利/參考——`term_gate.py` 的 SKIP_ZH 清單為準），機械 gate 跳過、人工把關；標題行豁免（複合形式）

## A. 保留英文（不翻譯）

| EN | 說明 |
|----|------|
| bar / bars | OHLCV 聚合單位（afml 慣例：不譯「棒」） |
| tick / quote tick / trade tick | 逐筆數據 |
| order book | 訂簿（與 `OrderBook` 型別一致，保留英文）——prose 一律保留英文「order book」／「book」，中譯「訂簿」不用於譯文正文（2026-10-18 家族調和裁定：corpus 保留英文 439 處 vs「訂簿」80 處，dg 家族舊用形已回退；「訂簿」僅存於 B 詞複合「暗訂簿（dark book）」與各頁 A 類宣告譯註） |
| actor | NT 元件模型核心詞（`Actor`） |
| strategy | （`Strategy`） |
| venue | 交易場所（保持英文——與 `Venue` 型別族群一致；prose 首現可括注「venue（交易場所）」一次） |
| catalog | 資料目錄**型別語境**（`ParquetDataCatalog`、`catalog` API 名）保留；prose「資料目錄（data catalog）」為 B 類 |
| live | 即時執行環境形容詞（live execution / live trading 中的 live 保留；名詞環境見 B「即時交易（live trading）」）|
| sandbox | 沙箱環境（保留） |
| demo / paper / paper trading | 帳戶環境語境（demo account / paper account / sandbox paper trading）保留 |
| emulated / emulation | 訂單模擬機制（`OrderEmulator` 語境） |
| reconciliation | ——（已改 B 類，見下表） |
| PyO3 / maturin / cargo / crate / trait / FFI / panic / abort | Rust 生態詞 |
| kernel | `NautilusKernel` 語境（核心組件名） |
| runtime | 名詞/形容詞保留（at runtime 副詞語境譯「執行時」） |
| async / task / future / channel / MPSC / worker / handle / throttler | Rust 併發生態詞（技術名語境保留，如 async runtime、`async fn`；**一般形容詞語境自然化「非同步」**，如非同步網路、非同步 I/O——同 runtime 條目的語境先例） |
| guard / hook / wire / stub / spec / builder / client / production / payload / metadata / fence / typestate | 框架與生態詞（`ActorRef` guard、Strategy hook、wire enums、`.pyi` stub、bon builder、adapter client 等） |
| market-by-order / market-by-price | 資料模態術語（L3/L2） |
| maker / taker / BBO / tearsheet | 微結構與報表生態詞 |
| factory / mock / nonce / dry-run / happy path / harness / fuzz target / codec / feed / pipeline / slug / doctest / profile / governor / unwind / wrangler / record batch / delta | 測試與協定生態詞（factory 依 `concepts/rust.md` 先例保留，全 corpus 統一不用「工廠」；delta=訂簿增量語境） |
| greeks / docstring / front matter / GIL / wheel / sdist / shebang / kebab-case / snake_case / tick scheme / quanto / soak / trace / figure / tracing / tracing subscriber / schema / ATM（at-the-money，價平） | 生態專名（Sigstore／cosign／SBOM／markdownlint／ATX／MDX 等 OSS 專名同此規則） |
| debug build | 對稱 release build 條目保留英文 |
| sink / keepalive | 網路生態詞 |
| book / order book deltas | 訂簿語境——prose 保留英文 book（同 order book 條 2026-10-18 家族調和裁定） |
| workspace / release build / node runner | Rust/部署生態詞 |
| quote / trade | tick 資料族（`QuoteTick`/`TradeTick`） |
| out-of-tree / in-tree | 樹外／樹內 adapter（保留英文；prose 首現括注一次，如「樹外（out-of-tree）adapter」） |
| oracle / pool / profiler | conformance 節證據來源與 DeFi 訂閱語境（spec_data_testing／adapters.md 先例；oracle 不譯「預言機」） |
| no-op | 空操作語境保留原文（rust.md 先例；message_bus 訂閱與 environment_setup 等多處沿用） |
| GitHub alert / blockquote | Markdown 樣式生態詞（GitHub 告警語法與引用塊，保留英文；markdown_style 與 docs 譯註先例） |
| sentence case / Title Case / PascalCase | 排版與命名大小寫風格詞（保留英文；docs、releases、coding_standards、rust 多頁先例） |
| migration tables | v2 migration 文檔語境保留英文（coding_standards 先例；adapters「遷移記錄」為 tracking record 不同語境，不混用） |
| CodSpeed | 效能基準 OSS 平台專名（benchmarking 語境；Criterion／iai／Cachegrind 同族先例保留英文） |
| swap（CFD swap 語境） | 隔夜融資費率模組家族名保留英文（CFD swap module；「掉期」「換匯」易歧義不採——simulation-modules 與 behavioral_models 先例）；crypto_perpetual「永續交換合約（perpetual swap）」為同族複合先例 |
| eager task factory | asyncio API 概念保留英文（`asyncio.eager_task_factory` 家族；python_adapters 頁） |
| manifest / cdylib / alpha | Rust 產物與版本生態詞（Cargo manifest、cdylib crate type、早期 alpha 版語境——plugins 與 security 及 architecture 等頁保留英文） |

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
| control plane | 控制平面（control plane） |
| time-in-force | 有效時間（time-in-force） |
| iceberg | 冰山單（iceberg） |
| contingency order | 連動委託（contingency order）（OCO/OUO/OTO 家族） |
| market making | 造市（market making） |
| liquidity side | 流動性方向（liquidity side） |
| value type | 值型別（value type）（NT 固定點型別語境：Price/Quantity/Money） |
| precision mode | 精度模式（precision mode） |
| data catalog | 資料目錄（data catalog） |
| reconciliation | 對帳（reconciliation） |
| quality attribute | 品質屬性（quality attribute） |
| environment context | 環境情境（environment context） |
| fail-fast | 快速失敗（fail-fast） |
| data integrity | 資料完整性（data integrity） |
| invariant | 不變量（invariant） |
| messaging pattern | 訊息傳遞模式（messaging pattern） |
| request/response | 請求/回應（request/response） |
| point-to-point | 點對點（point-to-point） |
| graceful shutdown | 優雅關閉（graceful shutdown） |
| supervisor | 監督器（supervisor） |
| backing store | 後備儲存（backing store） |
| event store | 事件儲存（event store） |
| topic | 主題（topic）（msgbus 語境） |
| notional | 名目金額（notional） |
| PnL | 損益（PnL） |
| exposure | 曝險（exposure） |
| mark price | 標記價格（mark price） |
| execution report | 執行回報（execution report） |
| depth snapshot | 深度快照（depth snapshot） |
| order flow | 委託流（order flow） |
| registry | 登錄表（registry） |
| thread-local | 執行緒區域（thread-local） |
| undefined behavior | 未定義行為（undefined behavior） |
| feature flag | 功能旗標（feature flag） |
| binding | 繫結（binding） |
| facade | 門面（facade） |
| allocator | 配置器（allocator） |
| heap | 堆積（heap） |
| hot loop | 熱迴圈（hot loop） |
| resident memory | 常駐記憶體（resident memory） |
| system boundary | 系統邊界（system boundary） |
| high-assurance | 高保證（high-assurance） |
| ownership | 所有權（ownership）（Rust 語境；2026-10-17 批次二起全 corpus 統一此形） |
| property test | 屬性測試（property test） |
| fuzzer | 模糊測試器（fuzzer） |
| backtest-live parity | 回測-live 一致性（backtest-live parity） |
| acknowledgment | 確認（acknowledgment） |
| assurance-driven engineering | 保證驅動工程（assurance-driven engineering） |
| portfolio（泛指概念） | 投資組合（portfolio）——指涉 NT 元件 `Portfolio` 時依機械規則保留原文 |
| macro | 巨集（macro） |
| matching engine | 撮合引擎（matching engine） |
| market order | 市價委託（market order） |
| live trading | 即時交易（live trading）——名詞語境；形容詞 live 依 A 表保留 |
| bid-ask spread | 買賣價差（bid-ask spread） |
| client order ID | 客戶端委託 ID（client order ID） |
| chunk | 分塊（chunk）／分塊大小（chunk size） |
| builder pattern | builder 模式（builder pattern） |
| requote | 重新報價（requote） |
| design by contract | 合約式設計（design by contract） |
| soundness | 健全性（soundness）（Rust 語境） |
| provenance | 溯源（provenance）（指標語境）；execution 終態語境譯「來源（provenance）」（orders 狀態表等終態查詢面，與 execution 索引與政策頁成稿一致）——「來源」日常中文同形，人工把關，不入機械 gate |
| seam | 接縫（seam） |
| fixture | 夾具（fixture）（測試語境） |
| hash-flooding | 雜湊洪水（hash-flooding） |
| discriminant | 判別值（discriminant）（Rust enum 語境） |
| egress / ingress | 出口（egress）／入口（ingress） |
| purge | 清除（purge）——僅 cache API 語境（鄰近 `cache.purge()` 等 code 時）；trigger「清除」為自然化動詞，機械 gate 跳過 |
| envelope | 信封（envelope）（msgbus 自訂資料 JSON 外殼） |
| autotrim | 自動修剪（autotrim）（Redis 串流） |
| correlation ID | 關聯 ID（correlation ID） |
| fill model | 成交模型（fill model）——機械詞對錨定形；corpus 主流形為 fill 內嵌複合「成交（fill）模型（fill model）」（fill-models 與 fill-prices 等 6 頁 2026-10 批次成稿，後續頁沿用內嵌形）；dst.md 標題原錨定形與 run_rust_backtest 兩處縮形已對帳統一為內嵌形 |
| aggressor / aggressor side | 主動方（aggressor）／主動方（aggressor side） |
| passive side | 被動方（passive） |
| resting order | 掛單（resting order） |
| queue position | 佇列位置（queue position） |
| displayed size | 顯示量（displayed size） |
| inflight | 在途（inflight） |
| look-ahead | 前視（look-ahead） |
| golden output | 黃金輸出（golden output） |
| funding / funding rate | 資金費用（funding）／資金費率（funding rate） |
| top of book | 最佳報價層（top of book） |
| price increment | 價格最小變動單位（price increment）（prose 語境） |
| conformance | 符合規範（conformance） |
| symbol | 代號（symbol）（venue symbol 語境，非「符號」） |
| mass status / mass cancel | 大量狀態（mass status）／大量取消（mass cancel） |
| fuzzing / differential fuzzing | 模糊測試（fuzzing）／差分模糊測試（differential fuzzing） |
| hot path | 熱路徑（hot path） |
| tombstone | 墓碑（tombstone） |
| fail closed | 失敗封閉（fail closed） |
| cancel-replace | 取消重送（cancel-replace） |
| epoch | 世代（epoch）（連線世代語境，僅首現括注） |
| stop order | 停損單（stop order） |
| take-profit / stop-loss | 停利（take-profit）／停損（stop-loss） |
| open order | 未成交委託（open order） |
| limit order | 限價委託（limit order） |
| smoke test / smoke run | 煙霧測試（smoke test） |
| aggressive / passive price | 主動價（aggressive）／被動價（passive）——order 形容詞語境自然化為「主動／被動」不括注 |
| memory leak | 記憶體洩漏（memory leak） |
| wall-clock | 掛鐘（wall-clock） |
| typed publish | 型別化發布（typed publish） |
| teardown | 清理（teardown） |
| gate | 閘門（gate） |
| ambient non-determinism | 環境性非確定性（ambient non-determinism） |
| entitlement | 權限（entitlement） |
| double free | 雙重釋放（double free） |
| sentinel | 哨兵值（sentinel） |
| opaque pointer | 不透明指標（opaque pointer） |
| exactly-once | 恰好一次（exactly-once） |
| dereference | 提領（dereference） |
| target triple | 目標三元組（target triple） |
| message immutability | 訊息不可變性（message immutability） |
| dead-letter | 死信（dead-letter） |
| flamegraph | 火焰圖（flamegraph） |
| fingerprint | 指紋（fingerprint） |
| single source of truth | 單一真相來源（single source of truth） |
| metadata | 詮釋資料（metadata）——zh-TW 標準譯法；code 內欄位名依機械規則保留 |
| implied volatility | 隱含波動率（implied volatility） |
| open interest | 未平倉量（open interest） |
| numeraire | 計價單位（numeraire） |
| liquidation | 強制平倉（liquidation） |
| imbalance bars / runs bars | 失衡 bar（imbalance bars）／連續 bar（runs bars）（afml 家族詞） |
| stop-market / stop-limit / market-to-limit order | 停損市價委託（stop-market order）／停損限價委託（stop-limit order）／市價轉限價委託（market-to-limit order） |
| market-if-touched / limit-if-touched order | 觸價市價委託（market-if-touched order，MIT）／觸價限價委託（limit-if-touched order，LIT） |
| trailing-stop-market / trailing-stop-limit order | 追蹤停損市價委託（trailing-stop-market order）／追蹤停損限價委託（trailing-stop-limit order） |
| parent / child / sibling / linked order | 父委託（parent order）／子委託（child order）／兄弟委託（sibling order）／連結委託（linked order） |
| entry / exit order | 進場委託（entry order）／出場委託（exit order）（bracket 語境） |
| release | 釋出（release）（emulation 釋出、execution algorithm 數量釋出與 OTO 父單釋出子單語境；資源釋放為「釋放」） |
| trailing offset | 追蹤偏移（trailing offset） |
| activation price | 啟動價格（activation price）——不用「激活」 |
| basis point | 基點（basis point） |
| touch price | 觸價（touch price） |
| active local | 本地活躍（active local） |
| fill correction | 成交修正（fill correction） |
| base / quote / cost currency | 基準貨幣（base currency）／計價貨幣（quote currency）／成本貨幣（cost currency） |
| peak quantity | 峰值數量（peak quantity） |
| aggregate handler | 彙總處理器（aggregate handler） |
| reopen | 重開（reopen）（`is_reopened` 語境） |
| rebate | 退佣（rebate） |
| lot size | 每手數量（lot size） |
| board size / board lot | 整股單位（board size／board lot） |
| selection / runner（betting 語境） | 投注選項（selection）／參賽方（runner） |
| event sourcing | 事件溯源（event sourcing） |
| high-watermark | 高水位（high-watermark） |
| snapshot anchor | 快照錨點（snapshot anchor） |
| sidecar | 邊車（sidecar） |
| fail-stop | 故障即停（fail-stop） |
| predecessor | 前身（predecessor）（recovery sealing 語境） |
| data marker / cursor snapshot / high-fidelity marker | 資料標記（data marker）／游標快照（cursor snapshot）／高保真標記（high-fidelity marker） |
| compaction | 壓實（compaction） |
| drawdown | 回落（drawdown） |
| equity curve | 權益曲線（equity curve） |
| Sharpe / Sortino ratio | 夏普比率（Sharpe ratio）／索提諾比率（Sortino ratio） |
| profit factor | 獲利因子（profit factor） |
| candlestick | K 線（candlestick） |
| heatmap | 熱力圖（heatmap） |
| isolated margin / cross margin | 逐倉（isolated margin）／全倉（cross margin） |
| mark-to-market | 逐日盯市（mark-to-market）——不用「按市值評價」「逐市價」 |
| pass-through | 透通（pass-through） |
| zero-crossing | 零軸穿越（zero-crossing） |
| tolerance | 容差（tolerance） |
| synthetic fill | 合成成交（synthetic fill） |
| moneyness | 價內外（moneyness） |
| hysteresis | 遲滯（hysteresis） |
| extractor | 抽取器（extractor） |
| shock scenario | 衝擊情境（shock scenario） |
| cold path | 冷路徑（cold path） |
| filtered view | 過濾檢視（filtered view） |
| parity transform | 平價轉換（parity transform） |
| locked market | 鎖定市場（locked market） |
| zero-allocation | 零配置（zero-allocation）——記憶體語境，消歧 config 的「配置」 |
| expression engine | 數值運算式引擎（expression engine） |
| crossed | 交叉（crossed）（book 語境）——日常「交叉引用」同形，人工把關 |
| ladder | 階梯（ladder）（book 語境）——「機制階梯」等自然化用法同形，人工把關 |
| index price | 指數價格（index price） |
| size increment | 數量最小變動單位（size increment） |
| strike | 履約價（strike） |
| forward price | 遠期價格（forward price） |
| throttling | 節流（throttling） |
| derivatives data | 衍生性商品資料（derivatives data） |
| cooldown | 冷卻期（cooldown） |
| release notes | 發布說明（release notes） |
| pre-release | 預發布（pre-release） |
| preflight | 預檢（preflight） |
| attestation | 證明（attestation） |
| hardening | 強化（hardening） |
| race condition | 競爭情況（race condition） |
| path traversal | 路徑遍歷（path traversal） |
| artifact | 產物（artifact） |
| digest | 摘要（digest） |
| trust root | 信任根（trust root） |
| drift | 漂移（drift） |
| transparency log | 透明日誌（transparency log） |
| reproducible builds | 可重現建置（reproducible builds） |
| symbology | 代號體系（symbology） |
| wrapper | 包裝器（wrapper） |
| process substitution | 程序替換（process substitution） |
| cache busting | 快取破壞（cache busting） |
| truthiness | 真值判定（truthiness） |
| type hint | 型別提示（type hint） |
| free function | 自由函式（free function） |
| trailing comma | 尾端逗號（trailing comma） |
| surface | 介面（surface） |
| eager / lazy | 即時（eager）／惰性（lazy） |
| materialize | 物化（materialize） |
| predicate | 判斷述詞（predicate） |
| denied / denial | 拒絕（denied）——`OrderDenied` 語境（風控本地否決）；rejection 泛指形同譯「拒絕」（design_principles 先例，非 venue 駁回語境） |
| rejected / rejection | 駁回（rejected）——`OrderRejected` 語境（venue 端否決）；兩者為 NT 的刻意區分 |
| primary order | 主委託（primary order）（OTO 母單） |
| spawned order | 衍生委託（spawned order） |
| execution algorithm | 執行演算法（execution algorithm） |
| overfill | 超額成交（overfill） |
| display quantity | 顯示量（display quantity）（displayed size 家族） |
| queue pressure | 佇列壓力（queue pressure） |
| bracket order | bracket 委託（bracket order） |
| host / guest | 宿主（host）／客端（guest）（插件語境） |
| order list | 委託清單（order list） |
| void | 作廢（void）（fill voided 家族） |
| Tutorial / How-to guide / Explanation / Reference | Divio 文件四類型：教學（Tutorial）／操作指南（How-to guide）／解說（Explanation）／參考（Reference）——「解說」子字串會誤中「註解說明」類日常複合（「參考」已入 SKIP_ZH 而「解說」未入），此類複合以句式改寫避開（python 頁先例），人工把關 |
| curate / curated | 編整（curate） |
| admonition | 提示區塊（admonition） |
| companion test | 配套測試（companion test） |
| socket transport state | socket 傳輸狀態（socket transport state） |
| external order | 外部委託（external order） |
| residual fill | 殘餘成交（residual fill）——EN 異名 remainder-fill rule（fill-models 頁 EN 用語）同指本詞對，譯文統一「殘餘成交（residual fill）規則」 |
| conditional order | 條件單（conditional order） |
| allocation | 配置（allocation）（allocator 家族） |
| thematic break | 主題分隔線（thematic break） |
| reference-style link / inline link / alt text | 參考式連結（reference-style link）／行內連結（inline link）／替代文字（alt text） |
| liveness | 活性（liveness） |
| jitter | 抖動（jitter） |
| redaction | 去識別化（redaction） |
| mutual TLS | 雙向 TLS（mutual TLS） |
| durable | 持久（durable）——**僅遞送語義首現括注**（與 C 類「持久化（persistence）」同形，故不入機械 gate） |
| availability edge | 可用性邊（availability edge） |
| loopback | 回送（loopback） |
| burst | 叢發（burst） |
| inventory | 庫存（inventory）——accounting 與 reconciliation 語境（放空檢查的資產可用性把關） |
| contingent exit | 連動出場委託（contingent exit）（accounting 語境） |
| detached snapshot | 分離快照（detached snapshot）（accounting 語境；portfolio 層級） |
| refused | 拒送（refused）——execution algorithm 提交前拒收；reconciliation「refused fill」同源 |
| late fill | 遲到的成交（fill）——execution algorithm 語境；與「遲到的確認（acknowledgement）」同構 |
| companion trades | 伴隨交易（companion trades）（reconciliation 快照新鮮度語境） |
| bundled fills | 綁送成交（fill）——reconciliation 重放缺口語境 |
| hosted runs | 託管執行（hosted runs）（提交恢復語境） |
| flat | 空倉（flat）——對帳與執行域；code 識別字 FLAT 依機械規則保留原文形態不入表 |
| execution-client origin | 執行客戶端來源（execution-client origin）（reconciliation write-once 繫結語境） |
| string interning | 字串駐留（string interning） |
| resident set | 常駐集（resident set）（有別於 B 詞「常駐記憶體（resident memory）」） |
| quiescent point | 靜默點（quiescent point） |
| out-of-line | 行外（out-of-line）（模組宣告語境） |
| module root | 模組根（module root） |
| session token | 工作階段權杖（session token） |
| barrier | 屏障（barrier）（strategy 啟動語境） |
| full-history order | 全歷史（full-history）委託（order） |
| fill window | 成交（fill）窗口 |
| reentry / synchronous reentry | 同步重入（synchronous reentry）——「重入」單獨動詞語境（rust.md「可重入」）自然化，不入機械 gate |
| nested fan-out | 巢狀扇出（nested fan-out） |
| calendar timer | 日曆計時器（calendar timer） |
| span string | span 字串（span string）（`set_timer_zoned()` interval 參數語境） |
| managed stop | 管理式停止（managed stop） |
| keyword-only | 僅限關鍵字（keyword-only） |
| market exit | 市場退出（market exit） |
| transcript | wire 記錄（transcript）——spec 語境；testing 頁日誌逐字記錄語境保留英文不譯 |
| fresh-process proof | 跨新程序證明（fresh-process proof） |
| command-failure taxonomy | 指令失敗分類（command-failure taxonomy）（adapters.md「指令失敗的分類」為描述性自然化同義形） |
| half-close | 半關閉（half-close） |
| dead-peer detection | 死對端（dead peer）偵測 |
| managed exit | 受管出場（managed exit）（提交恢復語境） |
| percent-encode | 百分號編碼（percent-encode） |
| dark book | 暗訂簿（dark book） |
| preimage | 原像（preimage）（Polymarket hash 驗證語境） |
| stream processor | 串流處理器（stream processor）——adapters.md「串流處理器（handler）」為 handler 語境同形 |
| variable-depth snapshot | 可變深度快照（depth snapshot）——括注沿 depth snapshot 詞對（depth-10 之後繼詞） |
| option-chain reference price | 選擇權鏈參考價格（option-chain reference price） |
| spread combo | 價差組合（spread combo） |
| pure function | 純函數（pure function） |
| fast kernel | 快速核心（fast kernel） |
| shared catalog | 共享工具目錄（shared catalog）——工程工具釘選語境（有別於 B 詞「資料目錄（data catalog）」） |
| trader-scoped caching | 以 trader 為範圍的快取（trader-scoped caching） |
| backdated | 回填日期（backdated） |
| inconclusive | 結論不明（inconclusive）——spec 測試判讀語境 |
| account-wide | 帳戶級（account-wide）——cancel_all 範圍語境；保證金彙總語境沿 accounting 成稿自然化「帳戶整體」（C 表既有） |
| execution spawn | 執行衍生群組（execution spawn）（`exec_spawn_id` 綁聚主委託與衍生委託群組；orders 進階頁 child lifecycle 語境） |
| wing | 價外翼（wing）（`OptionSideFilter` 選擇權履約價（strike）篩選語境） |
| reversal accounting | 反轉會計（reversal accounting）（positions 部位會計語境——部位數量翻轉跨向時均價與報酬率重置而已實現損益（PnL）保持累計；reconciliation 語境的對應家族是翻轉情境（flip case），非本詞） |
| fire-and-observe | fire-and-observe（送出後觀察）（live 與 actors 的 socket 重連 API 語境；EN 詞保留＋中文語義括注形） |
| runtime conformance contract | runtime 符合規範（conformance）合約（runtime conformance contract）（design_principles 與 runtime_conformance 頁域——後者為題名與全頁主詞） |
| callback dispatch contract | 回呼（callback）派發合約（callback dispatch contract）（回呼成分逐次括注；design_principles 語境） |
| failure containment | 失敗圍堵（failure containment）（設計原則語境；有別於失敗封閉（fail closed）與故障即停（fail-stop）） |
| settlement point | 結算點（settlement point）（回測命令結算時序語境） |
| inbound leg | 入站側（inbound leg）（sandbox 延遲模型語境；「入站」單獨形自然化不括注；與入口（ingress）不同族） |
| execution channel | 執行通道（execution channel）（runner 命令通道語境；channel 單獨沿用 A 詞生態詞） |
| annotated tag | 標註 tag（annotated tag）——git 術語；tag 沿 releases 頁慣例保留英文，簽署形 signed annotated tag 屬同一詞對 |
| promotion on close | 關閉時升級（promotion on close）——Feather session 關閉之際升級為 Parquet 的 catalog 預設行為；`promote_on_close` 參數名依機械規則保留 |
| non-disjoint | 非不相交（non-disjoint）——catalog 拒絕 `ts_init` 區間重疊的理由；與 data/index.md 重疊保護 `OSError` 同族 |
| trade budget | L1 trade 預算（trade budget）——L1 流動性消耗語境（每筆 trade 一份新預算）；恢復預算與重試預算等其他「預算」用法不入此詞對 |
| rebase | 重定基準（rebase）——book 快照或 `BookDepth` 替換後佇列位置（queue position）的重基準語境；與 git rebase 無關 |
| admission order | 受理順序（admission order）——adapter 自訂 client 的命令執行順序語境；此 order 為先後順序義，與委託（order）同形異義 |
| send-or-reject | 送出否則駁回（send-or-reject）——execution client 提交合約語境（送出（send）不成即駁回）；「合約」自然化跟隨 |
| frictionless baseline | 無摩擦基準（frictionless baseline）（零費率等明確摩擦配置的回測對照語境；apis-and-runs 頁） |
| input ownership | 輸入所有權（input ownership）（ownership 家族；Python 資料載入語境的 bold 標籤複合形，apis-and-runs 頁） |
| unrestricted settlement | 不受限結算（unrestricted settlement）（回測命令結算時序語境，與結算點（settlement point）同族；bar-execution 頁） |
| hard line break | 硬換行（hard line break）（Markdown 規格詞；markdown_style 頁） |
| exact precision | 精確精度（exact precision）（DeFi 建置委託欄位驗證語境，與精度模式（precision mode）家族相鄰；fill-prices-and-matching 頁） |
| behavioral models | 行為模型（Behavioral models）（模型表示與派發頁域；concepts 索引與 architecture 及 design_principles 三處成稿先例） |
| gross | 毛額（gross）（`OrderUpdated.quantity` 申報與部位價值查詢語境；order_fill_voided 起用譯法） |
| modulo | 模除（modulo）（synthetics 運算子語境） |
| imperative mood | 祈使語氣（imperative mood）（docstring 與 commit 主旨的語氣規範語境；「祈使句」為自然化同族形） |
| indicative mood | 陳述語氣（indicative mood）（Rust 文件註解語氣規範語境，與祈使語氣（imperative mood）對舉） |
| fee model | 手續費模型（fee model）（v2 費率歸屬語境——回測與沙箱由模型計算；live 來自 venue 成交（fill）） |
| protection price | 保護價（protection price）（order_updated `protection_price` 欄位語境；派生形「計算保護價」沿「計算保證金（calculated margin）」構詞自然化並逐次括注） |
| re-close | 重新結案（re-close）（order_canceled 語境；與 order_updated「以 `FILLED` 結案」的結案句式同族；Rust 對應 `CancelAction::RecloseAfterFill`） |
| FX rollover / triple-roll | FX 展期（rollover）／三倍展期（triple-roll）——roll 詞族分流：期貨 roll 譯「轉倉」（C 表多詞列）；FX 語境譯「展期」；記帳日期（booking date）隨本詞對（C 表） |
| coordinated shutdown | 協調式關閉（coordinated shutdown）（live 事件迴圈掌管語境＋python 頁 run API 表格） |
| control surface | 控制介面（control surface）（python 頁主詞；rust 頁跨執行緒形 cross-thread control surface 同詞對括注）——「介面」單獨形為 SKIP_ZH 詞，本詞對為複合形仍機械把關 |


## C. 自然化中譯（不強制括注）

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
| deterministic | 確定性 |
| reinforcement learning | 強化學習 |
| bar aggregation | bar 聚合（bar 為 A 類 + 聚合自然化，不加括注） |
| adapter | adapter（生態慣用詞保留原文，同 crate 名族；架構模式名「埠與轉接器（ports and adapters）」為 B 類） |
| market data | 市場資料 |
| 關鍵路徑 / 溢位 / 下溢 / 序列化 / 反序列化 / 保證金 / 速率限制 / 有限狀態機 / 經紀商 / 區塊鏈 / 物件儲存 / 編排 | 自然化技術詞 |
| borrow | 借用（Rust 術語） |
| wiring | 接線（runtime wiring 語境） |
| constructor | 建構子 |
| state recovery | 狀態恢復 |
| documentation | 文件（「文檔集」為本 corpus 自稱慣例，不變） |
| 運作中 / 剩餘量 / 種子事件 / 翻轉情境 / 帳戶狀態 / 派發 | working／leaves（`leaves_qty` 語境）／seed event／flip case（＝position flip，上游同義改稱）／account state／dispatch |
| 線性 / 反向 / 賣權 / 買權 / 權利金 / 差價合約 / 現貨 / 合成 / 穩定幣 / 代幣化資產 / 日曆・垂直・跨商品價差 / 單調 / 種子 / 交錯 / 稽核 / 條目 / 勝率 / 直方圖 / 渲染器 / 主題 / 擔保品 / 淨額化 / 帳戶整體 / 投注金額 |
| 生命週期 / 開倉-平倉週期 / 結單 / 後備資料庫 / 參考計數 / 沖刷 / 直譯器 / 日誌輪替 / 日誌等級 / 特徵萃取器 / 原子計數器 / 封存週期（archive 動詞 2026-10-18 家族調和統一「封存」——reports 頁舊「歸檔」已收斂，event_sourcing／positions 家族基準形） |
| 轉倉 / 連續期貨 / 轉換（transition） / 段 / 回溯・前推 / 收益率曲線 / 持有成本 / 暖機 / 二元市場 / 美化列印 / 乘數 / 切片 / 後備 | roll／continuous future／transition／segment／backward・forward／yield curve／cost of carry／warm-up／binary market／pretty printing／multiplier／slice／fallback | lifecycle／open-close cycle／broker statement／backing database／reference counting／flush／interpreter／log rotation／log level／feature extractor／atomic counter／archived cycle |
| DST | 確定性模擬測試——僅首現括注（縮寫 DST 到處保留） | linear／inverse／put／call／premium／CFD／spot／synthetic／stablecoin／tokenized asset／calendar・vertical・inter-commodity spread |
| signal / custom data / replay / back-pressure / lookback window / bounded | 訊號／自訂資料／重放／背壓／回看窗口／有界 |
| queue（撮合語境） | 佇列 |
| latency model / margin model / simulated exchange | 延遲模型／保證金模型／模擬交易所（`LatencyModel` 等型別依機械規則保留） |
| intrabar / settle / settlement / exit-only / flatten | bar 內／結算／只出不進／出清 |
| 插件 / 回歸 / 效能基準 / 校驗和 / 列群組 / 再散布 / 供應商 / 儲存桶 / 效能剖析 / 觸發價 / 冪等 / 選擇權 | plug-in／regression／benchmark／checksum／row group／redistribution／vendor／bucket／profiling／trigger price／idempotent／options |
| 標準基準測試 / 共享基線 / 能力矩陣 / 啟動程序 / 回報（泛指 report） | canonical benchmark／shared baseline／capability matrix／bootstrap／report |
| 威脅模型 / 態勢（posture） / 可攜性 / 機密 / 破壞性變更 / 棄用 / Docker 映像檔 / 供應鏈 | threat model／posture／portability／secret／breaking change／deprecation／Docker image／supply chain |
| 退避 / 指數退避 / 心跳 / 重連 / 認證 / 配額 / 幀 / 定界 / 快照 / 整併 / 停牌 / 檔位 / 標的價格 / 資訊驅動 bar | snapshot／consolidate／halt／book level／underlying price／information-driven bars | backoff／heartbeat／reconnect／authentication／quota／frame／framing（幀＝protocol frame、定界＝訊息邊界——譯註中區分，正文自然化） |
| 衍生性商品 / 永續合約 / 選擇權鏈 / 選擇權 | derivative／perpetual／option chain／options |
| base asset | 基準資產（accounting 與執行語境，與 quote asset 對舉；instruments 與 portfolio 未對帳頁已自然化多處使用） |
| short-selling | 放空（accounting 模擬放空檢查語境；instrument_status「放空限制」等自然化複合已通行） |
| allowance | 寬限（進場均價精度語境；與既有自然化「寬限期（grace period）」同形） |
| lead-in | 引導語（rustdoc 條件句語境；rust.md 尚有一處裸用——待補注後升 B） |
| construction spacing | 建構間距（rustfmt 語境；rust.md 尚有一處裸用——待補注後升 B） |
| flow-control window | 流量控制視窗（HTTP/2 語境；networking.md 尚有裸用——待補注後升 B） |
| flap / flapping | 震盪（重連語境；options 頁「反覆震盪」為自然化同形） |
| backstop | 後盾（TCP keepalive 選項語境；apis-and-runs「以 catalog 為後盾」為自然化同形） |
| connector | 連接器（Hyper connector 語境自然化——networking receipt 建議） |
| episode | 事件段（order book 恢復／`BookSync` 語境＋positions 部位會計語境；adapters.md 多數已括注、尚有裸用——待補注後升 B） |
| push / pull | 推送／拉取（order book 恢復家族；與 git push／拉取式查詢等日常用法同形，自然化） |
| entry average | 進場均價（對帳回報語境；reconciliation/adapters 連結文字尚有裸用——待補注後升 B） |
| safety test | 安全測試（execution policies 正文自然化——receipt 建議） |
| zeroizing owner / redacting type | 會歸零的擁有者／具遮蔽能力的型別（憑證處理描述性譯法） |
| restatement / price restatement | 重述／價格重述（execution 語境；index.md 正文尚有裸用——待補注後升 B） |
| architectural style | 架構風格（architecture.md 正文一處裸用——待補注後升 B） |
| claimed path | 宣示路徑（DST 合約語境；dst.md 表格三處裸用——待補注後升 B；「宣示能力／已宣示輸入」家族沿 adapters.md 先例自然化） |
| broad cancellation path | 廣域取消路徑（`strategy_only=False` 語境；strategies.md 一處裸用——待補注後升 B） |
| handshake keys | 交握金鑰（dst.md 一處裸用——待補注後升 B；「交握」沿 networking.md 先例自然化） |
| lane | 車道（smoke 車道，CI matrix 語境；dst.md 一處裸用——待補注後升 B） |
| churn | 攪動（訂閱輪替壓力技術；spec_data_testing 兩處裸用——待補注後升 B） |
| in-band / in-band verification | 帶內／帶內驗證（spec_data_testing 導讀一處裸用——待補注後升 B） |
| deregistered | 除籍（actor 生命週期語境；spec_data_testing 一處裸用——待補注後升 B） |
| retirement | 退役（元件／actor／session 生命週期語境；已對帳頁多處自然化——retired instructions 家族隨 benchmarking 對帳一併自然化） |
| claim / active claim | 認領／作用中認領（外部委託認領語境，reconciliation／strategies 先例自然化；spec_exec_testing 一處「活躍認領」為分歧詞形，後續對帳統一） |
| execution client | 執行客戶端（泛指語境自然化；與 B 詞「執行客戶端來源（execution-client origin）」區分，`ExecutionClient` 型別依機械規則保留） |
| hosted（node／loop 形容詞） | 託管（與 B 詞「託管執行（hosted runs）」同源家族；host 名詞為 B 詞「宿主（host）」） |
| heartbeat timeout | 心跳逾時（networking／live 自然化先例） |
| feed idle timeout | Feed 閒置逾時（feed 為 A 詞） |
| cache database backing | 快取資料庫後備（live 頁自然化複合） |
| account isolation | 帳戶隔離（live 頁 admonition 標題自然化） |
| redirect | 重定向（HTTP 語境，不用「重新導向」；adapters／dst 先例自然化） |
| timestamp scale / skew | 時間戳尺度／偏斜（兩 spec 頁「時間戳尺度」節家族；偏斜自然化、導讀以「」引用節名） |
| nanosecond | 奈秒（全 corpus 自然化標準譯詞） |
| calculated margin / reported margin | 計算保證金／回報保證金（accounting 成稿譯名；accounting.md 尚各有一處裸用——待補注後升 B） |
| refinement seed | 精化種子（greeks.md 一處裸用——待補注後升 B；單詞「種子（seed）」已列自然化詞表） |
| trusted base | 信任基底（cargo cooldown 語境；environment_setup.md 兩處裸用——待補注後升 B） |
| spot commodity | 現貨商品（commodity.md 頁名慣例；未對帳頁 cfd／commodity／instruments index 裸用多處） |
| bound method | 綁定方法（Python 語境；message_bus.md 一處裸用——待補注後升 B） |
| one-shot | 一次性（spec_exec_testing 觸發語境逐次括注；與日常「一次性」one-time 同形，不入機械 gate） |
| tenor | 期限（收益率曲線年化期限軸；與 timeout／deadline 語境的「期限」同形，且「生命週期限定」「編譯期限制」含子字串，不入機械 gate） |
| instrument close | 金融商品（instrument）收盤（收盤自然化＋金融商品為 B 詞逐次括注——corpus 既有慣例，data/instrument_close.md） |
| root（symbology 語境） | 根代碼（root）（options 選擇權代號體系（symbology）語境；options.md 尚有兩處裸用——待補注後升 B） |
| virtual flip | 虛擬翻轉（virtual flip）（HEDGING ID 重用路由語境；positions.md 一處裸用——待補注後升 B；與「翻轉情境（flip case）」家族同源——reconciliation 語境即用 flip 形） |
| temporal integrity | 時序完整性（temporal integrity）（訊息不可變性語境；design_principles 正文已括注、譯註清單以 EN（ZH） 形列出——待補注後升 B） |
| activation criterion | 啟用準則（activation criterion）（佇列派發要求語境；design_principles 譯註清單裸用——待補注後升 B） |
| error surface | 錯誤介面（error surface）（預期失敗的明確介面語境；design_principles 譯註清單裸用——待補注後升 B；「介面」為 SKIP_ZH 同形詞） |
| fallible | 可失敗（自然化形容詞；「不可失敗」含其子字串——不入機械 gate，人工把關） |
| drain | 排空（佇列與關閉語境自然化動詞；corpus 多頁已通行，design_principles 首現括注屬頁內先例） |
| fan-out（單獨形） | 扇出（fan-out）（dst 與 adapters 尚有裸用——待補注後升 B；複合形「巢狀扇出（nested fan-out）」為 B 詞） |
| cascading | 級聯（cascading）（同時間戳命令結算語境；execution-flow 兩處裸用——待補注後升 B；「層級聯集」等詞含其子字串——人工把關） |
| literal match | 字面（literal）匹配（socket 端點過濾語境；「字面」日常中文同形——首現括注、後續自然化，不入機械 gate） |
| borrow conflict | 借用衝突（borrow conflict）（Rust 存取語境；借用（borrow）為 C 詞的複合自然化） |
| reentrancy diagnostics | 重入診斷（callback_dispatch 連結文字；「重入」沿 reentry 條自然化語境） |
| base class | 基底類別（base class）（zh-TW 標準譯法；rust.md Controller 語境首例） |
| version header | 版本標頭（version header）（allocator 註冊語境；「標頭」沿 networking 先例） |
| infallible accessor | 不可失敗存取器（infallible accessor）（`Access` 衝突時 panic 語境；「不可失敗」沿 developer_guide 先例） |
| lookup error | 查找錯誤（lookup error）（`Access` 變體語境；「查找」沿 cache 先例） |
| rollout | 上線（rollout）（部署語境自然化；design_principles「安全上線（rollout）」先例） |
| matching core | 撮合核心——與 B 詞「撮合引擎（matching engine）」對舉（emulated 與 trade-execution 頁先例） |
| Required / Preferred / Transitional | 必要（Required）／偏好（Preferred）／過渡（Transitional）——markdown_style 要求層級控制面標籤，頁內逐處括注；「必要」「偏好」與日常中文同形，不入機械 gate，人工把關 |
| liquidity hook | 流動性 hook（hook 依 A 詞保留 EN；fill-models 頁一處裸用——待補注後升 B） |
| fill-eligible / eligibility | 成交（fill）資格（名詞形）／符合資格（形容詞形）——fill-models 頁自然化成稿，後續頁沿用此對譯 |
| eligible liquidity | 合格流動性（custom fill model 回傳 OrderBook 語境；fill-models 頁自譯形） |
| exchange-routed | 經交易所路由（bar-execution 描述性譯法先例，後續頁同詞沿用此形） |
| qualifier／runtime 限定詞 | 限定詞（命名語境 `Live` 前綴；adapters 與 coding_standards 先例自然化——與「無限定詞祈使句」的文法語境同形，人工把關） |
| canonical path | 標準路徑（shell 頁系統工具表列名，一處裸用——待補注後升 B） |
| suppression | 抑制（ShellCheck 與 lint 名詞語境，shell 頁首現括注；一般動詞語境全 corpus 自然化不括注，不入機械 gate） |
| volume（bar 與 trade tick 資料語境） | 成交量（市場資料語境；fill quantity＝成交（fill）數量為不同概念——codex F1 裁定 2026-10-18） |
| tier | 層（tier）（tick scheme 價格層語境——instruments 頁首現括注、後續自然化；「層」單字與底層／層級等日常複合同形，不入機械 gate；betting 賠率語境沿「級距／檔位」變體，與 book level「檔位」不同義；2026-10-18 家族調和：回測群 EN level 語境原用「層級」已收斂為 book level「檔位」，EN tier 語境（fill-models「層級大小」等）不受影響） |
| price grid | 價格網格（tick scheme 語境，instruments 頁直譯先例） |
| price navigation | 價格導覽（`tick_scheme` 欄位用途語境，instruments 頁直譯先例） |
| data family / record family | 資料家族／記錄家族——`NautilusDataType`／`NautilusRecordType` 選擇器描述語（data/catalog 頁）；「資料家族」在 custom_data 與 funding_rate_update 等頁亦自然化使用 |
| leaf data directory | 葉層資料夾——data/index 舊譯沿用；同頁「葉層目錄」為同族縮形；避免與 B 詞「資料目錄（data catalog）」詞形碰撞（catalog 頁 term_gate 先例） |
| coverage extension | 涵蓋範圍擴展——catalog 重疊檔名恢復語境的描述性譯法 |
| simulation module | 模擬模組——execution-flow 先例；simulation-modules 頁題定案；behavioral_models 連結文字同形 |
| language bridge / bridge（名詞） | 語言橋接／Python 橋接器——simulation module 語境描述性譯法（simulation-modules 與 behavioral_models 兩頁成稿用形） |
| booking date | 記帳日期——FX 展期（rollover）入帳警告語境直譯（simulation-modules 頁） |
| pluggable | 可插拔——架構高頻詞自然化（behavioral_models 首現括注；simulation-modules 導讀同形） |
| pricing context | 定價情境——手續費模型（fee model）可選輸入語境（behavioral_models 頁） |
| market-hours（行為形容詞） | 市場時段——合成流動性模型行為語境（behavioral_models 頁）；`MarketHoursFillModel` 等 code 名依機械規則保留 |
| fast path | 快速路徑——派發邊界語境（behavioral_models 頁）；與 B 詞「快速核心（fast kernel）」及 A 詞 happy path 皆不同詞 |
| queued output | 佇列輸出——queue 家族名詞面自然化（「佇列壓力（queue pressure）」為 B 詞）；python 頁用形 |
| compatibility alias / enum member | 相容性別名／列舉成員——通用技術名自然化（Side 列舉 warning 語境；python 頁） |
| read-only cache view | 唯讀快取視圖——adapters 導讀先例；adapters／python／python_adapters 三頁一致自然化 |
| queued callback dispatch requirements | 佇列回呼（callback）派發要求——design_principles 節題與導讀用形（回呼成分逐次括注）；短形「佇列派發要求（queued dispatch requirements）」與「派發要求（dispatch requirements）」為 architecture 頁既括注用形；callback_dispatch 頁定稿後詞族確認（architecture receipt 回補條件已滿足） |
| admission / ordinal / slot / capture（dispatch 語境） | 受理／序號／槽位／捕獲——callback_dispatch 頁域核心詞自然化（首現括注）；admission 與 B 詞「受理順序（admission order）」（adapter 命令執行順序語境）同詞根不同義——分條防混 |
| root（callback 因果語境） | 根（root）——因果所有權語境（保留工作與命令捕獲的根）；與 symbology 語境「根代碼（root）」分條；「回呼根」為 callback roots 節題用形；「有根訊息」（rooted messages）為 runtime_conformance 用形 |
| retained work / safe boundary / busy head / ancestry | 保留工作／安全邊界／忙碌佇列頭／譜系——callback_dispatch 排空邊界與譜系語境自然化（首現括注） |
| latch / runaway / stalled / fatal | 閂住（latch 動詞）／失控（runaway）／停滯（stalled）／致命（fatal）——dispatch 診斷家族自然化；名詞「閂鎖」同族（fatal latch＝fatal 閂鎖（fatal latch），runtime_conformance 用形）；「停滯」與 networking「停滯的對端」等既有自然化用法同形 |
| abandonment / standalone / admission ticket / quiescence / parity | 棄置（abandonment）／standalone（獨立執行）／受理票券（admission ticket）／靜默（quiescence）／一致性（parity）——hosted-run 棄置與後端相容性語境自然化（首現括注）；standalone 本詞保留英文；「靜默」與「靜默丟棄」類副詞用法同形；parity 與 B 詞「回測-live 一致性（backtest-live parity）」同族不同語境 |
| delivery（dispatch 語境） | 遞送——actors 頁尾詞彙聲明收斂形（自舊譯「交付」）＋live 與 execution 家族一致＋callback_dispatch 全頁用形（本詞對基準形）；2026-10-18 家族調和批已全 corpus 收斂：design_principles／architecture 舊形「傳遞」與 networking（重放與遞送邊界節）／runtime_conformance／event_sourcing／cache／message_bus／order_book（間隔遞送）等頁「交付」均改「遞送」；資產交割語境（accounting 賣出交付基準資產等 deliver＝交出資產）與 python_adapters EN ship 語境「一併交付」不涉此詞對；一般「傳遞」（引數傳遞等 pass 用法）與「傳遞性 feature」（transitive）亦不涉 |
| disposal / dispose（動詞） | 銷毀——`dispose()` 等方法名依機械規則保留；message_bus／python_adapters／runtime_conformance／rust 等頁既有用法；2026-10-18 家族調和批：callback_dispatch 頁舊譯「處置」（kernel 銷毀語境）與 logging／spec_data_testing 對應處已統一為「銷毀」；EN disposition（行為處置方式，如 spec_exec_testing venue 冪等處置）與 receipt 用語「A/B/C 分類與處置紀錄」非本詞對 |
| naming specialization / factory descriptor / importable round trip / batch endpoint | 命名特化／factory 描述器／可 import 往返／批次端點——python_adapters 註冊與配置序列化語境（factory 沿 A 詞保留） |
| time window / windowed request | 時間窗／帶時間窗的請求——歷史請求邊界語境（python_adapters 頁）；spec_exec_testing「觸發單時間窗」同族；「時間窗口」為 message_bus 等頁變體形 |
| shield | 遮蔽——asyncio.shield 語境（python_adapters 頁）；與 developer_guide/adapters「機密遮蔽」（redaction 語境）同形不同義 |
| owner thread | 擁有者執行緒——節點擁有者執行緒與事件迴圈語境（python_adapters 與 callback_dispatch 兩頁用形） |
| blocking | 阻斷式——呼叫模式形容詞（`run()` 語境；python 與 python_adapters 兩頁） |
| cancellation-resistant | 頑抗取消——task 清理監督語境（python_adapters 頁） |
| typed output | 型別化輸出——python_adapters 頁主詞（一切狀態變更經型別化輸出交回核心）；與 live 頁「型別化遞送」同族；名詞面自然化 |
| admission accounting | 準入計量——`dispatch.rs` 準入計量語境（runtime_conformance 頁）；與 B 詞「受理順序（admission order）」及 dispatch 語境 admission（受理）同詞根不同義——admission 詞族分流防混 |
| settlement style | 結算風格（幣別組合決定結算方式的 crypto 衍生品語境；crypto_future 與 crypto_perpetual 兩頁 bold 塊裸用——待補注後升 B） |
| fractional share | 碎股（zh-TW 證券慣用語，與整股單位（board size／board lot）家族對舉；equity 頁精度警告裸用——待補注後升 B） |
| diagnostic suffix | 診斷後綴（標準化原因碼後的選用後綴；order_denied 與 execution 索引及 adapters 正文多處裸用——待補注後升 B） |
| pre-trade pipeline | 交易前管線（order_denied 相關指南用語；與「交易前風控」及「執行管線」兩族並列——receipt 建議自然化收錄） |
| execution policy | 執行政策（policies 頁題＋多頁連結文字；corpus 主流已括注「執行政策（execution policy）」，reconciliation 與 order_canceled 及 adapters 連結文字尚裸用——待補注後升 B） |
| transcode | 轉碼（Arrow 檔案編碼轉換語境；order_book_depth 正文已括注、同頁譯註一處裸用——待補注後升 B） |
| inline capacity | inline 容量（SmallVec 語境——inline 沿 A 詞生態詞保留、容量自然化複合；order_book_depth 頁用形） |
| entry symbol | 進入點符號（plugins 頁正文逐處括注；同頁譯註 EN（ZH） 反序形待對齊後升 B） |
| tab / onboarding | 頁籤／入門（docs 頁從寬處理先例；render 不入表——corpus 分裂：docs 頁保留 EN、visualization 頁自然化「渲染」，渲染器（renderer）已有 C 表詞對） |
| closed（position／cycle 狀態語境） | 已關閉——執行／部位／事件／快取家族基準形（2026-10-18 家族調和：reports／positions 等頁狀態形容詞「已平倉」收斂）；「平倉」保留給動作語境（closing fill、平倉時刻）；FLAT 狀態依 B 詞「空倉（flat）」（portfolio「Flat positions are skipped」用形） |
| caller | 呼叫端——corpus 主流形（27 檔 93 處 vs「呼叫者」14 處；2026-10-18 家族調和：shell／rust 頁「呼叫者」已收斂）；callee 語境「被呼叫者」為不同詞不受影響 |

**拼法註記**：原文 `in-flight`／`acknowledgement`（英式）與本表 `inflight`／`acknowledgment` 為同一詞，譯文括注跟隨原文拼法。
