# Receipt：concepts/logging.md（單頁對帳）

> 工單：docs-zh 對帳——單頁 logging · 2026-10-18
> 基準：檔頭舊「最後對齊 `1c9513641e`」→ 新 `55c0e82053`；EN diff `1c9513641e..55c0e82053 -- docs/concepts/logging.md` = 69+/32−（17 hunks；與派工 drift 101 行相符＝69+32）
> 譯文：`ai-analysis/docs-zh/concepts/logging.md` · 檔頭 `最後對齊 55c0e82053 · EN blob: e38c47cbbd38caa1ad326b7c100b6b22ef8bdb1d`（＝`git rev-parse 55c0e82053:docs/concepts/logging.md`）

## 1. 逐節分類→處置表

| EN 節（@55c0e82053） | 分類 | 處置 |
|---|---|---|
| 導言（# Logging、平台提供日誌、MPSC 段、:::info→:::tip） | **C** | 整段重譯：首句改「以 Rust 實作的日誌，經由標準 `log` crate 門面（facade）」（刪「高效能子系統」框架）；MPSC 段語義修正——「避免格式化瓶頸」→「輸出 I/O 離開呼叫執行緒＋**訊息引數仍在呼叫執行緒格式化**」（見要點 1）；EN echo blockquote 同步新文 |
| ## Architecture（含 mermaid 與四 bullet） | A | 僅「日誌執行緒」bullet 改寫（主詞 NautilusTrader、thus 連接）；譯文隨句構微調（「因此日誌的 I/O 操作不會阻塞主執行緒」），mermaid 無 diff |
| ## Configuration（導言＋等級清單＋配置方式清單） | A | don't→do not；譯文語義已同，照舊 |
| ### Standard output logging | A | 句構對調（writers 為主詞）；語義等值，譯文照舊 |
| ### File logging | **B** | 新增兩段翻譯：:::warning（目錄建立/檔案開啟失敗→初始化失敗→節點不啟動；純 Rust 執行檔回報錯誤僅主控台續行）＋沖刷段（約 100 ms 沖刷到 OS 不同步磁碟、`tail` 追蹤保持最新、阻斷主控台延後沖刷、突然結束遺失緩衝/佇列行）；首段第二句重譯「命名與輪替行為由配置控制」；「**日誌檔格式**：」冒號移出粗體 |
| #### Log file rotation | **B** | 新增翻譯：備份上限範圍 bullet（僅當前行程；早前執行檔案不刪；跨重啟用 `logrotate`）＋「**輪替失敗**」塊（續寫當前檔＋下一大小/日期邊界重試）；日期輪替 bullet 隨句構微調（logger 為主詞） |
| #### Log file naming convention | **B** | 新增第三 bullet：`file_name` 副檔名被格式後綴取代（`my_custom_log.log` ≡ `my_custom_log`）；e.g.→for example 譯文「如」已同 |
| ### Component log filtering（含程式碼範例） | —（無 diff） | 譯文照舊 |
| ### Environment variable configuration | A | 冒號移出粗體（「**支援的鍵**：」）；表內不換字連字符正規化（譯文無此形） |
| ### Components-only logging | A | 句構改寫（If configuring via→If you use）；譯文語義已同，照舊 |
| ### Module path filtering (Rust only) | A | via→through＋連字符；譯文照舊（含既有 EN echo，EN 該段無 diff） |
| ### Log colors | —（無 diff） | 譯文照舊 |
| ## Python callback exceptions（**全新節**） | **B** | 全節翻譯（見要點 2）：traceback＋鏈結的例外（chained exceptions）回報、ERROR 等級記錄範圍（strategy／執行演算法（execution algorithm）的委託（order）／部位（position）／市場退出（market exit）／資料／計時器）、例外中斷該次呼叫但 runtime 續派發不回滾、`shutdown_on_error` 正常關閉（生效時點＝runtime 下次檢查關閉） |
| ## Using a logger directly | A | 「***不是***使用」→「若沒有」（隨 EN 去強調改寫）；「保持存活」加粗隨 EN `**Keep the returned LogGuard alive**`；EN echo 同步加粗 |
| ## LogGuard: managing log lifecycle＋### Reference counting implementation | A | retain→keep（譯文「保留」語義已同）＋process‑global 連字符正規化（譯文無此形）；Abrupt termination 段 EN echo 同步（retain→keep） |
| ## Tracing subscriber for external Rust libraries（含三小節） | A | 冒號移出粗體（「**與 Nautilus 日誌的差異**：」）＋e.g.→for example（譯文「如」已同） |
| ## Platform-specific considerations / Windows shutdown behavior | —（無 diff） | 譯文照舊 |
| ## Related guides | —（無 diff） | 譯文照舊 |
|（zh 專屬）導讀 | — | 重寫 I/O 宣稱（「不受格式化拖累」→「I/O 離開呼叫執行緒（引數仍在呼叫執行緒格式化）」）；內容清單插入「Python 回呼（callback）例外的記錄行為與錯誤後關閉（`shutdown_on_error`）」 |
|（zh 專屬）譯註 | — | 4→5 條：新增跨頁錨點條（`shutdown-on-error` 兩連結改指原文路徑＋錨點，同 execution-flow 頁慣例） |

統計（節級）：**C 類 1**（導言）、**B 類 4**（File logging／Log file rotation／Log file naming convention／Python callback exceptions 全新節）、A 類 7、無 diff 照舊 4＋zh 專屬 2。

## 2. C 類重譯要點（每節最易錯三件事）

1. **導言（I/O 語義修正）**：① 舊宣稱「避免日誌字串格式化或檔案 I/O 操作造成的潛在瓶頸」在新版為**過度宣稱**——格式化仍發生在呼叫執行緒，只有輸出 I/O 被移出；殘留舊句即錯譯（殘留掃描 0 命中）；② 「Message arguments are still formatted on the calling thread **before the event is queued**」的時點限定（進佇列前）不可漏；③ 首句「high-performance subsystem」框架已刪——「高效能」相關措辭全頁清除（導讀同步）。EN echo blockquote 隨新文更新（echo 是 corpus 既有慣例：引原文錨定關鍵語義段）。
2. **Python 回呼（callback）例外（新節，按 C 級細讀）**：① ERROR 記錄的**範圍枚舉**不可互換——strategy 與執行演算法（execution algorithm）的委託（order）／部位（position）回呼（callback）、市場退出（market exit）回呼（callback）、資料與計時器回呼（callback）錯誤「也」達 ERROR（also 不可漏）；記錄的 component＝**發出事件的 Rust 模組**（非 Python 元件）；② 預設行為三連：例外中斷該次呼叫／runtime 續派發／**不回滾**拋出前已完成的工作（否定詞）；③ `shutdown_on_error` 是「請求」正常關閉且生效時點＝runtime **下一次**檢查關閉（非立即中斷當前派發）——時點限定逐字對齊；連結改指 EN 原文路徑＋錨點（譯文標題中文、錨點不匹配；同 execution-flow :191 慣例）。
3. **File logging 兩新段**：① :::warning 條件鏈——目錄**無法建立**或檔案**無法開啟**→初始化失敗→節點不啟動；純 Rust 執行檔（`NAUTILUS_LOG` 惰性（lazy）初始化）**例外**：回報錯誤＋僅主控台續行（兩個「僅」）；② 沖刷段：約 100 ms 沖刷到**作業系統**但**不同步磁碟**（兩個層級不可混）；`tailed log file`＝以 `tail` 追蹤的檔案；「阻斷的主控台輸出**可能**延後」＋「突然結束**仍可能**遺失」（hedging 保留）；③ 「Settings control file naming and rotation」簡化句——舊譯「並依你的設定遵循特定模式」的追加宣稱已刪，殘留即過譯。
4. **輪替新增（B 級但含否定詞）**：① 備份上限**僅適用當前行程**；「早前執行輪替出的檔案**不會**被刪除」否定句＋補救（`logrotate` 外部工具）；② 輪替失敗語義＝續寫當前檔（非丟棄日誌）＋「**下一個**大小或日期邊界」重試時點；③ 副檔名取代方向：`file_name` 的副檔名**被格式後綴取代**（produces same names——等價關係非「附加」）。

## 3. 新術語待辦（glossary 未收；禁自改 glossary）

| 術語 | 譯名 | 備註 |
|---|---|---|
| chained exceptions | 鏈結的例外（chained exceptions） | 首現（僅一處）括注；Python 語境 |
| traceback | traceback 保留原文 | Python 生態詞，A 類精神（corpus 首次使用） |
| roll back | 回滾 | 自然化未括注；建議 glossary 評估（Windows/交易語境高頻） |
| calling thread | 呼叫執行緒 | 自然化（live／adapters 頁既有先例，非本頁新創，列此備查） |
| shutdown_on_error／logrotate／tail | 保留原文 | 機械規則（config 鍵／外部工具名） |

## 4. 待分流清單

**無**——diff 全部為就地改寫/擴充/新增，EN 無內容移往他頁（新節「Python callback exceptions」為新增，非搬入）。

## 5. 未涵蓋變更

**零**——EN@55c0e82053 全部 23 個文件標題（扣 2 行 code block 內 `#` 註解）與 zh 逐節 1:1 對應（zh 另加導讀／正文／譯註三個 corpus 慣例節）；code fence 內容逐位元組 diff exit 0（90 行全同，含 mermaid／Python×2／bash×3／輸出樣本）；inline code token 集合 diff EN-only = 0（zh-only＝檔頭 hash×2＋譯註引用×4＋`tail` 工具名，皆刻意）。數字／API 逐字核對：100 ms、255 guards、100 MB（`100_000_000, 5`）、五個備份檔、`{trader_id}_{%Y-%m-%d_%H%M%S-%3f}_{instance_id}.{log|jsonl}`、範例檔名×3、UTC 午夜、`ERROR`／`Off`…`Error` 等級全數一致。

## 6. 驗證輸出節錄（2026-10-18）

```
$ uv run --project python --no-sync python ai-analysis/scripts/link_check.py
[OK] link_check: 1834 link(s) all resolve
exit=0

$ uv run --project python --no-sync python ai-analysis/scripts/term_gate.py
[OK] term_gate: 319 strict B-pairs, 0 bare occurrences
exit=0
```

- 本頁 0 findings 硬要求：成立（term_gate corpus 全綠 0 findings，單頁自證成立）。
- 結構核對：標題 1:1 對應（EN 23 vs zh 23＋3 慣例節；paste 對照無錯位）；code fence 逐位元組 diff exit=0（90 行全同）；backtick token 集合 diff EN-only=0。
- 殘留複驗：`rg "高效能|瓶頸|:::info|保持高效能|標準化門面|命名慣例與輪替行為皆可配置"` → 0 命中（exit 1）；`***不是***` 舊強調形已移除。
- 🔴 `--drift --en-ref 55c0e82053` 未跑（工作樹 dirty——fail-closed 為設計行為）；commit 後由主 session 統一驗。

## 7. 並行變更聲明

工作期間 working tree 有大量並行修改（git status 實證：docs-zh 下 actors／adapters／architecture／backtesting 系列／cache／options／orders 系列等多頁，均其他對帳工單產物）。本單僅修改 `ai-analysis/docs-zh/concepts/logging.md`＋本 receipt；未觸 docs/（EN）、ai-analysis/README.md、glossary（git diff --stat 對這三者為空）。兩個 gate 的 corpus 計數（1834 links／319 pairs 0 findings）為含並行頁面的總值——首跑即全綠，無需歸因拆分。

## 8. 模板反饋

- 本頁 4 個 EN echo blockquote（corpus 慣例：引原文錨定關鍵語義段）在 EN 改動後需逐一手動同步——本次 3 處同步（MPSC／LogGuard 粗體／retain→keep）、1 處無 diff 保留。模板未明文規範 echo 的對帳義務，建議後續工單模板把「echo blockquote 隨 EN 同步」列入逐節處置檢查項。
- 導言 C 類判定觸發點是「格式化瓶頸宣稱被部分否定」——此類語義修正（而非新增）在 diff 上僅 2-3 行，从寧認定（否定詞）在此發揮了作用：若按 hunk 貼補會留下錯誤宣稱。現行規則運作良好，無需調整。
