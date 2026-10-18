# 文檔品質檢查報告 — instruments/index.md

**檔案**: `ai-analysis/docs-zh/concepts/instruments/index.md`（317 行，working tree 未 commit 版本，W2a 剛完成對帳）
**基準**: EN `docs/concepts/instruments/index.md`（340 行，blob `8d7f448778c9f7b6d21c67f0fefb7066c32aedb0`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2a 對帳後複驗
**整體評分**: **97/100**

## 機械驗證證據

| 檢查 | 命令／方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object docs/concepts/instruments/index.md` | `8d7f448778c9f7b6d21c67f0fefb7066c32aedb0` ＝ 檔頭記錄 blob → **對齊新鮮**；`git show 55c0e82053:docs/...` blob 同值（三方一致：worktree＝HEAD＝對齊 commit） |
| 對齊 commit | `git log -1 55c0e82053` | 存在（Release Rust crates 0.66.0 and Python package 2.0.0rc7） |
| （重點 1）型別表逐格 | python 表格抽取＋逐格比對 | ZH＝EN＝**19 列**；col0（型別名）＋col1（`InstrumentClass`）**0 mismatch**；adapter 欄僅第 18 刪除列差異（僅本地／Local only，預期翻譯） |
| （重點 1）enum 值對源碼 | pyi `python/nautilus_trader/model/__init__.pyi` L7925-7937 ＋ `crates/model/src/enums.rs` L768-793 | Python enum 12 成員（`SPOT`/`SWAP`/`FUTURE`/`FUTURES_SPREAD`/`FORWARD`/`CFD`/`BOND`/`OPTION`/`OPTION_SPREAD`/`WARRANT`/`SPORTS_BETTING`/`BINARY_OPTION`）；表用 9 個值**全部逐字命中**，Spot→`SPOT` 5 列（Equity／CurrencyPair／Commodity／IndexInstrument／TokenizedAsset）✓；未用成員 FORWARD／BOND／WARRANT 與 EN 同步缺席，非漏譯；Rust enum 為同集合 CamelCase 變體（譯註 L314 指 `crates/model` 的 `enums` 模組＝`crates/model/src/enums.rs` ✓） |
| （重點 1）BitMEX 殘留 | `rg -in bitmex` 於 ZH＋EN instruments/ | index.md 兩側 **0 命中**（EN 已於 commit `3adf5a8dc0` 移除，ZH 譯文同步乾淨）；instruments/ 群唯一殘留＝ZH crypto_perpetual.md L14（🟡-1，跨頁） |
| （重點 2）共通欄位表欄序 | python 欄序比對 | ZH＝EN 20/20 **順序完全一致**；`maker_fee`／`taker_fee` 0 命中（兩側同）；`tick_scheme` 落位 min_price 之後、info 之前（第 17 欄）＝ EN |
| （重點 2）反轉語義呼應 | `rg` 三點核對 | 表刪欄位＋L291「金融商品（instrument）本身不帶 maker or taker 費率」＋譯註 L315 記錄 v2 變更並指名「限制、保證金與費用」節——節名與實際標題 L281 **逐字相符**，三向呼應閉合 |
| （重點 3）註冊與查找 4 規則 | 對照 `crates/model/src/instruments/tick_scheme.rs` | ①名稱：L706 `trim().to_ascii_uppercase()`（ASCII／trimmed／大小寫不敏感 ✓）②生命週期：L697-700 行程級＋不可取代移除，L719-720 append-only registry ✓ ③保護名稱：`BETFAIR`／`TOPIX100` 常數 L173-174；`FIXED_PRECISION_01` 別名行為驗證＝`"01".parse::<u8>()`→1，與 `FIXED_PRECISION_1` 同 scheme ✓ ④列表：L730-755 大寫＋`sort_unstable()` 排序回傳 ✓ |
| （重點 3）失敗結果表 | 對照 Rust＋pyo3 源碼 | 3 列全對源碼：`TickSchemeError`（tick_scheme.rs L48，InvalidName/DuplicateName 變體）／Rust 查找未知回 `None`（L726 `get_tick_scheme -> Option`）／Python 全走 `to_pyvalue_err`（python/instruments/tick_scheme.rs L191）＋`py_get_tick_scheme` 未知名拋 `ValueError`（L206-208）／註冊不支援物件拋 `TypeError`（L196-198 `to_pytype_err`）✓；ZH 表與 EN 表 Rust/Python 兩欄逐格相同 |
| code blocks | python fence 抽取＋diff | **13/13 逐字一致**（含 4 個 rust tab、7 個 python tab、mermaid、text 各 1；mermaid 另確認 IDENTICAL） |
| （重點 4）v2 頂層 export | pyi 逐一存在性 | `FixedTickScheme(name, price_precision, increment)` L6208、`TieredTickScheme(..., max_ticks_per_tier=100)` L6265（Python 預設 100 ✓）、`get_tick_scheme` L8354、`list_tick_schemes` L8355、`register_tick_scheme` L8398、`Price` L6159、`CurrencyPair` L1572、`InstrumentId` L2390、`make_price`/`make_qty` L435-436、`subscribe_instrument(s)` common/__init__.pyi L778/784、`TestInstrumentProvider.default_fx_ccy` testkit/providers.py L159、`InstrumentProviderConfig(load_all/load_ids)` live/__init__.pyi L579-583；Rust 側 `nautilus_model::instruments` re-export 全量（instruments/mod.rs L80-81）、`FixedTickScheme::new(Price)` L255、`TieredTickScheme::new(&tiers, u8, usize)` L353——**頁面所有 import 簽名全數存在且頂層**，無 v1 殘留（譯註 L317 宣稱屬實） |
| 標題對位 | `rg '^#{2,4} '` 兩檔比對 | ZH 13 個核心標題＝EN 13 個，**同序同級**；ZH 僅增 導讀／正文／譯註（corpus 包裹層） |
| 連結存在性 | python 逐一目標解析 | 本頁 27/27 md 連結 resolve；「同 bar.md 慣例」指涉存在（concepts/data/bar.md L83 同構注記，鏈 conventions 鏈自 execution.md／strategies.md） |
| README 索引 | `rg` 於 ai-analysis/README.md | L154 `index` 列已索引 ✅ |
| glossary 對照 | `rg` 於 glossary.md | `instrument`＝金融商品（instrument）A 表 L61 ✓；`tick scheme` 列生態專名 L38（保留英文正確）✓ |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（302 strict B-pairs，0 bare occurrences）；本頁 0 hit |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**：`[OK] link_check: 1821 link(s) all resolve` |

## 檢查結果

### 1. 自洽性 ✅

**（工單重點 3）Tick schemes 節內部自洽**：註冊先於載入（L111「先註冊 scheme，再將其名稱作為…`tick_scheme` 建構子引數傳入」→L113 catalog 載入前註冊）與共通欄位表 `tick_scheme` 列（L102「已註冊的 tick scheme 名稱」）一致；範例命名（`FIVE_CENT`／`OPTION_GRID`）符合名稱規則（ASCII）；註冊 `FIVE_CENT`、查找 `five_cent` 的範例直接演示規則①的大小寫不敏感；失敗結果表三列與四規則一一對應（無效輸入／重複註冊／未知查找），「已註冊的名稱無法被取代或移除」（規則②）與保護名稱規則（③）語義同向不重疊。v1 遷移兩條（L117-118）與 FixedTickScheme 現行簽名（`increment: Price | None`、無 min/max 邊界）相符；「導覽方法會回傳 `None`」（L120）與 pyi `next_bid_price -> Price | None` 相符。

導讀列舉（19 種型別總覽、分類樹、共通欄位、tick scheme 註冊查找、symbology 唯一性、兩側介面、載入查找、精度／限制／保證金／手續費語意）與正文逐項對得上（19 列機械計數 ✓）；譯註 5 條宣稱經核驗全部屬實（enums 模組位置、SWAP 業界慣稱、fee 欄位移除、精度 warning 重點、v2 頂層 import）。

### 2. 矛盾性 ✅

**（工單重點 2）欄位移除與「限制、保證金與費用」節反轉語義呼應閉合**：共通欄位表不再列 `maker_fee`／`taker_fee`（機械 0 命中），L291 明文「金融商品（instrument）本身不帶 maker or taker 費率。回測與沙盒…改用手續費模型（fee model）…live 手續費則來自 venue 的成交（fill）」——欄位缺席＋語義明說＋譯註 L315 記錄 v2 變更並交叉引用節名，三者無一矛盾。精度節 warning（L277-279）「不自動進位」與 L275「這些方法會進位」分工明確；分類樹 19 型別全部落位三群（Spot 5／Derivatives 13／Other 2 含 SyntheticInstrument n/a 列呼應），與型別表無衝突。唯一措辭張力為 EN 側固有（🟢-2，見問題清單），非 ZH 引入。

### 3. 順序（對照 EN）✅

13 個核心標題與 EN 完全同序同級（機械比對）：型別表→分類體系→共通欄位→Tick scheme（含 v1 遷移＋註冊與查找子節）→代號（symbol）體系→Rust 與 Python 介面→載入→查找→精度→限制、保證金與費用→詮釋資料（metadata）→相關指南。Tick scheme 節內部順序（fixed→tiered→註冊與查找→失敗結果）與 EN 逐段對位；「## Tick scheme」標題取單數形（EN "Tick schemes"）屬 corpus 標題可譯慣例內的微差（英文保留詞自由組構，如 live.md「Rust live runner 指標」同構），非對位缺陷。導讀／正文／譯註為 corpus 包裹層。

### 4. 自包含 ✅

檔頭 blob 三方驗證新鮮（worktree＝HEAD＝對齊 commit 當時 blob）；link_check 1821 全綠（本頁 27 連結全 resolve）；README L154 已索引；API 參考站絕對連結改寫為完整 URL 並記譯註（bar.md 慣例鏈可追溯至 execution.md／strategies.md 源頭）。譯註自帶決策理由（SWAP 譯法辨析、fee 欄位移除出處、warning 重點、v2 import 狀態），讀者無需外部資訊可理解。

### 5. 內容精準度 ✅

**（工單重點 1）enum 值逐字**：19 列 col1 與 EN 逐格相同，9 個相異值全部逐字命中 Python `InstrumentClass` 成員名（SCREAMING_SNAKE 形）；Spot→`SPOT` 五列無一漏改；`SyntheticInstrument` n/a 列＝EN。**（工單重點 4）v2 頂層 export**：頁面 5 處 Python import 涉及的 8 個符號全數存在於 v2 pyi 頂層，Rust 5 個 import 符號全數存在於 `nautilus_model::instruments` re-export；建構子簽名（含 `price_precision`／`max_ticks_per_tier=100` 預設）與範例引數一致。code blocks 13/13 逐字（含 Rust `assert_eq!` 期望值與失敗結果表型名）。無發現精準缺口。

### 6. Signal/Noise Ratio ✅

High signal 充分：19 型別×enum 映射、欄位表 20 欄語義、tick scheme 四規則＋失敗結果表（Rust/Python 差異是實務關鍵）、v1→v2 遷移兩條（`Price` 化 increment／KeyError→ValueError）、精度節 warning 三要點（不進位／拒絕超精度／不驗倍數）、fee 反轉語義。譯註 5 條皆為決策記錄（譯法辨析、v2 變更出處、慣例指涉），非流水；導讀一段總覽與 corpus 體例一致。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | 跨頁殘留（BitMEX 移除孤兒，非本頁） | ai-analysis/docs-zh/concepts/instruments/crypto_perpetual.md L14 | 該頁仍列實例 `XBTUSD.BITMEX`；EN 現行 blob 已改 `BTCUSD.BYBIT`（commit `3adf5a8dc0` "Remove BitMEX adapter following exchange closure"）。ZH 該頁檔頭對齊 `b3fab0b184`，當時 EN 尚含 BITMEX（經 `git show b3fab0b184:...` 驗證）——屬「誠實過時」而非翻譯錯誤；**index.md 本身 0 殘留**（工單重點 1 的孤兒檢查對目標頁 PASS） |
| 🟢 | 譯註措辭 | L316 | 「精度節的**兩個 warning**」——精度節僅 1 個 `:::warning` 塊（L277，內含兩項要點：不自動進位、不驗倍數）；全頁 warning 塊共 2 個（L196 symbology＋L277 精度）。指涉可由冒號內容復原，但字面計數兩種讀法（節內兩要點／全頁兩塊）皆與「精度節的」搭配不嚴 |
| 🟢 | 精準（EN 側缺陷鏡像） | L214 | 「費用」列於兩介面共同合約枚舉（忠實鏡像 EN L227 "fees"），與 L291「不帶 maker/taker 費率」存在 EN 自身的措辭張力（contract 語境的 fees 泛指費用相關語義）。非 ZH 缺陷，可回報 upstream；譯文維持鏡像不動 |
| 🟢 | 跨頁簿記（非本頁動作） | glossary.md L432 | 「spot commodity」注記稱 instruments index 為「未對帳頁…裸用多處」——本頁已完成 W2a 對帳，該狀態注記過時；glossary 側順手更新即可，本頁「現貨商品」用法本身合規（EN "Spot commodity" 自然化） |

## 改善建議

1. （🟡）crypto_perpetual.md 次輪對帳時將 L14 實例改為 EN 現行三例（`ETHUSDT-PERP.BINANCE`／`BTCUSD.BYBIT`／`BTC-USD-SWAP.OKX`），並同步更新該頁 blob 檔頭——唯一需要動其他檔案的 BitMEX 收尾項。
2. （🟢）L316 措辭改「精度節 warning 的兩個要點」，消除塊／要點計數歧義；單詞修改。
3. （🟢）EN L227 "fees" 與 L318 no-fee-rates 的措辭張力可透過 upstream 渠道回報；譯文不動。
4. （🟢）glossary L432 的「未對帳」狀態注記由 glossary 維護輪次更新，本頁無動作。

## 複核聲明

本次為 READ-ONLY 檢查（僅寫入本報告；term_gate／link_check 及中間腳本輸出暫存 `.agent-tmp/w2a-idx/` 已清理）；未修改目標文檔、未 commit。EN blob 驗證為當前值，若上游 `docs/concepts/instruments/index.md` 後續變動，本報告的新鮮度結論即失效。機械驗證覆蓋：表格逐格比對（型別表 19 列×enum 欄、欄位表欄序、失敗結果表）、code blocks 逐字 diff、enum／tick scheme／API 宣稱對 Rust 源碼（`crates/model/src/instruments/tick_scheme.rs`、`enums.rs`、`python/instruments/tick_scheme.rs`）與 v2 pyi 逐項存在性、連結存在性、兩個 corpus gate。tick scheme 導覽與註冊的執行期行為未實跑（屬測試套件範疇；別名 `FIXED_PRECISION_01` 以 `"01".parse::<u8>()` 語義推導驗證，非執行驗證）。工單四項重點（enum 逐格＋BitMEX 孤兒、欄序與反轉語義呼應、tick scheme 節自洽、v2 頂層 export）全部通過；唯一 🟡 為相鄰檔案（crypto_perpetual.md）的 BitMEX 殘留，非本頁缺陷。
