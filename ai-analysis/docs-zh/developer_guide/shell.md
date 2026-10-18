# Shell 腳本（Shell Scripts）

> 原文：[docs/developer_guide/shell.md](../../../docs/developer_guide/shell.md) · 最後對齊 `55c0e82053` · EN blob: `361c36917661f4339b7dec3cc3a8b29ad2afcee0`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁定義 repo 內 shell 腳本的完整慣例：何時值得寫腳本（與 GitHub Actions、Makefile 的職責分工）、副檔名與 shebang 選擇、可攜性目標（Bash 3.2 語言下限、GNU／BSD 工具差異）、擺放與命名、可靠執行的結構要求、與 Make 及 GitHub Actions 的整合邊界、`shfmt` 與 ShellCheck 的格式化及 lint，以及配套測試（companion test）與審查檢查清單。修改 `scripts/`、`scripts/ci/`、`.pre-commit-hooks/` 或各元件目錄下的 shell 檔之前，以本頁為準。

## 正文

本頁定義何時建立 shell 腳本，以及如何命名、撰寫、呼叫與測試它。預設使用 Bash。只有當支援的呼叫端無法依賴 Bash 已安裝時，才使用 POSIX `sh`。

本政策適用於 repo 內所有 shell 檔，包括 `scripts/`、`scripts/ci/`、`.pre-commit-hooks/` 與各元件目錄。

## 何時撰寫腳本

新增腳本前，先搜尋是否已有提供該行為的腳本、Make target 或已安裝工具。當腳本能讓程序性邏輯擁有單一可測試、可 lint 的真相來源時，才新增腳本。

| 位置           | 負責                                     | 委派                          |
| -------------- | ---------------------------------------- | ----------------------------- |
| GitHub Actions | 事件、權限、matrix、runner、機密與 hosted action | 多步驟 shell 行為        |
| `Makefile`     | 可發現的任務、依賴、變數與並行上限         | 非平凡控制流                  |
| Shell 腳本     | 驗證、可重用的命令序列、重試與轉換         | workflow 編排與建置依賴管理   |

以下情況優先寫腳本：

- 同一命令序列被多個 workflow、Make target 或開發者任務使用。
- GitHub Actions 的行內步驟包含分支、迴圈、重試或錯誤處理，值得在 workflow 之外測試。
- Make recipe 的程序性邏輯多到引號處理、錯誤傳播或平台行為變得難以審查。
- 重複的維護或發布任務能受益於 ShellCheck、`shfmt` 與聚焦測試。

命令很短、只用一次、且寫在呼叫端更清楚時，保持行內。不要只為了多一個檔案，去包裝一條穩定的命令。

抽出 GitHub Actions 邏輯時，把 `${{ github.ref }}` 這類運算式、權限、機密選擇與 runner 選擇留在 workflow 內；一般值透過參數或環境變數傳給腳本。

> The script's exit status must remain the step's exit status.

腳本的結束狀態必須就是該步驟的結束狀態。

## 選擇 shell 與副檔名

副檔名標示的是 shell 語言，而不是檔案是否可執行或可被 source。

| 副檔名 | 直譯器     | 用途                                               |
| ------ | ---------- | -------------------------------------------------- |
| `.bash` | Bash       | 新腳本與可被 source 的 Bash 檔的預設。              |
| `.sh`  | POSIX `sh` | 僅當支援的呼叫端確實需要在沒有 Bash 的環境執行。    |

`.bash` 檔使用 `#!/usr/bin/env bash`，`.sh` 檔使用 `#!/usr/bin/env sh`。即使 Make 或 GitHub Actions 透過 `bash` 或 `sh` 呼叫該檔案，也要保留 shebang。工具與直接呼叫端靠它辨識直譯器。

一般開發、Make 與 CI 腳本偏好 Bash：repo 已經依賴它，且其特性讓非平凡的 shell 程式碼更清楚。這些特性包括 `pipefail`、`[[ ... ]]`、陣列、程序替換（process substitution）與函式區域變數。

小型啟動程序或包裝器（wrapper）腳本的支援介面，可能本身就必須避免依賴 Bash。只有這類腳本才使用 POSIX `sh`。要在目標 `/bin/sh` 之下測試腳本。語法簡單本身不足以證明 POSIX 相容。

既有檔名早於本副檔名政策，因此部分 `.sh` 檔內含 Bash。以其 shebang 為真相來源。不要只為了改副檔名而重命名既有腳本。本政策適用於新檔案，以及已更新每個呼叫點與文件的有範圍重命名。

## 定義可攜性目標

腳本必須支援其呼叫端會運行的所有平台。除非用途明確聲明更窄的目標，否則以 Linux、macOS、以及透過 Git Bash、MSYS2 或 WSL 的 Windows 為撰寫對象。

以 Bash 3.2 作為預設語言下限，因為支援的 macOS 系統都具備它。除非每個呼叫端都配置了更新版本，否則避免 Bash 4+ 特性。常見 Bash 4+ 特性與可攜替代方案包括：

| 特性                             | Bash 版本 | 可攜替代                  |
| -------------------------------- | --------- | ------------------------- |
| 關聯陣列（`declare -A`）         | 4.0+      | 檔案、簡單陣列或函式      |
| `readarray` / `mapfile`          | 4.0+      | `while read` 迴圈         |
| `${var,,}` / `${var^^}`          | 4.0+      | 用 `tr` 轉換大小寫         |

當每個 workflow 呼叫端都保證該環境時，僅供 CI 使用的腳本可以使用較新的 Bash 版本或平台特定工具。將該限制記載在依賴它的程式碼附近。放在 `scripts/ci/` 路徑下，本身並不讓腳本成為 Linux 專屬——CI 也使用 macOS 與 Windows runner。

### 系統工具

優先使用 GNU 與 BSD 工具都支援的選項。沒有共同形式時，偵測能力或作業系統，並將兩種形式都實作。

| 操作        | GNU 形式      | BSD／macOS 形式 | 可攜做法                                       |
| ----------- | ------------- | --------------- | ---------------------------------------------- |
| 原地 `sed`  | `sed -i`      | `sed -i ''`     | 使用備份後綴如 `sed -i.bak`，事後移除。        |
| 檔案大小    | `stat -c '%s'` | `stat -f '%z'` | 嘗試或選擇支援的形式。                          |
| SHA-256     | `sha256sum`   | `shasum -a 256` | 偵測可用命令，保持輸出處理一致。               |
| 標準路徑    | `readlink -f` | 無共同形式      | 避免使用，或從已知目錄以 `pwd` 解析。          |
| 擴充比對    | `grep -P`     | 無共同形式      | `grep -E` 能表達同樣 pattern 時改用它。        |
| 奈秒時間    | `date +%N`    | 無共同形式      | 用既有的 run ID 或 `$RANDOM` 做快取破壞（cache busting）。 |

為路徑與展開加上引號，讓空格不會改變參數邊界。不要假設檔案系統路徑區分大小寫。只有在從腳本所在位置（而非呼叫端的工作目錄）解析出 repo 根目錄之後，才使用 repo 相對路徑。

只使用文件所載開發或 runner 環境會安裝的命令。若必須使用可選命令，以 `command -v` 檢查它，並說明如何安裝或替代。repo 透過 `.gitattributes` 以 LF 行尾儲存文字。不要加入平台特定的行尾。

## 腳本擺放與命名

- 一般開發與維護命令放在 `scripts/`。
- workflow 專屬的建置、測試、發布與驗證命令放在 `scripts/ci/`。
- 由 pre-commit 呼叫的 repo 檢查放在 `.pre-commit-hooks/`。
- 當搬進 `scripts/` 會掩蓋腳本歸屬時，元件專屬腳本留在元件旁。

- `scripts/` 與元件目錄之下，使用小寫 kebab-case。回歸腳本命名為 `test-<script-name>.bash` 或 `test-<script-name>.sh`，讓受測配對放在一起。
- `.pre-commit-hooks/` 之下，使用小寫 snake_case，並沿用既有的 `check_*` 與 `test_check_*` 命名家族。

每個腳本專注於單一任務；新邏輯與既有職責相同時，擴充既有腳本。

## 可靠執行的腳本結構

獨立 Bash 腳本的開頭應為：

```bash
#!/usr/bin/env bash
set -euo pipefail
```

獨立 POSIX `sh` 腳本使用 `set -eu`。POSIX 未定義 `pipefail`，因此當失敗必須傳播時，要明確檢查管線行為。若腳本無法使用這些選項，說明使該選項不安全的具體控制流。

遵循以下要求：

- 改變狀態之前，先驗證必要參數與環境變數。無效輸入時印出精簡的用法說明，並以非零狀態結束。
- 為參數展開加上引號。引數清單使用 Bash 陣列，而非組命令字串，且不要使用 `eval`。
- 呼叫端會擷取結果時，機器可讀輸出走標準輸出，診斷訊息走標準錯誤。
- 例行狀態輸出的結尾不加句號。輸出是完整的解釋或診斷句子時，保留標點。
- 暫存檔以 `mktemp` 建立、以 `trap` 註冊清理，且清理僅限於腳本確實建立的路徑。
- 重試要有上限、最終失敗要回報，請求的操作未完成時回傳非零狀態。
- 不要印出機密，也不要在處理憑證時啟用命令追蹤。機密透過環境變數或工具支援的機密輸入傳遞。
- 註解只用於命令本身說不清楚的限制或行為。

使用者或工具會以 `./path` 呼叫時，給獨立腳本可執行權限。可被 source 的檔案不需要可執行權限。優先在子程序中執行腳本。只有呼叫端必須共享其函式或 shell 狀態時，才 source 該檔。

可被 source 的 Bash 檔不得呼叫 `exit`，也不得改變呼叫端的 shell 選項。從函式回傳錯誤，讓呼叫端自選錯誤政策。使用 `${BASH_SOURCE[0]}` 而非 `$0` 解析原始檔位置。

若腳本需要多個函式：

1. 先定義 `main`。
1. 被呼叫函式放在其呼叫端之下。
1. 所有定義完成後才呼叫 `main "$@"`。

這讓任務在檔案頂部可見，同時確保執行開始前每個函式都已存在。

## 與 Make 及 GitHub Actions 整合

Make target 應提供開發者執行的穩定、可發現命令。target 依賴、建置變數與並行上限留在 Makefile，再以明確的直譯器呼叫腳本。例如 `check-generated-drift` target 把程序性工作委派給 `scripts/ci/check-generated-drift.bash`。

GitHub Actions 應透過具名環境變數提供 workflow 情境，並在可行處呼叫本地也在使用的同一腳本。build workflow 遵循此邊界：它擁有 Python matrix 條件與 `TARGET_DIR`，然後呼叫 `scripts/ci/check-generated-drift.bash`。

當腳本同時也是本地命令時，把 GitHub 專屬輸出檔留在 workflow 邊界，例如 `$GITHUB_OUTPUT` 與 `$GITHUB_ENV`。專門為 GitHub Actions 而設的腳本，在該整合就是其明示用途時，可以寫入這些檔案。

## 格式化與 lint

pre-commit 配置以 `shfmt` 格式化 shell 檔：兩格縮排、case 分支縮排、一致的重新導向間距，並使用 Bash parser。接著 ShellCheck 檢查引號、展開、控制流、可攜性與常見命令錯誤。`.pre-commit-config.yaml` 中釘選的 hook 是工具版本與選項的真相來源。

對確切變更的腳本執行兩個 hook：

```bash
prek run shfmt --files scripts/ci/test-wheel.bash
prek run shellcheck --files scripts/ci/test-wheel.bash
```

`shfmt` 會就地更新檔案。執行 ShellCheck 前先檢視其變更。ShellCheck 依 shebang 選擇語言，因此帶有 `#!/usr/bin/env sh` 的 `.sh` 檔會接受 POSIX 檢查，即使格式化器使用的是通用 Bash parser。

ShellCheck 抑制（suppression）放在適用的最窄一行。若程式碼本身呈現不出該限制，就在附近加註原因。不要為了讓單一腳本安靜，就在整個 repo 停用某項檢查。

repo 也會拒絕沒有 shebang 的可執行檔、混合行尾、行尾空白與未解決的合併標記。這些檢查補足 ShellCheck。它們無法取代執行時測試。

## 測試行為

執行能涵蓋變更分支與失敗路徑的最小測試。對可能脫離 workflow 獨立回歸的邏輯，加上配套測試（companion test）。這包括解析、多分支決策、重試與清理、政策檢查，以及實質的外部副作用。

領域級測試套件可以涵蓋多個協作腳本。當該套件會呼叫薄包裝器（wrapper）並證明其行為時，薄包裝器（wrapper）不需要一對一測試。

每個配套測試（companion test）：

- 在 `mktemp -d` 之下建立隔離狀態，並在結束時移除。
- 透過臨時 `PATH` 提供假的外部命令，而非修改 production 程式碼。
- 使用相異輸入，並對輸出、結束狀態與副作用做精確斷言。
- 存在這些路徑時，涵蓋成功、無效輸入、依賴失敗與清理。
- 必要的測試命令不可用時要失敗。以「通過」收場的跳過並不驗證行為。
- 從 `make test-scripts` 執行——它是 CI 使用的腳本測試清單。

腳本有多個作業系統上的呼叫端時，平台敏感的變更要在每個呼叫端的相關 CI matrix 上演練。

> A Linux test plus clean ShellCheck output does not prove macOS or Windows behavior.

Linux 測試加上乾淨的 ShellCheck 輸出，證明不了 macOS 或 Windows 行為。

## 審查檢查清單

- 該行為無法由既有腳本、Make target、已安裝工具或簡單的原生 workflow 功能提供。
- GitHub Actions、Make 與腳本各自擁有 workflow 中正確的部分。
- 副檔名、shebang、可執行模式與文件記載的可攜性目標彼此一致。
- 腳本不依賴呼叫端的工作目錄即可執行。
- 參數、失敗、暫存檔、重試、輸出與機密都有明確處理。
- 最終變更的檔案通過聚焦行為測試、`shfmt` 與 ShellCheck。
- 每個呼叫點、workflow 路徑過濾器與文件都使用最終檔名。

## 譯註

1. shell 生態詞（Bash／POSIX sh、shebang、`pipefail`、Make recipe、runner、matrix、`shfmt`／ShellCheck／prek、kebab-case／snake_case）依生態慣例保留英文；"source"（以 `.` 或 `source` 載入腳本）保留英文動詞用法。
2. 「可被 source」的譯法對應 sourceable——指檔案設計為被呼叫者載入共享函式與 shell 狀態，與「獨立執行」相對。
3. 本頁無 v1 深 import 殘留。
4. 譯名與 glossary 對帳（本次對齊更新）：wrapper 譯「包裝器（wrapper）」、process substitution 譯「程序替換（process substitution）」、cache busting 譯「快取破壞（cache busting）」、companion test 譯「配套測試（companion test）」——皆已登錄 glossary B 表，每次括注；portability 譯「可攜性」、secret 譯「機密」、regression 譯「回歸」、bootstrap 譯「啟動程序」——glossary C 表自然化，不括注；production 為 glossary A 表詞，保留英文。仍未登錄 glossary 的詞本次處理（建議已列於本頁 receipt，待裁決）：canonical path 譯「標準路徑」、suppression 譯「抑制（suppression）」。
