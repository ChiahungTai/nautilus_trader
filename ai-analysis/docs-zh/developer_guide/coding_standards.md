# 編碼規範（Coding Standards）

> 原文：[docs/developer_guide/coding_standards.md](../../../docs/developer_guide/coding_standards.md) · 最後對齊 `55c0e82053` · EN blob: `c1cbfbd46d9059effd740d5bacac1d44e2a8d705`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 跨語言（Rust、Python、shell 等）的編碼規範總綱：通用格式化規則、註解與命名慣例、資料載入 API 的命名語意、adapter 套件門面（facade）的 `__all__` 紀律，以及 commit 訊息格式（主旨動詞、60 字元目標、禁止 Conventional Commits）。與 [rust.md](../../../docs/developer_guide/rust.md)／[python.md](../../../docs/developer_guide/python.md) 的分工：那兩頁是單一語言的開發慣例，本頁是跨語言共用基準加上 git 提交層的規範；shell 腳本細則另見 [shell.md](../../../docs/developer_guide/shell.md)。

## 正文

## 程式碼風格

以程式碼庫作為格式化慣例的參考，再輔以下方規則。

### 通用格式化規則

以下適用於**所有**原始碼檔（Rust、Python、shell 等）：

- 只使用**空格**，絕不用硬 tab 字元。
- 行寬一般應保持在 **100 字元**以下。必要時謹慎換行。
- 使用美式英文拼字（`color`、`serialize`、`behavior`），由 `.typos.toml` 強制落實。外部 API 的拼字以精確識別字例外的形式保留。逐字資料與產生的檔案排除在外。執行 `prek run typos --all-files` 檢查整個 repository。

### Shell 腳本

Bash 是 repository 腳本的預設 shell。只有當呼叫端無法依賴 Bash 已安裝時，才使用 POSIX `sh`。腳本選擇、擴充、可攜性、結構、測試、格式化與 lint 要求，見 [Shell](../../../docs/developer_guide/shell.md)。

### 註解慣例

1. 通常在每個註解塊或 docstring **上方留一個空行**，讓它與程式碼在視覺上分離。
2. 使用 *sentence case*——首字母大寫，其餘保持小寫（專有名詞與縮寫除外）。
3. 句號後不要使用雙空格。
4. **單行註解***不得*以句號結尾，例外是它們以 URL 或行內 Markdown 連結結尾的情況。對這些例外，保留連結所需的標點。
5. **多行註解**應以逗號分隔句子（而不是每行以句號結束）。最後一行*應*以句號結尾。
6. 註解保持精簡。偏好清晰，只解釋不明顯之處——*少即是多*。
7. 避免在文字中使用 emoji 符號。

### 文件註解語氣

Rust 文件註解以**陳述語氣（indicative mood）**撰寫，例如 *"Returns a cached client."* 這符合 Rust 生態系的主流風格，讓產生的文件對終端使用者而言自然。

### 用詞與措辭

1. **錯誤訊息**：錯誤訊息中避免使用 `", got"`。依語境改用更具描述性的替代，如 `", was"`、`", received"` 或 `", found"`。
   - Bad：`"Expected string, got {type(value)}"`
   - Good：`"Expected string, was {type(value)}"`

2. **拼字**：使用 "hardcoded"（單一個字）而非 "hard-coded" 或 "hard coded"——這是較現代且被接受的拼法。

3. **錯誤變數命名**：捕捉到的錯誤／例外使用單字母 `e`：
   - Rust：用 `Err(e)` 而非 `Err(err)` 或 `Err(error)`；閉包中用 `|e|` 而非 `|err|`
   - Python：用 `except SomeError as e:` 而非 `as err:` 或 `as error:`

### 命名慣例

1. **內部欄位**：私有／內部欄位可接受縮寫（如 `_price_prec`、`_size_prec`），讓熱路徑（hot path）程式碼保持簡潔。

2. **面向使用者的 API**：公開 property、函式參數、回傳型別與 metric 名稱／標籤使用完整、具描述性的名稱（如 `price_precision`、`size_precision`）。這能防止縮寫術語洩漏進儀表板或告警。

3. **錯誤訊息與日誌**：為清晰起見使用完整單字（如 "price precision" 而非 "price prec"）。

> The user should never see abbreviated terminology.

4. **執行術語**：在公開且專案擁有的 PascalCase 型別名稱中使用 `Execution`，如 `BinanceExecutionClientConfig`。內部實作型別可保留既有的 `Exec` 名稱。`Exec` 另保留給 `ExecAlgorithmId` 與 `ExecTester` 家族、既有的 `exec_*` 名稱，以及如 `OkxExecType` 的 venue（交易場所）或協定用語。協定專屬的 wire 模型依 venue 概念命名，如 `HyperliquidExchangeAction`。既有的公開名稱、歷史 release 條目與 migration 表中的來源名稱維持原樣。

5. **runtime 限定詞**：當型別選擇或配置即時 runtime 語意時，使用 `Live`，例如 `LiveNode` 之於 `BacktestNode`、`LiveClock` 之於 `VirtualClock`。`LiveDataEngineConfig`、`LiveRiskEngineConfig` 與 `LiveExecutionEngineConfig` 家族，與可重用核心引擎配置的區分方式也相同。

   一般的 adapter client 家族則省略 `Live`，因為已連線的 client 就是預設。替代實作依其行為命名限定，如 `SandboxExecutionClient` 或 `DatabentoHistoricalClient`。明確的 live／歷史協定配對可保留 `Live`，以區分兩種實作。

6. **adapter factory 配置**：資料與執行兩類輸入分別命名為 `<Venue>DataClientConfig` 與 `<Venue>ExecutionClientConfig`。factory 直接消耗這些 client 配置，而不是另立的 factory 配置包裝器（wrapper）。`trader_id` 由 `LiveNodeConfig` 持有。venue 專屬的 `account_id` 值屬於執行客戶端配置。

#### 資料載入 API

無狀態的資料擷取使用自由函式（free function）。只有當 instance 會在多次呼叫間保留可重用的配置、快取、worker、迭代狀態或開啟中的資源時，才使用 class。不要只為了群組 static 或 class 方法而使用一個無狀態的 class。

遵循 [Polars I/O API](https://docs.pola.rs/api/python/stable/reference/io.html) 中的語意區分，並套用到 Nautilus 既有的 `load_*` 命名詞彙：

- `load_<source>_<data>`：即時（eager）讀取、正規化並物化（materialize）完整結果。
- `scan_<source>_<data>`：建立惰性（lazy）查詢或延遲執行計畫。
- `stream_<source>_<data>`：以增量方式產生（yield）記錄或批次。
- `write_<format>`：即時（eager）寫入記憶體中的結果。
- `sink_<format>`：透過惰性（lazy）或串流執行路徑寫入。

擷取功能的命名由一般到具體排列：動詞、來源、邏輯資料，再接可選的表示格式。只有當確實存在同級格式時才加入表示格式。例如，`load_binance_order_book_deltas` 優於無狀態的 `BinanceOrderBookDeltaDataLoader.load` class 或泛用的 `load_binance_data` 函式。

#### adapter 套件門面（facade）

`python/nautilus_trader/adapters/` 之下的每個套件，都是私有 `_libnautilus` 擴充之上的薄門面（facade）。每個 adapter 的 `__init__.py` 宣告一個確定性的 `__all__`，作為其公開 API 的單一真相來源（single source of truth）。`python/generate_stubs.py` 會將該清單複製進對應的 `.pyi`。因此，runtime 與 stub 的匯出完全一致。

venue adapter 暴露其標準識別常數，以及受支援的公開介面（public surface）：

- `<VENUE>`、`<VENUE>_CLIENT_ID`、`<VENUE>_VENUE`——經由 adapter `python/mod.rs` 中的 `m.add` 從 Rust 註冊
- 資料型別、`*Config`、`*Factory`、面向使用者的列舉（如 `*Environment` 與 `*ProductType`）
- 無狀態載入器（`load_*`、`stream_*`、`convert_*`）與刻意提供的工具函式（`decode_*`、`get_*_arrow_schema_map`）

保持門面（facade）精簡。不要只為了結構對等就把內部物件加進 `__all__`。這包括原始 HTTP 或 WebSocket client、wire 模型、端點 URL 解析器（`get_*_url`、`*_HTTP_URL`）與快取。以下套件會省略 venue 常數，因為這些常數對它們沒有意義：

- 資料供應商，如 `databento` 與 `tardis`。
- `blockchain` 資料 client。
- `sandbox` 執行客戶端。
- 多 venue 的 `interactive_brokers` broker。

安排 `__all__` 條目，讓排序交由 `RUF022` pre-commit 閘門（gate）負責。不要以人工排序清單。

### 格式化

1. 對於較長的程式碼行，以及引數超過兩三個的呼叫，建議的排版採用下一個邏輯縮排：在該縮排處起新行，而不是從左括號做懸掛式的「美觀」對齊。此做法節省右側空間，並讓重要程式碼保持在視野中央。這種排版在函式或方法改名後也仍然成立。

2. 右括號應放在新的一行，對齊邏輯縮排。

3. 多個懸掛參數或引數應以尾端逗號（trailing comma）結尾：

```python
long_method_with_many_params(
    some_arg1,
    some_arg2,
    some_arg3,  # <-- trailing comma
)
```

## Commit 訊息

commit 訊息使用大寫開頭、祈使語氣（imperative mood）的主旨，並點名受影響的介面（surface），可選擇加上解釋變更的內文。

### 主旨列

- 以大寫開頭的祈使動詞起頭，讓主旨描述 commit 套用後會做什麼。`Add`、`Fix`、`Improve`、`Refine`、`Update`、`Remove`、`Refactor` 與 `Standardize` 涵蓋了大半歷史。
- 點名受影響的介面（surface）——crate、adapter、子系統或型別——讓 log 保持可掃讀。
- 主旨保持 10 個字元以上，才能清楚點名受影響的介面（surface）。
- 以 60 字元以內為目標，讓 GitHub 呈現清晰、文字精簡。主旨超過此目標時，commit-message hook 會警告但不擋下。專案計畫未來強制此限制。
- 主旨不要以句號結尾。
- 不要在主旨放 issue 或 pull request 編號。GitHub 會在 squash merge 時附加 pull request 編號，任何其他引用一律屬於內文。commit-message hook 會拒絕在任何位置含 `#<number>` 的主旨。

```text
Add Decimal constructors to Instrument trait
Fix non-atomic order event application
Refine cross-platform wheel validation
Remove stale security audit exceptions
```

避免以下形式：

```text
feat(bybit): add due_post_only flag        # Conventional Commits type and scope
fix: bug                                   # lowercase, unspecific, too short
Fixed the Bybit post-only rejection flag.  # past tense, trailing period
Update stuff                               # says nothing about the surface
Fix the post-only flag (#4544)             # pull request number added by hand
Fix PR #4544 review feedback               # issue or pull request number in the subject
```

### Conventional Commits

> Do not use Conventional Commits syntax for commit messages or pull request titles.

commit 訊息與 pull request 標題**不要**使用 [Conventional Commits](https://www.conventionalcommits.org/) 語法。許多編輯器與 AI 助手預設輸出該格式，但本 repository 歷史上沒有任何 commit 使用它。type 與 scope 重複了主旨已經給出的資訊。Pull request 標題也同樣重要，因為 squash merge 會把 PR 標題變成 commit 主旨。

### 內文

內文為可選，但除了 trivial 的變更之外，都應說明**為什麼**做這個變更，而不是複述 diff。

- 內文與主旨之間以空行分隔。
- 內文各行保持 79 字元以內，與 PEP 8 及傳統 Git 工具對齊。
- 使用散文段落或項目符號，依變更特性選擇。項目符號可保持與主旨相同的祈使語氣（imperative mood），且不需結尾句號。
- 在有助於未來讀者之處附上有資訊量的超連結。

### issue 引用

- 從內文引用 issue，通常在最後一行：commit 解決該 issue 時用 `Resolves #4534`，屬部分工作時用 `Related to #4547`。
- GitHub 會在 squash merge 時把 pull request 編號附加到主旨，產生如 `Fix TWAP child-order sizing and interval validation (#4544)` 的主旨。不要手工加上該後綴。也不要在主旨其他位置引用 pull request 或 issue。主旨沒有空間容納內文能更好承載的細節，而手寫的編號會與附加的編號重複或矛盾。
- pull request 標題保持夠短，讓附加後綴之後 squash merge 的主旨仍在 60 字元以內。

## 譯註

1. 「文件註解語氣」段要求的是 Rust 文件註解採陳述語氣（indicative mood）（詳見 [rust.md](../../../docs/developer_guide/rust.md)）；Python docstring 則依 [python.md](../../../docs/developer_guide/python.md) 採祈使語氣（imperative mood）——兩頁規則不同，非矛盾。
2. 本頁無 v1 殘留（rg `nautilus_trader\.(model|common)\.` 無命中）。
3. 譯名處理：single source of truth、trailing comma、free function、wrapper、facade、hot path、gate、surface、eager／lazy 等 glossary B 類詞逐次括注；docstring、stub、factory、wire、client、worker、PascalCase、sentence case／Title Case、squash merge、Conventional Commits 依機械規則或生態慣用語保留英文；qualifier 譯「限定詞」（adapters.md 先例）、resolver 譯「解析器」、identifier 譯「識別字」（markdown_style.md 先例）、verbatim data 譯「逐字資料」、migration 表保留英文——新詞待辦已列 receipt，待 glossary 裁決。
