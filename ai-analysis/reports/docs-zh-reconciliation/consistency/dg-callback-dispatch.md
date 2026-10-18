# 文檔品質檢查報告 — developer_guide/callback_dispatch.md

**檔案**: `ai-analysis/docs-zh/developer_guide/callback_dispatch.md`（535 行，working tree 未 commit 版本，W2b 新頁批）
**基準**: EN `docs/developer_guide/callback_dispatch.md`（766 行，blob `8dc99cea1fef417167741603c3ea844499ac3a52`，對齊 commit `55c0e82053`）
**檢查日期**: 2026-10-18 · 層級：consistency 六維單檔（flash）· 新頁批複驗
**整體評分**: **94/100**（🔴 0／🟡 2／🟢 1）

工單重點（52 標題、65,536 序列圖數字）驗證成立；另發現 2 處同頁錨點連結在錨點改寫時被整鏈丟失（見精準度）。

## 機械驗證證據

| 檢查 | 命令/方法 | 結果 |
| --- | --- | --- |
| EN freshness | `git hash-object` vs 檔頭 blob vs `git rev-parse 55c0e82053:<en>` | 三相一致 `8dc99cea…`；EN 檔乾淨 → **對齊新鮮** |
| 標題對位（工單重點） | 結構腳本（略過 導讀/譯註） | **52/52 同序同級**（H1×1＋H2×14＋H3×25＋H4×12；receipt「55＝52＋3 house 節」宣稱複驗成立）；層級序列逐位相同 |
| code blocks | fence 抽取 byte diff | 1:1；序列圖為**刻意中譯**（識別符 S1(A)／S2(A)／S3(B)／R、箭頭、佇列框保留；註釋行中譯）——receipt 設計宣稱屬實，逐行 diff 見 `.agent-tmp/struct-big.out` |
| 序列圖數字（工單重點） | 逐行對照 | 「三次完成遞送計入 R」（54 行）＝"three completed deliveries charged to R"；「C 本身不消耗回呼遞送預算」（60 行）＝"C itself consumes no callback delivery budget"；S3(B) 在 S2(A) 之後（43 行）三不變量全在位 |
| 儲存上限數字 | `rg "65,536\|64 MiB\|1,048,576"` | ZH 491-493 行＝EN 716-719 行**逐字**（65,536／64 MiB／每根（root）1,048,576 次完成遞送） |
| 行內 token | 腳本反查 | EN 83 個（65 uniq）**0 missing**（`actor::drain_callbacks(budget)`、`run_with_mode`、`LiveNode::dispose`、`finish_startup_trader`、`EventSender<T>`／`DispatchSender<T>`／`DispatchMessage<T>`、`abort_run`、`end_impl`、`with_chain`、兩個 40-hex commit 等） |
| 表格列 | pipe 行計數 | **58/58**（術語 10＋實作限制 10＋邊界圖 12＋排空結果 8＋ComponentAccessError 5＋CallbackDispatchError 10＋跨執行緒銷毀 4——各含表頭分隔，與 receipt 分項統計一致） |
| 錯誤訊息原文 | 目視＋token 反查 | `Cannot access {resource} during {operation}…`×3、`Cannot read…`／`Cannot modify…`、8 個 CallbackDispatchError 訊息、`Callback dispatch failed before disposal cleanup: ...`／`Failed to clear callback dispatch during disposal: ...` 全部逐字保留（含 `{resource}`／`{operation}` 佔位符，譯註-4 慣例） |
| 連結清單 | `rg -o '\]\([^)]+\)'` 兩檔對照 | EN 38 條 vs ZH 43 條；EN 20 條同頁錨點中 **18 條**轉為 `docs/developer_guide/callback_dispatch.md#<en-anchor>`（14 個唯一錨點），**2 條被丟失**（`#runtime-integration` EN:67→ZH:65 純文字；`#draining-and-progress` EN:324→ZH:238 純文字）——見 🟡 |
| term_gate | corpus 跑法 | **exit 0**（330 strict B-pairs, 0 bare occurrences）——receipt 修正輪 5 處補注後歸零維持 |
| link_check | corpus 跑法 | **exit 0**（1968 links all resolve）——14 個 EN 錨點與跨頁錨點（design_principles#queued-callback-dispatch-requirements、architecture#cache、actors#lifecycle、rust#dataactornative-methods、plugins#boundary-rules）全解析 |

## 檢查結果

### 1. 自洽性 ✅

- dispatch＝派發／delivery＝遞送／handler＝處理器（handler）全頁零混用（actors.md 頁尾詞彙聲明家族）；回呼（callback）逐次括注（receipt 宣稱 105 次）；根（root）／槽位（slot）／捕獲（capture）／受理（admission）術語表（71-78 行）定義後全文貫徹。
- cleanup「清理」vs teardown「清理（teardown）」的兩詞對映全頁一致（141、156、252、299、317、341、359、365-372、448 行）；致命（fatal）／閂住／停滯／失控診斷家族用語統一。
- 實作限制表（82-91 行）8 列「已實作／限制」兩欄與正文各節細節互證無矛盾（例：儲存限制節 495 行「不確立可持續的事件速率…不暴露任何使用者配置」＝表列「不是行程總記憶體上限。無使用者配置」）。

### 2. 矛盾性 ✅

- 佇列遞送未啟用的總宣稱（:::info 14-16 行）與後文所有「尚未實作／啟用要求」表述（186、226、241、269、411 行）一致，無一處暗示已啟用。
- `Active` vs `Stalled` 對比精確（426 行）：`Active`「操作層的拒絕，本身不閂住致命（fatal）失敗」但「live 執行迴圈仍會因這個排空錯誤退出」；忙碌佇列頭（busy head）「確實會閂住 `Stalled`」——receipt 高風險要點複驉成立。
- 排空結果表（309-315 行）五列（空佇列／預算耗盡／遞延進入／未完成預留／忙碌佇列頭）與 317 行收束段（「錯誤結果不附遞送計數」「耗盡槽位（slot）預算不是停滯」）逐列相容；與 238 行「致命（fatal）的停滯遞送規則仍然適用」跨節一致。
- 邊界圖 10 列（151-162 行）三欄語義（既有整合≠已驗證）與 149 行「最後一欄陳述的是測試要求，不是已完成的驗證」導語一致；「保持排隊」（queued）與「結算」（settles）對比逐列保留（153-155 行）。

### 3. 順序（對照 EN）✅

52 標題 1:1 同序同級（H4 群組——啟動順序／Standalone 生命週期限制／託管執行的取消與棄置等 12 個——層級與位置逐位相同）；:::info×3／:::tip×1／:::warning×3 同型同位；處置清理 ordered list（201-203 行）與失敗清理四步（367-370 行）＝EN 271-275／523-527。

### 4. 自包含 ⚠️（2 個 🟡 歸此）

- 43 條連結全解析（corpus 全綠）；crates 五個原始碼連結（164 行）與兩個測試連結（240、244 行）目標存在。
- 🟡-1（65 行）：EN 67-68 的 `[Backtest settlement and live scheduling](#runtime-integration)` 於譯文中成為純文字「回測結算與 live 排程」——讀者失去跳轉 runtime 整合節（或 EN 原文對應節）的導航。
- 🟡-2（238 行）：EN 324 的 `[fatal stalled-delivery rule](#draining-and-progress)` 於譯文中成為純文字「致命（fatal）的停滯遞送規則」——同上失去導航。譯註-3（533 行）宣稱「原文同頁錨點已改指原文路徑＋錨點」，20 條中 18 條遵守、2 條丟失，宣稱與實況有小缺口。

### 5. 精準度 ✅（除連結丟失外零偏差）

- 逐段對照 EN 766 行：序列圖、術語表、排序與重入（含「巢狀發布不得超越較早發布的待決遞送」99 行）、快取狀態與資格（E1/E2 例子 121 行）、有界進展、排空邊界設計導言（**runtime 掌管排程**粗體 133 行）、standalone 限制（「不得靜默退回同步遞送，也不得讓回呼（callback）未被遞送」184 行雙否定）、處置三步、待決報告測試、私有原語（admission 四 bullet 298-301、unwind 排空 327）、根與預算、保留工作、失敗清理四步、同步命令（譜系三態 434-436）、live 通道（thread-local＋外來執行緒 panic 458 行）、儲存限制、後端相容性——語義逐句核對無偏差。
- receipt 高風險三要點複驗：序列圖三不變量（見證據表）、邊界圖三欄（見矛盾性）、`Active` 不閂 fatal（見矛盾性）——全數成立。
- 「`Active` 是操作拒絕…live 執行迴圈仍會因這個排空錯誤退出；節點若在運行中，則發起關閉」（426 行）＝EN 609-610 逐義。

### 6. Signal/Noise ✅

- 導讀一段完成規格頁定位＋與 actors.md 的詞彙分工（處理器（handler）兩種語境）＋政策面/現況面入口；譯註五條皆高價值（詞彙聲明含 design_principles 舊形「傳遞」待統一的跨頁揭露、新詞清單、錨點慣例、錯誤訊息不譯慣例、v1 聲明）。
- 表格逐欄譯且變體名/訊息字串原樣；序列圖中譯但結構與識別符完整；無段落重複。

## 問題清單

| 優先級 | 維度 | 行號 | 描述 |
| --- | --- | --- | --- |
| 🟡 | 自包含（連結丟失） | 65 | EN:67 `[Backtest settlement and live scheduling](#runtime-integration)` 譯文為純文字，同頁錨點轉換時整鏈丟失（其餘 18 條同款錨點皆轉為 EN 路徑＋錨點）；補 `[回測結算與 live 排程](../../../docs/developer_guide/callback_dispatch.md#runtime-integration)` 即修。 |
| 🟡 | 自包含（連結丟失） | 238 | EN:324 `[fatal stalled-delivery rule](#draining-and-progress)` 譯文為純文字，同上丟失；補連結指向 `…#draining-and-progress` 即修；兩處修復後譯註-3 的「已改指原文路徑＋錨點」宣稱即完全屬實。 |
| 🟢 | 順序（corpus 慣例） | 533 | 同頁錨點採「EN 路徑＋EN 錨點」慣例，與 behavioral_models／python_adapters 新頁的「譯文中文標題錨點」慣例並存（corpus 舊頁兩種先例皆有）；Final 波收斂為單一慣例時一併處理（behavioral_models receipt 已登記同議題）。 |

## 改善建議

1. （🟡 應修，兩處皆單點）65 行與 238 行補回兩條錨點連結（照本頁既有 18 條的 EN 路徑＋錨點形）；修後本頁可達全綠。
2. （🟢 可選）同頁錨點慣例分歧（EN 錨點 vs 中文錨點）登記 Final 波統一裁決，跨三頁一併收斂。
