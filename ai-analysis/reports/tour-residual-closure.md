# Tour 殘差清理結案報告（rc7 upgrade 後遺）

**日期**：2026-10-18　**範圍**：`.tours/` 全域＋`ai-analysis/blueprint/callstack/`　**基準 commit**：ff8b02d06e（CR-15/16 消化後 109 fails）

## 結果

`tour_validate`：**109 fails → 26 fails**（`110 tours | links=172 | fails=26`）。殘餘 26 **全屬 `.tours/archived/`**——歸檔區為 frozen corpus（anchored_commit=61590e48 舊代碼基準、人工產物、無維護價值），**文件化接受為 validate 噪音**；分域驗證可用 `--tours-dir .tours/arch`（tool 內建）。

## 各軌內容

- **相位 1（30 fails）**：DST md 手術（live/tests/node.rs → tests/integration/node.rs）＋七家族 chain_tour 重產（DST/03-風控/04-MessageBus/Adapter 聯試/Cache/LiveNode/撮合核心）。
- **相位 2（46 fails）**：五家族幀手術＋重產——時鐘（clock.rs 拆四檔、`TestClock`→`VirtualClock`）、序列化（persistence 重組；`add_file` API 真死→`ParquetDataCatalog::query` 鏈重寫；arrow FixedSizeBinary→Decimal128(38,16) 换代）、Backtest（`MatchingEngine`→`OrderMatchingEngine` 且自 backtest 搬至 **crates/execution**、`end_with_result`→`end_impl`、`load_and_merge_data`→`merge_streams`）、網路（retry 換代 bon builder `RetryManager::invocation`→`execute_retry_loop`；HTTP 棄 reqwest 改自家 transport）、實數（`decode_price` 家族滅→`decode_required_decimal_price` 等；`correct_price_raw`/`correct_raw_i64` 退出 decode 鏈、幀移除）。
- **相位 3 learn/rust/01（7 fails）**：manual 家族人工錨修（唯一認可例外）——session.rs 死錨改用 `EventStoreSession` Drop 例（event_store/kernel.rs:408）；timer.rs `impl Clone`→`#[derive(Clone)]` 重構後論證改寫。
- **codex 檢查腿**（job-mvdq7xii，webgpt READ-ONLY）：🔴2/🟡3/🟢7。🔴1=實數 08.tour `Price::fmt`（Display 語意）錨到 Debug impl——同名 `fmt` 圖解析取首匹配、validate 綠燈不保語義；修法＝幀文檔錨指 :845 使最近候選消歧＋重產（moved:30/same:7，錨點 839→845、symbol `[Debug]`→`[Display]`）。🔴2=clock-timers.md `ClockApi` 誤歸 trait（實為 struct facade）。🟡=兩處 md 行號殘差＋非 archived WARN 噪音（corrected-line／單括號判讀，屬 validator 既有行為）。

## 紀律教訓（回饋 ai-rules）

chain_tour 幀符號對同型別同名 trait impl（`Debug::fmt`/`Display::fmt`）無消歧與警示——反饋草稿：`.agent-tmp/feedback-chain-tour-fmt-ambiguity.md`（證據 path:line＋三層建議：WARN 級候選提示／md 幀 `fn[Display]` 消歧語法／validate 弱訊號比對）。

## 工作樹明細

6 個 callstack md 手術（dst/backtest-execution/clock-timers/serialization-tracks/network-clients/value-types-arithmetic）＋~73 個 .tour 重產或錨修＋manifest.toml（regen upsert）＋本報告＋upstream findings（`reports/rc7-upgrade/upstream-findings.md`：bybit `bin/ws_exec.rs` 漏 `[[bin]]` 宣告、network client_logging 死檔——上游交流用）。
