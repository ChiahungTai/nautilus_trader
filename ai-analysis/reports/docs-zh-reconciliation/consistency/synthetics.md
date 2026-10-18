# 文檔品質檢查報告 — synthetics.md（concepts）

**檔案**: `ai-analysis/docs-zh/concepts/synthetics.md`（238 行，working tree 未 commit 版本，W2b 批次）
**基準**: EN `docs/concepts/synthetics.md`（247 行，blob `ecffa6dbf82a02c14b1f3716499f8a8bc3f1b66b`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-17 · 層級：consistency 六維單檔（flash）· W2b 對帳後複驗
**整體評分**: **97/100**（🔴 0／🟡 0／🟢 3）

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `ecffa6db…`，EN 檔乾淨 → **對齊新鮮** |
| code blocks | fence 抽取 byte diff | **4/4 IDENTICAL**（350/615/195/337 bytes；公式範例、`SyntheticInstrument` 建構含新 import `from nautilus_trader.model import SyntheticInstrument`、`change_formula`、`order_factory.limit` 含 `trigger_instrument_id=self._synthetic_id`） |
| 標題對位 | 腳本 `^#{1,6} `（略過包裹層） | **17/17 同序同級**（公式語言→支援的語法→運算子優先順序→內建函式→型別規則→限制→範例→建立→更新公式→觸發金融商品（instrument）ID→效能→求值（hot path）→求值縮放（加權和）→編譯（cold path）→錯誤處理→相關指南） |
| directives（:::info 工單重點） | `:::` 行 | **3 組同序同位**：`:::info`（不可直接交易，L21-23＝EN L13-17 全譯）、`:::note`（原始 InstrumentId 相容，L46）、`:::note`（`{symbol}.SYNTH`，L149）——閉合成對 |
| inline code／數字 | 腳本反查 | **0 missing / 0 missing**（`SYNTH`、`BTC-ETH:BINANCE.SYNTH`、`1.2e-3`、32/16/128、127、12/18/12/19/15 ns、14/18/28 ns、675/755 ns、1.0/1.3/1.4 us、8 精度、`30000.00000000` 等） |
| 成分語彙（工單重點） | `rg` 於 ZH／EN | EN "component" 語境全數譯「成分」：成分金融商品（instrument）（L9/13/120）、成分 `InstrumentId`（L31）、成分 tick（L122）、成分價格 tick（L185）、表格「成分引用」×3——零變體；EN 全文 "leg" **0 次**（`rg -cw` 復驗 receipt 宣稱屬實），無「腿」誤入 |
| ASCII 限制（工單重點） | 逐句對照 | L87「區域變數名稱必須以 **ASCII 字母**或 `_` 開頭，其後使用 **ASCII 字母**、數字或 `_`」＝EN L88-89 兩處 "ASCII letter" 全保留；型別規則其餘 bullet（先賦值再使用、布林短路、最終結果數值）逐義對應 |
| 舊架構宣稱殘留 | `rg "編譯一次、求值多次\|compile-once"` | **0 命中**——receipt C#9 指名的最易錯殘留（EN 已刪的 "compile-once/eval-many architecture"）已清除；L185 首句譯的正是現行 EN 首句（compile once at construction time…evaluate on each incoming tick） |
| API 連結 | 目視＋link_check | 站內相對連結改寫為 full `https://nautilustrader.io/docs/...#nautilus_trader.model.SyntheticInstrument`＝新錨點（EN 舊錨 `model.instruments.synthetic` 已不殘留）；譯註 L229 記錄改寫理由（execution.md／strategies.md 同慣例） |
| term_gate | `uv run --project python --no-sync python ai-analysis/scripts/term_gate.py` | **exit 0**（324 strict B-pairs, 0 bare occurrences） |
| link_check | `uv run --project python --no-sync python ai-analysis/scripts/link_check.py` | **exit 0**（1838 links all resolve） |
| glossary 收詞 | `rg` | expression engine＝B241「數值運算式引擎」✓（本頁 L27 譯法一致）、cold path＝B236 ✓、zero-allocation＝B240「零配置（zero-allocation）」✓、symbol＝B155「代號（symbol）」✓；**modulo（模除）未收**＝譯註 L232 待辦屬實 |

## 檢查結果

### 1. 自洽性 ✅

（工單重點）成分語彙全頁貫穿（見證據表）；「合成金融商品（instrument）」B 詞括注逐次在位（含粗體內括注完整：L13 `**合成金融商品（instrument）**`）；「數值運算式引擎（expression engine）」首現括注後，「運算式引擎」短形後續使用（L52/92/185）與 glossary B241 詞對主形一致；限制表三值（32/16/128）與算例（8 成分→堆疊 3、N→深度 N+1、上限 127）內部自洽（8 成分加權和深度 9≤128 ✓）；效能數字與導讀摘要（求值 12-28 ns／編譯 675 ns-1.4 us）一致。

### 2. 矛盾性 ✅

- :::info 區塊三句完整：不可直接交易／僅存在平台本地作分析工具／未來可能支援交易成分——與導讀末句「合成商品不可直接交易」及譯註互證不矛盾。
- 型別規則與函式表呼應：`if` 列「條件必須是布林；兩個分支型別須一致；只求值選中的分支」＝型別規則 bullet（`==`/`!=` 兩側同型、短路求值）同義複述；「以賦值結尾或產生布林結果的公式……無效」與範例（四式皆以數值結尾）一致。
- 建立節條件式完整：「訂閱每個成分的 quote 或 trade feed，**以及合成商品本身的**」（the synthetic's 屬格未漏）、「合成 quote 僅由成分 quote 推導，合成 trade 僅由成分 trade 推導」（兩個 only 未合併）、「在**每個成分都產生至少一個 tick** 之前，合成商品不會發布任何內容」（全稱量詞粗體在位）——receipt C#7 三要點全數落地。
- 錯誤處理兩路分工（編譯拒絕未知 symbol／型別錯誤／容量溢位；求值在到達公式前拒絕錯誤輸入數與非有限價格）與限制表（編譯期限制）銜接一致。

### 3. 順序（對照 EN）✅

17 個內容標題與 EN 完全同序同級（機械比對）；:::info／:::note×2 插位＝EN；包裹層（導讀/譯註）非偏差。註：本頁包裹層次序為 錯誤處理→**譯註**→相關指南（譯註在相關指南之前），corpus 兩式並存（execution/index.md 同序；options／greeks／order_fill_voided 反序）——記 🟢-1。

### 4. 自包含 ✅

檔頭 blob 三相一致（fresh）；相關指南三連結（instruments／data／orders）走 EN 路徑解析；API 參考 full URL 可達（link_check 綠）；譯註 4 條附處理依據（URL 改寫理由、運算式譯法與 cross-page 待統一項、零配置消歧、暫譯清單與 glossary 現況）；導讀指名 synthetic_instrument.md（欄位結構）互補頁存在。

### 5. 內容精準度 ✅

- 4/4 code blocks 逐位元組一致（含 receipt 指名的三處 code 變更：import 路徑、`self.order_factory.limit`、`InstrumentId.from_str`）。
- 語法／優先順序／函式／限制四表逐格對照：一元 `-2 ^ 2` 求值 `-(2 ^ 2)`、`&& \|\|` 跳脫管道、`min(x1, x2, ...)` 簽名、round＝Rust `f64` 規則——零漂移。
- 效能三表數字與環境（Apple M4 Pro、rustc 1.94.1、release profile（opt-level 3））逐字；量測環境句＝EN L203。
- 錯誤處理列舉＝EN 逐義（unknown symbols／type errors／capacity overflows；wrong input counts／non-finite prices (NaN, Infinity)）。

### 6. Signal/Noise Ratio ✅

High signal 充分：公式語言完整規則（優先順序右結合、短路、賦值非運算子）、編譯期限制與算例、建立節條件式（每成分至少一 tick）、觸發機制（emulated 委託釋出）、量測數據與邊界驗證；譯註 4 條皆決策記錄（含 cross-page「數值表達式」待統一項的自我揭露）；EN 引句塊兩處（L187/L223）與當前 EN 首句同步（each 版）。

## 問題清單

| 優先級 | 類型 | 位置 | 問題描述 |
|--------|------|------|----------|
| 🔴 | — | — | 無 |
| 🟡 | — | — | 無 |
| 🟢 | 包裹層次序（corpus 兩式） | L227 vs L234 | 譯註置於相關指南之前——corpus 既有兩種次序（本頁＋execution/index vs options／greeks／order_fill_voided），非本頁缺陷；若日後 corpus 統一包裹層次序再一併調整 |
| 🟢 | 跨頁詞形（已自我記錄） | L230 vs instruments/synthetic_instrument.md | 該 sibling 頁曾用「數值表達式」一次，本頁用「運算式」（rust.md 先例＋glossary B241 詞形）——譯註已列後續統一建議，屬對方頁次輪對帳順手項 |
| 🟢 | 詞對寬容（輕微） | L13 | 「合成的 venue 代號（symbol）`SYNTH`」譯 EN "synthetic venue code"——借 corpus 既有詞對（glossary B155 symbol＝代號，venue symbol 語境）；L150 note 正確表述 `instrument_id`＝`{symbol}.SYNTH`（SYNTH 為 venue 端），語義無失真 |

## 改善建議

1. 無必改項（🔴/🟡 皆零）。
2. （看板）模除（modulo）照譯註 L232／receipt 待辦排 glossary 裁決（運算子表＋優先順序表兩處自然化使用中）。
3. （可選）corpus 包裹層次序（譯註 vs 相關指南孰先）若裁定統一，本頁列為跟隨調整名單；非本頁單點動作。

## 複核聲明

本次為 **READ-ONLY** 檢查：僅寫入本報告；未修改任何頁面、glossary、receipt；未 commit。暫存輸出（`.agent-tmp/w2b-consistency/`）已清理。EN blob 驗證為當前值（三相一致），上游 `docs/concepts/synthetics.md` 後續變動則新鮮度結論失效。機械驗證覆蓋：blob 三方一致、code block 逐位元組（4/4）、標題 17/17 與 3 組 directive 對位、inline token／數字零缺失、成分語彙與 "leg" 零誤入掃描、ASCII 限制逐句、舊架構宣稱殘留掃描（0 命中）、API 錨點新舊形比對、term_gate／link_check 兩 gate、glossary 收詞查證（B241/B236/B240 在位、modulo 未收）；receipt 關鍵宣稱（code 三處變更、leg 零次、glossary 現況）經獨立復驗屬實。運算式引擎求值行為未實跑——屬測試套件範疇，本檢查以文檔對 EN 的一致性為界。
