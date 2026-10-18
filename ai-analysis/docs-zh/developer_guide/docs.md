# 文件風格（Docs Style）

> 原文：[docs/developer_guide/docs.md](../../../docs/developer_guide/docs.md) · 最後對齊 `55c0e82053` · EN blob: `f88776270c53ec2d572f8b854510ee127b9d7277`
> 譯名依據：[glossary](../../glossary.md) · [目錄](../../README.md)

## 導讀

本頁是 NautilusTrader 文件站的寫作風格規範：以 Divio 四類型（教學（Tutorial）／操作指南（How-to guide）／解說（Explanation）／參考（Reference））為骨幹的文件分類、語言與語氣、Markdown 表格與標題慣例，以及 fumadocs MDX 元件（Tabs、Steps、Accordions 等）的使用時機。它與 [Markdown 風格](../../../docs/developer_guide/markdown_style.md)指南分工——後者是 Markdown 語法與格式的共享基線（`.markdownlint.jsonc` 強制其機械子集），本頁只補 NautilusTrader 文件特有的取捨。

## 正文

請以本指南處理 NautilusTrader 的文件風格與寫作實踐。

[Markdown 風格](../../../docs/developer_guide/markdown_style.md)指南是 Markdown 語法與格式的共享基線，`.markdownlint.jsonc` 強制其中可機械檢查的子集。本指南只涵蓋 NautilusTrader 文件特有的部分，不重複該基線。

## 一般原則

- 偏好簡單的結構與精簡可讀的行文。
- 使用一致的慣例、風格與模式。
- 為不同技術背景的使用者而寫。

## 文件類型

多數頁面應歸入四種類型之一（[Divio 文件系統](https://docs.divio.com/documentation-system/)）。在單一頁面混合類型，會更難讀也更難維護。

| 類型                 | 用途                     | 區段              |
| -------------------- | ------------------------ | ----------------- |
| **教學（Tutorial）** | 帶著讀者走完一項任務來學 | `tutorials/`      |
| **操作指南（How-to guide）** | 解決特定問題     | `how_to/`         |
| **解說（Explanation）** | 釐清設計與架構         | `concepts/`       |
| **參考（Reference）** | 描述機制本身             | `api_reference/`  |

兩個區段是例外：

- `getting_started/` 結合教學（Tutorial）式的導覽與安裝指示，作為入門路徑。
- `integrations/` 頁面混合參考（Reference）內容（能力、代號（symbol）體系（symbology））與操作指南（How-to guide）內容（安裝、配置）。因此，每個 venue 頁面自成一體。

不屬於特定 venue 的獨立 how-to 內容放在 `how_to/`。

### 選擇正確的類型

- **你的頁面是帶新手走過一段學習歷程嗎？** 教學（Tutorial）。
- **它是為已熟悉系統的人回答「我要怎麼……？」嗎？** 操作指南（How-to guide）。
- **它解釋某個東西為什麼是這樣運作嗎？** 解說（Explanation）。
- **它列出 class、配置欄位、enum 或能力嗎？** 參考（Reference）。

> A tutorial says "do this, then this, then this." The author picks the path.
> A how-to guide says "here is how to achieve X." The reader already knows they want X.

教學（Tutorial）說的是「做這個，然後這個，再這個」——路徑由作者挑選。操作指南（How-to guide）說的是「達成 X 的方法是這樣」——讀者已經知道自己要 X。保持兩者分明：

- 教學（Tutorial）不應預設先備知識。
- 操作指南（How-to guide）不應教背景概念。

某類型需要引用另一類型時，用連結而非內嵌。例如配置 `LiveNodeConfig` 的操作指南（How-to guide），應連結到 API 參考（Reference）文件查欄位定義，而不是再列一遍。

## 語言與語氣

- 儘量用主動語態（「配置 adapter」，而非「adapter 應被配置」）。
- 描述現有功能用現在式。
- 未來式只用於規劃中的功能。
- 避免不必要的行話。技術術語首次出現時先定義。
- 直接而精簡。避免 "basically"、"simply"、"just" 之類的填充詞。
- 清單使用平行結構。各條目的語法模式保持一致。

## Markdown 表格

表格語法、管線對齊與分隔列留白，遵循 [Markdown 風格](../../../docs/developer_guide/markdown_style.md#tables)指南。

### 備註與描述

- 所有備註與描述都要以句號結尾。
- 備註精簡但有信息量。
- 使用 sentence case（僅首字母與專有名詞大寫）。

### 範例

```markdown
| Order Type             | Spot | Margin | USDT Futures | Coin Futures | Notes                   |
| ---------------------- | ---- | ------ | ------------ | ------------ | ----------------------- |
| `MARKET`               | ✓    | ✓      | ✓            | ✓            |                         |
| `STOP_MARKET`          | -    | ✓      | ✓            | ✓            | Not supported for Spot. |
| `MARKET_IF_TOUCHED`    | -    | -      | ✓            | ✓            | Futures only.           |
```

### 支援指示符

- 支援的功能用 `✓`。
- 不支援的功能用 `-`（不用 `✗` 或其他符號）。
- 為不支援的功能加備註時，用斜體強調：`*Not supported*`。
- 原因重要時，讓不支援備註具體：venue 缺口用 `*Not supported by <venue>*`，adapter 缺口用 `*Not currently implemented*`。
- 無內容可填時，讓儲存格留空。

## 程式碼參照

行內程式碼與 fence 程式碼塊，遵循 [Markdown 風格](../../../docs/developer_guide/markdown_style.md#code)指南。

引用程式碼位置時，使用 `file_path::function_name` 或 `file_path::ClassName`，而非行號——行號會隨程式碼變動而過時。

## 標題

標題的樣式、大小寫與層級，遵循 [Markdown 風格](../../../docs/developer_guide/markdown_style.md#headings)指南：頁面標題用 title case（標題式大小寫），其下用 sentence case。

NautilusTrader 對 `index.md` 頁面設一個例外：指名個別文件的標題與導覽連結，使用目標文件確切的 H1 標題（含其大小寫）。通用區段標題則維持 sentence case。

不論標題層級，專有名詞（產品名、技術、公司、縮寫）一律大寫。

## 清單

清單標記、排序與縮排，遵循 [Markdown 風格](../../../docs/developer_guide/markdown_style.md#lists)指南。

條目是完整句子時，以句號結尾。

## 連結與參照

連結文字、連結樣式與圖片，遵循 [Markdown 風格](../../../docs/developer_guide/markdown_style.md#links-and-images)指南。

適當時引用外部文件。

## 技術術語

- 能力矩陣以 Nautilus 領域模型為基礎，而非交易所特定術語。
- 為清晰起見，必要時以括號或備註提及交易所特定術語。
- 全文件術語保持一致。

## 範例與程式碼樣本

- 提供實際可運作的範例。
- 包含必要的 import 與情境。
- 使用寫實的變數名與值。
- 對範例中不明顯的部分加註解。

## 提示區塊（Admonitions）

用提示區塊（admonition）突顯重要資訊：

| 提示區塊（admonition） | 用途                                   |
| ---------------------- | -------------------------------------- |
| `:::note`              | 補充情境——有助釐清但非必要。           |
| `:::info`              | 讀者應知道的重要資訊。                 |
| `:::tip`               | 實用建議或最佳實踐。                   |
| `:::warning`           | 潛在陷阱或重要注意事項。               |
| `:::danger`            | 可能導致資料遺失或系統故障的嚴重問題。 |

> Avoid overusing admonitions. Too many diminish their impact.

避免浮濫使用提示區塊（admonition）。數量太多會削弱其效果。

## MDX 元件

文件站（fumadocs）提供內建 MDX 元件，所有 `.md` 檔皆可使用，不需 import。

### Tabs

語言特定或變體內容使用頁籤（tab）。Rust 列在 Python 之前，讓 Rust 成為預設（最左側）頁籤。

程式碼範例中，為相鄰的 fence 程式碼塊加上 `tab="..."`：

```markdown
\`\`\`rust tab="Rust"
let params = Params::from([("close_position", true.into())]);
\`\`\`

\`\`\`python tab="Python"
strategy.submit_order(order, params={"close_position": True})
\`\`\`
```

表格或其他內容，則將每個變體包在 `<Tabs>` 與 `<Tab>` 之中。金融商品（instrument）的欄位表就採用此法，讓每種語言顯示單一型別欄，而非 Rust 與 Python 欄並列。內容的上下各留一個空行，Markdown 才會正確 render。

```markdown
<Tabs items={["Rust", "Python"]}>
<Tab value="Rust">

| Field           | Type           | Required/default | Notes                   |
| --------------- | -------------- | ---------------- | ----------------------- |
| `instrument_id` | `InstrumentId` | Required         | Stored as `id` in Rust. |

</Tab>
<Tab value="Python">

| Field           | Type           | Required/default | Notes |
| --------------- | -------------- | ---------------- | ----- |
| `instrument_id` | `InstrumentId` | Required         |       |

</Tab>
</Tabs>
```

### Steps

逐步程序使用 `Steps` 與 `Step`。

```markdown
<Steps>
<Step>
Configure the adapter.
</Step>
<Step>
Start the trading node.
</Step>
</Steps>
```

### Accordions

可摺疊內容使用 `Accordions` 與 `Accordion`。

```markdown
<Accordions>
<Accordion title="Advanced configuration">
Content here.
</Accordion>
</Accordions>
```

### Files

目錄樹視覺化使用 `Files`、`Folder` 與 `File`。

```markdown
<Files>
<Folder name="src" defaultOpen>
<File name="main.rs" />
<File name="lib.rs" />
</Folder>
</Files>
```

### Cards

連結內容網格使用 `Cards` 與 `Card`。

```markdown
<Cards>
<Card title="Getting started" href="/latest/getting_started" />
<Card title="Concepts" href="/latest/concepts" />
</Cards>
```

### TypeTable

參數或型別的文件表格使用 `TypeTable`。

## API 文件

- 清楚記載參數與回傳型別。
- 複雜 API 附使用範例。
- 解釋任何副作用或重要行為。
- 參數描述精簡但完整。

## 譯註

1. Divio 四類型（Tutorial／How-to guide／Explanation／Reference）是文件方法學的專有名稱，同時對應 repo 目錄（`tutorials/`、`how_to/`、`concepts/`、`api_reference/`），採 B 類中譯加括注。
2. Tabs／Steps／Accordions／Files／Cards／TypeTable 為 fumadocs MDX 元件的字面元件名（`.md` 檔中直接使用的 API），各節標題與程式碼保留英文，說明文字以中文解釋用途。
3. "sentence case／title case" 依 [markdown_style](../../../docs/developer_guide/markdown_style.md) 譯文先例保留英文並附說明。
4. 本頁無 v1 深 import 殘留。
5. glossary 詞況（2026-10-18 核實）：admonition（提示區塊（admonition））、symbology（代號體系（symbology））均已登錄 glossary B 表（每次括注；本頁 symbology 用疊注形「代號（symbol）體系（symbology）」，沿 instruments 群先例——symbol 與 symbology 兩 B 詞各自括注）；fence 已列 glossary A 表群組行（框架與生態詞）保留英文；tab／onboarding 已登錄 C 表（譯「頁籤／入門」，docs 頁從寬處理先例），render 仍不入表（corpus 分裂：docs 頁保留 EN、visualization 頁自然化「渲染」）。
