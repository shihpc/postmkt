# 日期欄語意對照表（五 repo 產出檔）

本文件逐檔實查各產出 JSON 的日期相關欄位，統一記錄「欄位 / 語意 / 時區 / 粒度」，
供跨站資料流除錯與 AI 分析日期對齊參考。建立於 2026-07-14（日期修正大批次 P6）。

## 名詞

- **交易日粒度**：值為某個台股/美股交易日（`YYYY-MM-DD`），與「產出時刻」無關；跨非交易日不推進。
- **時刻粒度**：值為實際產出的瞬間時間（ISO 8601 帶時區）。
- **時區欄位**：本批次（P4）後，所有「產出時刻」欄位統一為台北 `+08:00`；歷史舊檔可能仍是 UTC
  （`...Z` 或 `+00:00`），前端顯示端一律「Date 解析後轉台北」相容新舊（見各站 `fmtGenTaipei`）。

---

## 1. taiwan-flow-live-v2（參考資料庫，資料管線源頭）

### data/morning.json（晨報，每日台北清晨產）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `date` | 晨報對應的前一交易日（現貨/籌碼基準日） | — | 交易日 |
| `generated_at` | 晨報產出時刻 | 台北 +08:00（已） | 時刻 |
| `spot.date` | 現貨加權收盤所屬交易日 | — | 交易日 |
| `chips.inst.date` | 三大法人買賣超所屬交易日 | — | 交易日 |

> 註：`date` / `spot.date` / `chips.inst.date` 常等於「產出日的前一交易日」，與 `generated_at` 的日期不同。
> 下游若用 `generated_at` 當籌碼資料日會錯標（本批次 P2 修正的破口，改餵 `chips.inst.date`）。

### data/us.json（隔夜美股，每日台北清晨產）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `date` | 美股交易日（隔夜資料本質日）。**取法自 2026-11-18 起（taiwan-flow-live-v2 `src/build_us.py` 對應 PR 合併後）＝各列資料日的眾數、平手取較舊者**；之前是各列資料日的 max，少數先入庫的列會把它往前推 | — | 交易日 |
| `generated_at` | 產出時刻。**不代表資料日**：us 班每輪都會重寫它（溢價等欄位會動），資料日沒推進時它照樣是今日 | P4 由另一 agent 改台北 +08:00（原 UTC） | 時刻 |
| `session` | 盤別文字（盤中/收盤等） | — | — |

> 美股本質為隔夜資料；下游晨報/新聞段的「隔夜美股」資料日一律以 `us.date` 為準（P2 修正）。
>
> **2026-11-18 事故**：當日 06:37–06:58 三版 us.json 的 24 列中只有 1 列是 11-17、其餘 23 列（含費半、台積電 ADR）仍是 11-16，
> 頂層 `date` 卻是 `2026-11-17`（max 口徑）。本站早場彙總 `20261118-am` 因此把 11-16 的數字寫成「隔夜美股（11/17）」。
> 上游改眾數後，「多數列還沒到」時 `date` 會停在舊日。**判斷美股資料新不新，一律比 `date` 與最近預期美股交易日，不看 `generated_at`**
> （Worker `lastExpectedUsTradingDate`；本站原有的 Python 移植隨 `build_summary.py` 於 2026-12-13 刪除）。
> 眾數口徑以上游 PR 實際合併為準；本站閘門只依賴「`date` 是 `YYYY-MM-DD` 的美股資料日」，不依賴它怎麼算。

### data/aetf/latest.json（主動 ETF 每日快照）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `run_date` | 抓取批次的台北日 | 台北 | 交易日 |
| `generated_at` | 產出時刻 | 台北 +08:00（已） | 時刻 |
| `etfs.<code>.src_date` | 各 ETF 投信揭露的持股基準日 | — | 交易日 |

> ⚠ `src_date` 格式不統一：部分投信用斜線 `2026/07/14`、部分用連字號 `2026-07-13`，比較前需正規化
> （`replace("/","-")`）。群益/野村常揭露 T+1（隔一日），本批次 A 案在 v2 側折算回持股基準日。

### data/aetf/diff.json（主動 ETF 加減碼聚合）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_dates` | 納入本次聚合的持股基準日清單（斜線格式） | — | 交易日 |

> 常態應為單一持股基準日；混入多日代表有 ETF 揭露落後（A 案「誠實分組」處理，落後檔另列 `laggards`）。

### Worker `/live`（即時快照端點，不落檔；程式在 `worker/src/index.js` 的 `export function aggregate`）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `ts` | **指數列的時戳**（2026-09-08 起的新語意）＝指數列 `001`（加權指數）的 `date`；`001` 取不到退 `101`（櫃買指數）；兩者皆取不到為 `null`；`001` 與 `101` 不一致時取 `001`。實務上＝**加權指數最後結算時戳**（交易日收盤後鎖在 `13:33`）。**不是**個股最後成交時戳，**也不是**本快照的產出時刻 | FinMind 原字串，**無時區標記**（實務上為台北，但產生端從未宣告） | 到微秒（`YYYY-MM-DD HH:MM:SS.ffffff`） |
| `generated_at` | Worker 組出這份回應的牆鐘時刻 | **UTC `...Z`**（`new Date().toISOString()`，**非**台北 +08:00） | 時刻 |

> 註 1（**日期部分可以當資料日**）：這是 2026-09-08 語意改造的目的。指數列**不參與個股盤後交易**，
> 結構上免疫於「資料列被盤後成交覆寫」，實測行為：**盤中**隨盤跳動（落後個股 max 僅 4–5 秒）、
> **收盤後**鎖在當日 `13:33:00` 不漂（五次取樣一次沒動）、**非交易日**給出**正確的前一交易日** `13:33`。
> 註 2（**舊語意已作廢，讀舊資料時要當心**）：2026-09-08 之前 `ts` ＝「全體有分類個股 `max(date)`」，
> 有三種雜訊會把它推離收盤——ETN／權證、興櫃（交易到 15:00）、上市櫃盤後定價交易（14:30 撮合），
> 收盤後常見 `14:30`–`15:00`；非交易日更是**盤前殘留**，日期部分與內容資料日不符
> （2026-08-09 休市日實打得 `ts="2026-08-09 08:30:00.000000"`、內容是 08-07 收盤值；
> 2026-08-30 週日實打得 `2026-08-29 08:30`＝**週六**、內容是週五 08-28）。
> **舊語意的 `ts` 日期不可當資料日**——任何在 2026-09-08 前擷取／歸檔的 `/live` 回應仍適用舊註記。
> 註 3（**內部另有 `snap_ts`，不在對外 payload**）：舊口徑 `max(date)` 並未消失，改名為內部欄位
> `snap_ts`（語意固定為「這份 FinMind 快照本身走到哪一刻」），供 Worker 的 `pickFrames`／
> `computeFlow` 的 `nowTs`／`series:<date>` KV key 使用，**在 `buildLive` 回傳前被 delete、
> 不進 `/live` 對外 JSON**。消費端看不到它，也不該依賴它。若要查它的值，唯讀診斷端點
> `GET /livediag` 的 `ts_current` 就是同一個口徑（診斷對照組，語意固定為舊口徑，不隨 `ts` 改）。
> 註 4（**與 `generated_at` 的差別**）：同一份 payload 裡兩者語意與時區都不同——
> `ts` 是**上游**指數時戳、無時區標記；`generated_at` 是**我方 Worker** 產出、UTC `Z`。
> 前端並列顯示時務必分別標明（live-v2 `#tsline`、本站「日期」tab）。
> 註 5（**`ts` 可能為 `null`**）：`001`／`101` 兩列都取不到 date 時 `ts` 為 `null`
> （屬上游嚴重劣化）。消費端一律要能降級：live-v2 前端的 `/live` 採用閘門看的是 `stocks` 非空
> 而非 `ts`；`src/build_daysummary.py` 的日期閘門會判定不符而優雅退出（不落檔）。

### 其他
- `data/classify.json`：分類對照表，無交易日語意。

---

## 2. taiwan-flows（盤後法人動態）

### data/latest.json
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `date` | 盤後法人主資料交易日 | 台北 | 交易日 |
| `generated_at` | 產出時刻 | 台北 +08:00（已） | 時刻 |
| `pages.foreign.futures_card.date` | 台指期未平倉資料日 | — | 交易日 |
| `pages.foreign.futures_card.prev_month_end` | 對比基準：上月最後交易日 | — | 交易日 |

### data/meta.json
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_at` | 產出時刻 | 台北 +08:00（已） | 時刻 |
| `baseline_date` | 投信庫存累計種子日（凍結於 2026-04-30，非市值基準） | — | 事件日 |
| `stocks.<code>.issued_lots` | 發行張數（市值換算基準）；**每交易日**依集保 `NumberOfSharesIssued` 更新 | — | 交易日 |

> 易誤解：`baseline_date` 不是「發行股數基準日」，而是投信庫存累計的起算種子日（凍結），
> 動它會破壞庫存累加。市值用的發行張數 `issued_lots` 本身每交易日更新，並非凍結在 baseline。

### data/sentiment.json（市場情緒，2026-09-29 新增；規格 `taiwan-flows/docs/sentiment-tab.md` §2）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_at` | 本檔**產出時刻**（`run_daily` 內 `sentiment.update()` 寫檔當下）。**不代表資料新鮮度**：本班請求全部失敗時仍照樣寫檔並推進此欄（`rows` 可能一列未變）；資料新鮮度一律看 `rows[].date`。前端只在形狀合 `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}` 時顯示，否則顯示「—」 | 台北 +08:00（依規格 §2 schema；**本表寫於後端首跑前，尚未以線上產物核對**） | 時刻 |
| `start` | 回補起點（`SENTIMENT_START`＝`2026-03-02`，臺指 VIX 資料集本身的最早日），非資料日 | — | 事件日 |
| `rows[].date` | 該列所有指標共同的**交易日**（VIX 取當日最後一筆、P/C 與小台為當日盤後資料）；`rows` 依日期升序、同日覆寫不重複。**同列某欄為 `null` 的成因**：①該資料集當日 0 筆；②比值欄（`pc_oi`／`pc_vol`／`retail_ratio`）的分母為 0；③`retail_ratio` 在 `mtx_oi` 為 `null` 時亦為 `null`。不代表整列無效；請求失敗的日子**不寫入**（整列缺席，而非 null 列） | — | 交易日 |
| `rows[].cv` | 該列的**計算版本**（整數，2026-09-30 附加；taiwan-flows `SENTIMENT_CALC_VER`）。`2`＝未平倉欄（`put_oi`／`call_oi`／`pc_oi`／`mtx_oi`／`mtx_oi_monthly_only`／`retail_ratio`）**排除到期日＝`rows[].date` 的契約**（規格 §0b）；缺鍵＝`1`＝舊規則（未排除），後端會逐班由舊到新重算成 2。**不是日期、與資料新鮮度無關**；前端不讀 | — | — |
| `check.taifex_pc.date` | 期交所 OpenAPI 交叉核對所用的交易日（僅核對用）。`check.taifex_pc` 這個鍵**恆在**；連不到期交所（或無共同日期）時 `date`／`match` 等值為 `null`，並多一個 `note` 說明原因 | — | 交易日 |

> 消費者：postmkt「市場情緒」tab（同源相對路徑 `../taiwan-flows/data/sentiment.json`）。各卡的「資料日」取**該欄最後一個非 `null` 的
> `rows[].date`**（每張卡自帶自己的資料日，同個股摘要側欄立場）；最新一列該欄缺值時，畫面會明講「最新一筆 X 此欄缺值，以下為最近有值的 Y」。
> 前端**不做「今天」判斷、不接休市行事曆**——資料日照實顯示（規格 §3 末條）。`generated_at` 只顯示在徽章，不參與任何判斷。

---

## 3. taiwan-stock-news（新聞晨報）

### news.json
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_at` | 產出時刻（每日三班：06:30/15:00/22:37 台北都會更新） | P4 改台北 +08:00（原 UTC `...Z`） | 時刻 |
| `trading_days` | 納入本檔的交易日清單（末筆＝主資料日 primary） | — | 交易日 |
| `stocks[].news[].date` | 單則新聞發布日 | — | 日（發布日） |

> 前端主資料日 `primary` = `trading_days` 末筆（無則退 `day10(generated_at)`）。
> 下游閘門用 `generated_at` 的台北日 + 時刻判斷班次（早班 >=06:00、晚班 >=21:00），故時區必須正確。

---

## 4. postmkt（盤後分析＋彙總分析）

### data/postmkt.json
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `date` | 盤後主資料交易日 ＝ **七支 FinMind dataset**（margin／lend／short／dt／block／inst／hold）**的日期取 max**（`build_postmkt.py` grep `dates = [d for d in (d_margin`）。**不含兩支 TWSE 零股日** `d_oddi`／`d_odda`，所以「各段 date 取 max」是過寬的說法（2026-09-13 更正）。前端頂列 `pmStatus()` 判新鮮度用的就是這個 | 台北 | 交易日 |
| `generated_at` | 產出時刻 | P4 改台北 +08:00（原 UTC `+00:00`） | 時刻 |
| `margin/lending/short_balance/daytrading/blocktrade.date` | 各 dataset 的交易日 | — | 交易日 |
| `oddlot.intraday.date` / `oddlot.after.date` | 零股盤中／盤後交易日 | — | 交易日 |
| `brokers.date` | 分點查詢預設日（與當沖對齊） | — | 交易日 |
| `market_daily.date` | 全市場逐檔精簡表（持股異動 tab）的基準日 ＝ **法人日 `d_inst`**（`TaiwanStockInstitutionalInvestorsBuySell` 的資料日；抓不到才退回 `lending.date`）。**2026-09-09 起與 `lending.date` 脫鉤**（原本共用 `lend_date`）。**與最上層 `date` 語意不同**（那個是七支 FinMind dataset 的日期取 max，見本表 `date` 列），兩者值可能不同 | 2026-09-09 由 `lending.date`（`lend_date`）改綁 `d_inst` | 交易日 |
| `date_mismatch` | P5 新增：借券 tab 落後偵測 `[{name,date}]`，非空＝有 dataset 落後於 `lending.date` 基準 | — | 交易日 |

> `lending.date` 是借券 tab 多 dataset 的對齊基準（取短餘額表日）；某 dataset 與之不同即進 `date_mismatch`。

> `market_daily.date` **不再與 `lending.date` 綁定**（2026-09-09 脫鉤）：本區塊取法人日 `d_inst`，借券 tab 仍取短餘額表日 `lend_date`，**兩者可能不同**，收盤價各取自己那天的 `TaiwanStockPrice`。**消費端一律讀區塊自己的 `date`、不要拿最上層 `date`、也不要拿 `lending.date` 當它的資料日**。區塊內 `f`／`t`（外資／投信買賣超張數）另有守門：法人資料日 ≠ 本區塊 `date` 時整欄寫 `null`（寧缺勿混），所以「有 `date` 但 `f`／`t` 全 null」是合法狀態、不是壞檔——脫鉤前這道守門因為短賣餘額落後而**每晚必然觸發**（實證見 CHANGELOG 2026-09-09）；脫鉤後**從 `build_postmkt.py` 的 `main()` 呼叫時它已恆假**——`date`（＝`md_date`）與 `inst_date` 都由 `d_inst` 決定，`d_inst` 為真則兩者相等、條件不成立，`d_inst` 為假（退回 `lend_date` 那條分支）則 `inst_date` 為空、條件第一項就短路，兩路窮盡。**所以「退回分支或上游錯亂時這道守門仍會觸發」是錯的**（本句 2026-09-10 更正）：退回分支裡 `f`／`t` 之所以仍可能全 `null`，是因為 `r_inst` 同時為空、`inst_by_c` 自然是 `{}`，**與這道守門無關**。守門保留是為了 `build_market_daily()` 被其他呼叫端／未來重構以不同的 `date`／`inst_date` 組合呼叫時仍能寧缺勿混（單元測試 `test_market_daily_inst_date_mismatch_blanks_f_t` 就是這樣直接呼叫它的）。**消費端該記的結論不變**：「有 `date` 但 `f`／`t` 全 null」是合法狀態、不是壞檔。

> **前端頂列（2026-09-06 起）**「資料日｜本站更新｜狀態」直接取上表 `date`／`generated_at`（後者走 `fmtGenTaipei` 轉台北到分）。
> 狀態四值（`index.html` `pmStatus()`，台北時區、交易日＝排除週末與家族行事曆 `taiwan-flow-live-v2/data/twse_holidays.json` 休市日，讀不到時 fail-open 只排週末）：**正常**＝資料日為今日，或為上一交易日且未過 22:30；
> **休市定格**＝週末或行事曆休市日，且資料日為上一交易日；**延遲**＝平日 22:30 後資料日仍非今日、或落後逾一個交易日；
> **查詢失敗（未知）**＝檔案載入失敗（不知道好壞，非資料異常）。首屏只讀檔頭 4KB（Range）取這兩欄，全檔懶載後以全檔為準。

### data/summary/YYYYMMDD-{am|pm}.json（自動彙總產出；已停產）
> 產生它的 `build_summary.py` 於 2026-12-11 停跑、2026-12-13 刪除，前端也不再讀；舊檔留在 repo，下表僅供查閱舊檔。

| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_at` | 產出時刻 | 台北 +08:00（`taipei_now`） | 時刻 |
| `date` | 產出的台北日（檔名日） | 台北 | 日 |
| `dates` | P3 新增：三頁各自主資料日 `{頁面名: primary}` | — | 交易日 |
| `six[].date` | 各份摘要對應頁面的主資料日 | — | 交易日 |
| `slot` | 場次 `am`/`pm` | — | — |
| `us_gate` | 2026-11-18 新增，**只有 am 場有**（pm 場與舊檔沒有此鍵）：`{expected, got, fresh, waited_sec}`＝該場組素材時 us.json 的資料日狀態。`expected`＝最近預期美股交易日、`got`＝us.json 的 `date`（讀不到為 `null`）、`fresh`＝`got ≥ expected`、`waited_sec`＝齊全閘門第二階段實際等待秒數 | — | 交易日／秒 |

> `index.json` 的 `runs[]` 在該場 `us_gate.fresh` 為 `false` 時多帶 `us_stale: true`（精簡旗標；其餘場次沒有此鍵）。

> `date`/`generated_at`（產出日）與 `dates`（三頁資料日）語意不同：前者是何時跑，後者是分析的是哪一交易日的資料。

### data/overview/latest.json、data/overview/daily/<date>.json（市場總覽交集表，2026-11-12；規格 `docs/market-overview.md` §3）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `generated_at` | 產出時刻（內容沒變時不重寫，所以可能早於當晚最後一次執行） | 台北 +08:00 | 時刻 |
| `date` | 交集表日期＝個股層基準日（taiwan-flows `latest.date`），缺則類股層基準日 | — | 交易日 |
| `sectors.base_date`／`stocks.base_date` | 各層基準來源（A／a）的資料日；日頻來源須與它相同才計入 | — | 交易日 |
| `out.sectors.*`／`out.stocks.*` | 資金流出側（2026-11-13 起；舊檔沒有 `out`），欄位與語意同流入側，`base_date` 取流出側自己的基準來源（A′／a′） | — | 同流入側 |
| `sources[].date` | 該來源自己的資料日；`d` 是營收月份 `YYYY-MM`、`e` 是集保資料日（週頻）、`D` 是 `morning.json` 的 `recap.baseline_date`（前一交易日） | — | 依來源 |

### data/analyses/*.json（前端手動分析雲端存檔）
| 欄位 | 語意 | 時區 | 粒度 |
|------|------|------|------|
| `at` | 產出時間字串（`twNow`） | 台北 | 時刻 |
| `date` | 分析主資料日 | — | 交易日 |

---

## 5. shihpc.github.io（總入口）

僅 `index.html` 靜態入口頁，無產出資料檔、無日期欄位。

---

## 跨站對齊要點速查

1. **產出時刻一律台北 +08:00**（P4 後）；讀舊檔用「Date 解析轉台北」相容。
   **例外**：Worker `/live` 的 `generated_at` 仍是 UTC `...Z`（即時端點、不落檔，未納入 P4 批次），
   同 payload 的 `ts` 更是**完全無時區標記**的上游原字串——兩者都靠「Date 解析轉台北」是不夠的，
   `ts` 根本不可被 `Date.parse` 當帶時區的值處理，詳見上方 Worker `/live` 段。
2. **資料日 ≠ 產出日**：晨報 `chips.inst.date`、美股 `us.date` 都可能落後產出日一個交易日，
   AI context 的 dlabel 一律餵「資料日欄」而非 `generated_at`（P2）。
3. **格式正規化**：跨站比較日期前先 `replace("/","-")`（aetf `src_date`、`generated_dates` 用斜線）。
4. **落後偵測**：postmkt `date_mismatch`（借券多 dataset）、aetf `laggards`（ETF 揭露落後）各自成段，前端顯示徽章/警示。
