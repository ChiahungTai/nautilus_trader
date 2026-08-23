# Serialization 三軌 callstack（mech-7）

> **讀者**：排查「資料存進去讀出來不一樣」（精度／編碼漂移）、或評估「改 codec 誰受影響」的人。
> **定位**：callstack-plan mech-7——crates/serialization 三軌（[plan](../callstack-plan.md)；交叉 [.tours README Finding #21](../../../.tours/README.md)，本檔已實讀驗證）。
> **行號快照**：本 working tree 實讀（fork 持續 rebase on upstream nightly——行號會漂，符號名為主鍵，pattern 雙錨自動校正）。
> **交叉引用**：[crates/AGENTS.md](../../../crates/AGENTS.md)、docs/concepts/data/index.md（Parquet catalog 使用面）、docs/concepts/message_bus.md（外部 bus 設定）。

## 1. 入口總表

三格式分工：**Arrow=持久化軸**（catalog/Parquet 批次資料）、**capnp/SBE=線格式軸**（msgbus 外部發布）；JSON/MsgPack 兩軸皆可用（serde 泛型）。

| 入口 | 軌 | 觸發／消費者 |
|---|---|---|
| `ParquetDataCatalog.write_bars()` 等（py） | Arrow 寫入 | Python catalog 批次寫入（回測資料準備） |
| `write_data_enum()`／`write_to_parquet()`（rs） | Arrow 寫入 | Rust 直呼（backtest/catalog_operations） |
| `add_file()`（catalog session） | Arrow 讀回 | 回測節點 DataFusion 串流供資料 |
| `BarDataWrangler` 等 5 個 wrangler（py） | Arrow 讀回 | Python 端 record batch bytes→domain objects |
| `forward_external_message()` | 線格式出站 | live node msgbus egress（依 category 選 encoding） |
| `publish_messages()`／`stream_messages()` | 線格式運輸 | Redis stream backend（四欄位 envelope） |
| `republish_external_msgbus_message()` | 線格式入站 | live node ingress→decode→回內部 bus |

**環境警語**：「讀回來精度不對」在 wrangler 軸＝**建構時 metadata 沒帶對**（讀檔不自適應、不用檔案 schema metadata）——不是讀檔 bug（見場景 3/4 與 §6）。

## 2. 主 call stack

### 場景 1：Arrow 寫入——精度 metadata 在寫入時定型

```
write_bars crates/persistence/src/python/catalog.rs:218  # Python catalog 寫入入口（write_quote_ticks 等同型）
└── write_to_parquet crates/persistence/src/backend/catalog.rs:582  # 混合 identity/精度即 bail（fail-loud）
    ├── data_to_record_batches crates/persistence/src/backend/catalog.rs:1205  # 按批切 chunk 編碼
    │   ├── chunk_metadata crates/serialization/src/arrow/mod.rs:308  # 首元素 metadata=整批 schema metadata
    │   │   └── Bar::metadata() crates/serialization/src/arrow/bar.rs:129  # 值級：open/volume precision 上報
    │   │       └── Bar::get_metadata() crates/model/src/data/bar.rs:1134  # bar_type+instrument_id+雙精度→HashMap
    │   └── Bar::encode_batch() crates/serialization/src/arrow/bar.rs:77  # raw 定點 to_le_bytes→FixedSizeBinary 欄
    └── write_batches_to_object_store crates/persistence/src/parquet.rs:170  # ArrowWriter 嵌 schema metadata（ARROW:schema）
```

### 場景 2：Arrow 讀回——catalog 串流（metadata 從檔案 schema 還原）

```
add_file crates/persistence/src/backend/session.rs:247  # 註冊 Parquet 表（skip_metadata:false 保留 ARROW:schema）
└── decode_batches crates/persistence/src/backend/session.rs:391  # 逐批 stream decode；首錯即止
    └── decode_batch crates/persistence/src/backend/session.rs:413  # metadata=batch.schema().metadata()（檔案還原）
        └── Bar::decode_data_batch() crates/serialization/src/arrow/bar.rs:209  # 解成 Data enum 供 KMerge
            └── Bar::decode_batch() crates/serialization/src/arrow/bar.rs:135  # 主解碼
                ├── parse_metadata crates/serialization/src/arrow/bar.rs:54  # 字串→BarType+雙精度；缺 key 即錯
                ├── validate_precision_bytes crates/serialization/src/arrow/mod.rs:590  # byte 寬≠PRECISION_BYTES=模式錯配
                └── decode_price crates/serialization/src/arrow/mod.rs:186  # raw bytes+precision→Price（含舊檔誤差修正）
```

### 場景 3：Arrow 讀回——wrangler 建構（精度凍結點）

```
BarDataWrangler::py_new() crates/persistence/src/python/wranglers/bar.rs:37  # bar_type+雙精度參數→metadata 一次性凍結
└── Bar::get_metadata() crates/model/src/data/bar.rs:1134  # 精度來源=建構參數（Quote/Trade/Delta/Depth wrangler 同型）
```

### 場景 4：Arrow 讀回——wrangler 批次解碼（不自適應點）

```
process_record_batch_bytes crates/persistence/src/python/wranglers/bar.rs:64  # Arrow IPC StreamReader 逐批讀 bytes
└── Bar::decode_batch() crates/serialization/src/arrow/bar.rs:135  # 用 self.metadata（建構凍結）——不用檔案 schema metadata
```

### 場景 5：線格式 egress——capnp encode（訊息出站）

```
forward_external_message crates/common/src/msgbus/external/mod.rs:59  # msgbus 發布外部訊息（egress 唯一入口）
├── encoding_for crates/common/src/msgbus/core.rs:499  # 依 payload 類別選 encoding（market_data/builtin 覆寫）
└── serialize_payload crates/common/src/msgbus/external/codec/mod.rs:51  # 四 codec 分派（json/msgpack/capnp/sbe）
    └── serialize_payload crates/common/src/msgbus/external/codec/capnp.rs:129  # capnp 枝：downcast+init_root+write_message
        └── QuoteTick::to_capnp() crates/serialization/src/capnp/conversions.rs:1509  # 子 builder 逐欄填（schema 生成骨架）
            └── Price::to_capnp() crates/serialization/src/capnp/conversions.rs:449  # raw 拆 lo/hi u64；precision 隨值寫入
```

### 場景 6：線格式 codec——SBE 手寫 encode（精度隨值旅行）

```
serialize_payload crates/common/src/msgbus/external/codec/sbe.rs:69  # SBE 枝分派（僅 market data 九型，其餘 Dropped）
└── serialize_payload_as crates/common/src/msgbus/external/codec/sbe.rs:100  # downcast+to_sbe（泛型共用人字）
    └── QuoteTick::to_sbe() crates/serialization/src/sbe/market.rs:157  # blanket impl：HEADER+body 一次編成
        └── encode_into_uninit crates/serialization/src/sbe/market.rs:198  # uninit 寫入+尺寸 assert（load-bearing）
            ├── encode_header crates/serialization/src/sbe/market/common.rs:60  # blockLength/templateId/schemaId/version 各 u16 LE
            └── QuoteTick::encode_body() crates/serialization/src/sbe/market/ticks.rs:43  # 欄位逐一手寫編碼
                └── encode_price crates/serialization/src/sbe/market/common.rs:119  # raw i128 LE+precision u8——精度隨值
```

### 場景 7：Redis stream egress——encoding 寫進欄位（隨訊息旅行）

```
publish_messages crates/infrastructure/src/redis/msgbus.rs:433  # Redis 後端發布任務（buffer/flush 編排）
└── drain_buffer crates/infrastructure/src/redis/msgbus.rs:546  # xadd 四欄位：topic/type/payload/encoding
```

### 場景 8：Redis stream ingress——encoding 欄位還原

```
stream_messages crates/infrastructure/src/redis/msgbus.rs:622  # XREAD 輪詢多 stream→mpsc channel
└── decode_bus_message crates/infrastructure/src/redis/msgbus.rs:809  # 欄位→BusMessage；舊 stream 缺 encoding 欄→default(Json)
```

### 場景 9：線格式 ingress——capnp decode＋republish 回內部 bus

```
republish_external_msgbus_message crates/live/src/node/mod.rs:1843  # live node ingress 收到 BusMessage
└── republish_external_message crates/common/src/msgbus/external/mod.rs:110  # 用訊息自帶 encoding 分派（producer 端決定）
    └── deserialize_bar crates/common/src/msgbus/external/codec/capnp.rs:79  # read_message→root reader（macro 生成）
        └── Bar::from_capnp() crates/serialization/src/capnp/conversions.rs:2098  # 子 reader 逐欄取
            └── Price::from_capnp() crates/serialization/src/capnp/conversions.rs:465  # lo/hi→i128 符號擴展+溢位即錯
```

## 3. 分層敘事

- **Arrow 持久化層**：metadata 生命週期是主軸——值級 precision（`Price.precision`）→ 批級 schema metadata（首元素 `chunk_metadata`，MixedMetadata 防混批）→ Parquet `ARROW:schema`（`write_batches_to_object_store` 寫入、`add_file` 以 `skip_metadata: Some(false)` 讀回）→ `decode_batch` 收到的是 **caller 給的** HashMap。catalog 串流軸從檔案 schema 還原；wrangler 軸從建構參數凍結——兩條讀回路的 metadata 來源不同（場景 2 vs 3/4）。
- **線格式層**：capnp 是 schema 生成的 builder/reader 骨架（build.rs 編譯 `.capnp`→Rust 模組；型別轉換手寫在 conversions.rs），SBE 全手寫（無 codegen；`SbeWriter`/`SbeCursor` 手工 LE 讀寫，`template_id` 常數手排 market.rs:50-66）。兩者精度都**隨值旅行**（capnp `precision @1 :UInt8`、SBE `PRICE_BLOCK_LENGTH=17`=16B raw+1B precision），與 Arrow 的批級 metadata 成對比。
- **傳輸層**：Redis stream envelope 四欄位（topic/type/payload/encoding）；`BusMessage.encoding` 欄位明言「receiver 可以不解碼就分派、不依賴本地組態」（message.rs:244-246）——**encoding 隨訊息旅行**是設計決策， Producer 用 capnp 發、Consumer 沒有 capnp feature 時由 `BusPayloadType::supports` 擋（cfg 檢查）。
- **錯誤路徑**：Arrow 軸三種顯式錯（MixedMetadata/PrecisionMismatch/MissingMetadata）；線格式軸 serialize 失敗分 Dropped（debug log+丟棄）與 Failed（error log）；ingress unsupported 配對回 `Ok(None)`+warn——跳過不是錯誤。

## 4. 資料轉換邊界

| 邊界點 | 轉換 | 位置 |
|---|---|---|
| Price/Quantity raw→FixedSizeBinary | 定點 raw 逐欄 `to_le_bytes()`；欄寬=PRECISION_BYTES（隨 precision mode 8/16） | crates/serialization/src/arrow/bar.rs:91 |
| 值級 metadata→批級 schema metadata | 首元素 chunk_metadata→HashMap 掛 Schema；寫入時嵌 Parquet ARROW:schema | crates/serialization/src/arrow/mod.rs:308；crates/persistence/src/parquet.rs:190 |
| Parquet ARROW:schema→schema metadata 還原 | builder.schema() 保留 metadata（個別 batch schema 會被剝掉） | crates/persistence/src/parquet.rs:140；crates/persistence/src/backend/session.rs:263 |
| metadata 字串→BarType+precision u8 | 缺 key=MissingMetadata（不猜測） | crates/serialization/src/arrow/bar.rs:54 |
| byte 寬度→precision mode 驗證 | FixedSizeBinary 寬≠PRECISION_BYTES=PrecisionMismatch（附 doc link） | crates/serialization/src/arrow/mod.rs:590 |
| raw bytes+precision→Price | 舊 catalog float 誤差修正（correct_price_raw；sentinel 原樣保留） | crates/serialization/src/arrow/mod.rs:148／:186 |
| model raw↔wire 整數 | raw_to_wire／wire_to_raw 泛型邊界（寬度隨 model raw alias，不查 crate feature） | crates/serialization/src/numeric.rs:35／:26 |
| Price→capnp lo/hi u64+precision | raw i128 拆 lo/hi；precision 隨值 | crates/serialization/src/capnp/conversions.rs:449 |
| capnp lo/hi→i128→Price | hi 經 i64 符號擴展；溢位即錯 | crates/serialization/src/capnp/conversions.rs:465 |
| Price→SBE raw i128+precision u8 | 16B raw+1B precision（PRICE_BLOCK_LENGTH=17） | crates/serialization/src/sbe/market/common.rs:119 |
| SBE message header | 四 u16 LE；decode 四重驗證（blockLength/templateId/schemaId/version） | crates/serialization/src/sbe/market/common.rs:60／:74／:85 |
| encoding enum↔Redis stream 欄位字串 | xadd "encoding" 欄；serde rename json/msgpack/capnp/sbe | crates/infrastructure/src/redis/msgbus.rs:559；crates/common/src/enums.rs:445 |

## 5. 不變量與陷阱

- 🟡 **Arrow 讀回精度不自適應（wrangler 軸）**：`decode_batch` 的 precision 完全來自 caller 給的 metadata——wrangler 在 `py_new` 一次凍結（wranglers/bar.rs:39 呼叫 get_metadata），`process_record_batch_bytes` 用 `self.metadata`（:85）而**不用** StreamReader 讀到的檔案 schema metadata。「讀回來精度不對」＝建構參數沒帶對。`validate_precision_bytes` 只驗 byte 寬（precision mode 8/16），**不驗十進位精度**——精度 2 帶成 3 是靜默換算錯。
- 🟡 **三軌精度載體不一致**：Arrow=批級 metadata（錯了整批錯）；capnp/SBE=值內 precision byte（隨值旅行）。Arrow MixedMetadata 防混批是批級載體的必然配套——繞過（自行呼叫 `Bar::encode_batch` 給錯 metadata）無人擋。
- 🟡 **system_capnp 已生成未接線**：build.rs 編譯 schemas/ 全部 .capnp（含 events/system.capnp→generated/capnp/events/system_capnp.rs），但 lib.rs 只 `include_capnp_module!` 10 個模組（lib.rs:150-168）——system_capnp 無 include。改 system schema 不會生效於 runtime；接線前新增 system 訊息序列化須另尋路徑。
- 🟡 **Redis 舊 stream 缺 encoding 欄→default(Json)**：decode_bus_message 對無 encoding 欄的舊訊息靜默用 Json（msgbus.rs:820）——v1/早期混寫 stream 讀回時，非 Json payload 會以 Json 解而失敗或亂解。
- 🟡 **capnp/SBE 僅支援 market data 九型**：`has_bus_binary_schema`（message.rs:188）；AccountState/OrderEvent/PositionEvent 等只有 json/msgpack；unsupported inbound 回 `Ok(None)`+warn——**訊息被跳過不是錯誤**，跨節點串流缺資料時先查這裡。
- 🟢 **MixedMetadata fail-loud**：encode 前同批 identity/precision 不一致即 bail 帶 row index（mod.rs:805-819；catalog 層另有一道 write_to_parquet :601-612）。
- 🟢 **precision mode 錯配顯式錯誤**：PrecisionMismatch 訊息附 8/16 byte 說明與 doc link（mod.rs:107-117）——高精度/標準模式混用 catalog 直接講清楚。
- 🟢 **SBE 尺寸 assert 連 release 都跑**：`encode_into_uninit` 的 `pos==encoded_size` assert（market.rs:224-230）——尺寸錯配 panic 而非提交 uninit bytes。
- 🟢 **encoding 隨訊息旅行**：`BusMessage.encoding`（message.rs:246）+ Redis 欄位——接收端用 producer 的 encoding 解碼（external/mod.rs:100-101 docstring），不靠本地組態對齊。

## 6. 符號速查

| 層 | 符號 | 位置 |
|---|---|---|
| schema 契約 | `EncodeToRecordBatch`／`DecodeFromRecordBatch`／`ArrowSchemaProvider` | crates/serialization/src/arrow/mod.rs:283／:317／:263 |
| schema 契約 | `chunk_metadata`（批級 metadata 預設取首元素） | crates/serialization/src/arrow/mod.rs:308 |
| Arrow 驗證 | `validate_precision_bytes`／`EncodingError::PrecisionMismatch` | crates/serialization/src/arrow/mod.rs:590／:107 |
| Arrow 修正 | `get_corrected_raw_price`／`decode_price` | crates/serialization/src/arrow/mod.rs:148／:186 |
| Arrow bar | `Bar::encode_batch`／`Bar::decode_batch`／`parse_metadata` | crates/serialization/src/arrow/bar.rs:77／:135／:54 |
| Arrow 便捷 | `bars_to_arrow_record_batch_bytes` 等 `*_to_arrow_record_batch_bytes` | crates/serialization/src/arrow/mod.rs:719 起 |
| catalog 寫入 | `write_to_parquet`／`data_to_record_batches`／`write_data_enum` | crates/persistence/src/backend/catalog.rs:582／:1205／:386 |
| catalog 讀回 | `add_file`／`decode_batches`／`decode_batch` | crates/persistence/src/backend/session.rs:247／:391／:413 |
| parquet IO | `write_batches_to_object_store`／`read_parquet_from_object_store` | crates/persistence/src/parquet.rs:170／:140 |
| wrangler | `BarDataWrangler::py_new`／`process_record_batch_bytes` | crates/persistence/src/python/wranglers/bar.rs:37／:64 |
| capnp 契約 | `ToCapnp`／`FromCapnp` | crates/serialization/src/capnp/mod.rs:50／:59 |
| capnp 值 | `Price::to_capnp`／`Price::from_capnp` | crates/serialization/src/capnp/conversions.rs:449／:465 |
| capnp 生成模組 | `include_capnp_module!` 十模組（system_capnp 未接線） | crates/serialization/src/lib.rs:150-168 |
| SBE 契約 | `ToSbe`／`FromSbe`／`FromSbeReuse` | crates/serialization/src/sbe/market.rs:85／:108／:123 |
| SBE 核心 | `encode_into_uninit`／`MarketSbeMessage`／`template_id` 常數 | crates/serialization/src/sbe/market.rs:198／:139／:50 |
| SBE 原語 | `encode_price`／`encode_header`／`validate_header`／`SbeWriter`／`SbeCursor` | crates/serialization/src/sbe/market/common.rs:119／:60／:85；writer.rs:44；cursor.rs:27 |
| msgbus 分派 | `serialize_payload`／`deserialize_market_data_payload` | crates/common/src/msgbus/external/codec/mod.rs:51／:132 |
| msgbus 選軌 | `encoding_for`（category 覆寫）／`BusPayloadType::supports` | crates/common/src/msgbus/core.rs:499；message.rs:180 |
| 訊息信封 | `BusMessage`（encoding 欄）／`SerializationEncoding` | crates/common/src/msgbus/message.rs:236；crates/common/src/enums.rs:445 |
| Redis 運輸 | `publish_messages`／`drain_buffer`／`stream_messages`／`decode_bus_message` | crates/infrastructure/src/redis/msgbus.rs:433／:546／:622／:809 |
| ingress | `forward_external_message`／`republish_external_message`／`republish_external_msgbus_message` | crates/common/src/msgbus/external/mod.rs:59／:110；crates/live/src/node/mod.rs:1843 |
