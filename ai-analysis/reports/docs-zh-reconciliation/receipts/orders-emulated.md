# Receipt：orders/emulated.md 對帳（a878206761 → 55c0e82053）

> 目標頁：`ai-analysis/docs-zh/concepts/orders/emulated.md`
> EN ref：`55c0e82053` · EN blob：`aec9551516d3843a8fd30d2fa69ac7ce673065ca`
> EN 進入 commit：`e3bbb17d`（Refine concept documentation，2026-10-14）
> drift 量：118 行 · 完成日：2026-10-18

## 逐節分類 → 處置表

| EN 節 | 分類 | 處置 |
| --- | --- | --- |
| Intro 第 2 段（`OrderEmulator` monitors…） | C | 整段重譯：釋出（release）路徑從「正常的風控與執行路徑」改為「配置的執行演算法（execution algorithm）或執行引擎（execution engine）」 |
| Submitting an order for emulation | C | 整節重譯：表格移除 `NO_TRIGGER` 行、改為 `None` 停用段落；新增不支援值取消的 `:::warning`；新增「快取資料」段（種子資料＋提交即釋出（release）且不發 `OrderEmulated` 事件） |
| Technical details | —（無變更） | 不動 |
| Lifecycle（## 節本體） | C | 整節重譯：階段 5→4（移除 `RiskEngine` pre-trade 步驟；新增立即釋出（release）檢查與 `exec_algorithm_id` 路由）；新增 `:::warning[emulation 不保證交易前風控檢查]`；note 刪除「通過正常風控」首句 |
| ### Held emulated orders | A | 機械：引言句加粗格式化（`**While held**:`）；條目語義不變 |
| ### Released emulated orders | C | 整節重譯：bullet→編號三步；`emulation_trigger` 設為 `None`（原 `NO_TRIGGER`）；送經對象從 `RiskEngine` 改為配置的 `ExecutionAlgorithm`／`ExecutionEngine` |
| ## Order types that can be emulated | A＋B | A：引言句加粗（表格無變更）。B：新增 `MARKET` 釋出（release）保留有效時間（time-in-force）（`GTD`→`GTC`）段；新增 `TRAILING_STOP_LIMIT` 無限價 warning（含 `LAST_OR_BID_ASK` 例子） |
| ## Querying / ### Through the cache | A | 機械：引言句加粗（`**Cache methods**:`） |
| ### Direct order queries | —（無變更） | 不動 |
| ## Persistence and recovery | —（無變更） | 不動 |
| ## Best practices | C | 整節重譯：第 3 點改為「處理釋出（release）委託（order）執行路徑上的拒絕（denial）與駁回（rejection）」；列表編號→bullet；引言句加粗 |
| ## Related guides | —（無變更） | 不動 |

統計：C＝5 節／段（含 1 個 ### 子節）；A＝3 處（Held 引言、Order types 引言、Cache methods 引言）；B＝2 段新增（TIF 段、TRAILING_STOP_LIMIT warning）；無變更＝4 節。另：導讀（corpus 自訂段）隨 C 類語義同步改寫（釋出路徑、三值＋`None`、生命週期摘要）；譯註 2 條過時內容更新（release 已入 glossary B 表；四值表描述）。

## C 類重譯要點（每節最易錯三件事）

1. **Intro 段**：①「正常的風控與執行路徑」必須改為執行演算法（execution algorithm）／執行引擎（execution engine）路由，漏改即與 Lifecycle 矛盾；②EN 以兩句表述「轉換」與「路由」兩個動作，不可併句吞掉路由語義；③例句 `STOP_LIMIT`→`LIMIT` 未變，重譯時勿誤動。
2. **Submitting 節**：①表格已無 `NO_TRIGGER` 行，機械套用舊表會留下不存在的值——停用語義由 `None` 段落承擔；②新 warning 的結局是「取消＋記錄錯誤」，與風控拒絕（denial）是不同機制；③「**不發 `OrderEmulated` 事件**」的粗體否定詞與查詢節 `is_emulated` 語義相依，漏譯粗體語義即斷跨節線索。
3. **Lifecycle 節**：①舊版第 2 步（`RiskEngine` 交易前檢查）整步移除，保留即錯；②新 warning 三個否定（不經 `RiskEngine` 命令檢查／收到 `OrderReleased` 僅記錄不驗證／勿僅依賴 emulation 把關）＋一個例外（執行演算法（execution algorithm）的 `submit_order` 經風控引擎（risk engine））——例外句漏譯會讓人以為毫無風控路徑；③note 首句「Emulated orders pass through the normal risk controls」已刪，保留即與 warning 直接矛盾。
4. **Released 子節**：①`NO_TRIGGER`→`None` 是 API 值語義變更非改寫措辭；②送經對象整個換掉（`RiskEngine` → 配置的 `ExecutionAlgorithm` 或 `ExecutionEngine`）；③原始 `SubmitOrder` 命令是「更新使其描述轉換後委託（order）」，非「連同轉換後委託（order）重送」；且執行引擎（execution engine）只路由「合格的（eligible）」委託（order）——限定詞不可省。
5. **Best practices 節**：①第 3 點的 denials 與 rejections 對應 glossary 區分（拒絕（denial）＝風控本地、駁回（rejection）＝ venue 端），不可混同單譯；②「執行路徑」限定（released order's execution path）取代舊「初始或釋出（release）時風控檢查」位置語義；③列表型式編號→bullet，前兩點語義不變。

## 新術語待辦（glossary 未收，禁自改——僅記錄）

- **matching core → 撮合核心**：本頁既有譯法（corpus 先例 `concepts/backtesting/trade-execution.md:62`），本次新增「快取資料」段沿用。建議入 glossary C 表。
- immediate release → 立即釋出（release）：release 已 B 表，組合語義暫不入表，僅記錄譯法。
- eligible order → 合格的委託（order）：普通形容詞自然化，評估不需入表。

## 待分流清單

無。EN 被刪內容（`NO_TRIGGER` 表行、Lifecycle 風控步驟、note 首句）均屬語義改寫，非移往他頁。

## 未涵蓋變更

零。`git diff a878206761..55c0e82053 -- docs/concepts/orders/emulated.md` 全部 hunk 均已處置。

## 驗證輸出節錄

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1823 link(s) all resolve        # exit 0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 312 strict B-pairs, 0 bare occurrences   # exit 0
```

過程記錄：首輪 term_gate exit 1——本頁譯註引用 glossary 條目釋義時裸用「釋出」（「emulation 釋出語境」）；改寫該句為「emulation 語境」後複驗綠。未跑 `--drift --en-ref`（dirty tree fail-closed，依工單禁跑；commit 後由主 session 統一驗）。

## 並行變更聲明

工作樹同時存在多個 docs-zh 頁面修改（actors.md、architecture.md、cache.md 等，並行 worker 的頁面對齊），非本工單所為。本工單僅變更 `ai-analysis/docs-zh/concepts/orders/emulated.md` 與本 receipt。上述驗證為全 corpus 掃描（含並行修改中的頁面），計數（1823 links／312 B-pairs）以當時實跑為準。

## 模板反饋

- 「譯註避免裸用 B 詞中文形」條款建議補一個場景：引用 glossary 條目釋義文字時，其中的 B 詞中文形同樣會被 term_gate 判裸用（本頁首輪 fail 即此因）。可在模板以例示明「引用釋義時改述、勿照抄」。
