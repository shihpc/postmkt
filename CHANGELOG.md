# Changelog

帶日期的變更紀錄從 README「快速接手」搬出集中於此（2026-07-24 起）；
更早的逐日歷史見 git log。常青的架構／口徑／教訓說明仍在 README。

## 2026-12-27 社群聲量：撤下多空標籤與買賣建議，只留篇數與推噓

使用者裁決（驗證方法三選一，選方案 3；社群聲量部分＝撤下標籤）。原因：情緒分類 12/9 起全數失敗、12/12 移除，之後每一檔都只會顯示「樣本不足／觀望」；
先前累積的標籤裡「偏空」多半來自中性文章，沒有可驗證的多空主張。

- `index.html`：`social` tab 移除作者態度分布、偏多比、標籤、建議、排行、依據／研判／參考價位，不再讀 `diag.json`；
  保留日期、篇數、推、噓、排序與文章清單。手機寬度改為四欄全顯示。
- `tests/test_social_display.py`：移除對應案例，新增「撤下的東西沒有回來」守門。
- 文件：`CLAUDE.md`、`README.md`、`docs/unbacktested.md`、`docs/move-radar-social.md`。

## 2026-12-25 持股診斷：找回上櫃股，加資料完整性檢查

上櫃股自資料日 12-16 起從 `diag.json` 消失（約 370 檔 → 幾乎 0），選股二、市場總覽與晚報名單都受影響。原因、規則與門檻見
`docs/diag-completeness.md`。

- `src/build_diag.py`：單日資料依市場檢查到齊率，沒到齊不寫入；快取裁切不再刪掉只缺一天的代號；快取改版 `CACHE_V=2`，
  合併後第一班自動重建全市場 panel；`diag.json` 新增 `coverage`；新增 `--check`。
- `.github/workflows/diag.yml`：commit 之後檢查上市／上櫃檔數下限，低於下限轉紅並開 issue。
- 測試 `tests/test_diag_completeness.py`（重現 12-16 情境）。
- 未驗證：重建班的實際耗時與結果，要等合併後第一班。

## 2026-12-16 技術分析 tab：盤中那一根改用一般顏色

使用者反映淡色看不清楚：盤中那一根改成與一般 K 棒相同的紅綠與成交金額柱，改在 K 棒頂端標「盤中」字樣；圖例改為「最右一根為盤中（不計入）」。
仍不計入任何價位計算。

## 2026-12-16 技術分析 tab：K 線加入當天盤中一根

使用者裁定：盤中也要看到當天那一根，前端直接查 FinMind 即時快照，只在按查詢時更新（不輪詢）。

- `index.html`：新增純函式 `techLiveBar`（`tech-pure` 內）與 `techLiveFetch`；`techFetch` 多一個白名單端點參數
  （`taiwan_stock_tick_snapshot`／`taiwan_futures_snapshot`，網址由 `TECH_API` 推得，CSP 未改）。盤中那一根只在 `techSvg` 併進畫面、
  淡色標示，摘要卡多一列盤中價；`techAnalyze` 與各價位計算不含它。
- `docs/tech-levels.md` §1、§2b；`tests/test_tech_frontend.mjs` 加 2 項。
- 未驗證：真實快照（本環境無 token）；小台 `MXF` 是否有資料；期貨快照開高低是否含夜盤；token 放 query 對快照端點是否可用。
- 獨立驗收修正：期貨快照的 `futures_id` 是契約層級代號（`TXFR1`／`TXFF3`…），原本以 `TXF` 完全相等比對會永遠查無，改為收 `R1` 與單一月份代號。

## 2026-12-15 說明檔：備援班用途、同步清單與憑證區段核對

- `build.yml`：註明 21:53 備援 cron 不要加「產物已是當天就跳過」守門。2026-11-10～12-14 共 23 個交易日，晚間哨兵版的
  `date_mismatch` 只有 1 天為空（借券成交／空頭餘額／外資持股常還是前一日），多半靠延後到隔天的備援班補齊。程式未動。
- `CLAUDE.md` 約定 2：claude-harness `check_sync.py` 已於 2026-12-13 刪除；約定 6：taiwan-flows 前端憑證區段 2026-12-15 核對與本站逐字相同。
- `docs/backlog.md`：移除已完成的 check_sync 清單項；freshness-watchdog 經查不檢查 `data/summary`，該項結案。

## 2026-12-14 說明檔：三站同步碼改記為本站獨有

核對 taiwan-flow-live-v2（`8b08a9b`）與 taiwan-stock-news（`f96f111`）main：兩站已無 `callClaude`／`mdToHtml`／`linkifyStocks`／
費用估算與前端憑證表單（只留 `credLegacyPurge()`）。`CLAUDE.md` 約定 2、6，README、`docs/backlog.md` 改寫對應句；程式未動。

## 2026-12-13 移除摘要分析與彙總分析 tab

延續使用者 2026-12-10 裁定（停掉所有耗用 Anthropic API 額度的功能；自動場已於 12-11 停、市場總覽卡 6 已於 12-13 改讀每日晚報，PR #64）：

- `index.html`：移除「摘要分析」`insight` 與「彙總分析」`summary` 兩個 tab（TABS／SUBS／state 欄位、渲染與事件、模型選單、
  固定分點、gather 與 SYS prompt、雲端存檔 `ghSaveAnalysis`／`saveAnalysisCloud` 與 `data/analyses/` 讀回、`data/summary/` 自動產出
  清單、localStorage `summary_manual`），以及只服務它們的 `aetfAdvice`、三大法人 `ensureTf`、`ovUsGateNote`、日期 tab「自動彙總（近一筆）」列。
  tab 由 21 個變 19 個。
- 預設 tab 改為 `overview`（市場總覽）；hash 預設跟著改，舊連結 `#tab=insight`／`#tab=summary` 經白名單退回預設 tab。
  首屏因此會抓市場總覽自己的來源檔（原預設 tab 只讀 postmkt.json 檔頭）。
- 持股診斷「AI 解讀」保留：Anthropic key 載入表單從摘要分析 tab 搬到持股診斷（「AI 解讀設定」，`diagAIKeyHtml`）；模型由借用摘要分析的
  選單改為固定 `DIAG_AI_MODEL`＝`claude-opus-4-8`（原選單預設值）。`callClaude`／`mdToHtml`／`linkifyStocks`／`insightCostText` 與 `.insight-*` 樣式照舊。
- 刪除 `build_summary.py` 與 `tests/test_summary_*.py`（共 90 項測試）；`tests/test_postmkt_build.py` 移除依賴 `build_summary` 的 lending parity 測試。
  `test.yml` 只改註解（路徑觸發照舊含 `index.html`）。`build_postmkt.py`／`src/fmclient.py`／`docs/date-semantics.md` 的引用註解同步。
- `data/summary/`、`data/analyses/` 舊檔留在 repo 未動；殘留見 `docs/backlog.md`。taiwan-flow-live-v2 與 taiwan-stock-news 的摘要分析 tab 另案移除。

## 2026-12-11 停用 AI 彙總自動場（summary.yml）

使用者 2026-12-10 裁定停掉 postmkt AI 彙總、不再用 Anthropic API 計費功能；2026-12-11 確認自動場自 12-08 晚（UTC 22:51）起
每場失敗，log 為 `Your credit balance is too low to access the Anthropic API`（3 份摘要 batch 與同步重試全失敗）：

- 刪除 `.github/workflows/summary.yml`（兩條 cron 兜底＋workflow_dispatch）。
- taiwan-flow-live-v2 Worker 同步停用 am／pm summary dispatch 並把 summary-am／summary-pm 移出健檢（該 repo 另一個 PR）。
- `build_summary.py`、`tests/test_summary_*`、`data/summary/` 舊檔（最後一筆 20261208-pm）與前端讀取處保留未動，殘留見 `docs/backlog.md`。

## 2026-12-10 月營收：每月 1–11 日每日初版、11 日後停止

使用者 2026-12-10 裁定（規格、設計、驗收條件與已知限制 `docs/revenue-beatmiss.md` §8）：

- `src/build_revenue.py`：拿掉五成門檻（`MIN_REPORTED`），可分析家數 ≥1 即寫檔、0 家不寫；payload 新增 `preliminary`
  （產出當下台北日期 ≤ 營收月份的下個月 10 日＝`true`，純函式 `filing_deadline()`／`is_preliminary()`）；翻轉時照寫檔。
- `revenue.yml`：cron `30 23 10-15 * *` → `30 23 * * *`；新增第一步台北日期守門，schedule／push 事件且台北日 >11 時跳過其餘步驟
  （job success、不用 `continue-on-error`），`workflow_dispatch` 不受守門。
- 月營收 tab：`preliminary === true` 時加「初版：申報期內，每日更新至 M/11」徽章與「初版只含已公布公司…」說明句。
- 代價（使用者已知悉）：台北 12 日以後的晚報與數字更正不再自動進當月檔（例：10 月檔 11/14 兜底班的 7769 鴻勁 149→150、Miss 13→12
  這類變動將不會發生），要補只能手動 dispatch 帶 `months`。提早時點無回測依據，標示句不變。
- taiwan-flow-live-v2 Worker 同批改為台北 1–11 日每天 dispatch（該 repo `docs/revenue-trigger.md` §6）。
- 測試：`tests/test_revenue.py`（門檻、`preliminary` 邊界、翻轉寫檔、workflow 守門結構）、`tests/test_revenue_frontend.mjs`（徽章出現／不出現、實跑 `revRender`）。

## 2026-12-09 加權指數支撐／壓力帶產物 `data/tech/taiex.json`

新增 `src/build_techlevels.mjs`（掛在 `diag.yml`）：以技術分析 tab 的同一組純函式、tab 預設參數，每晚把加權指數的支撐與壓力帶寫成檔案，
供 taiwan-flow-live-v2 Worker 的盤中「點位穿越」LINE 提醒使用（取代原本的 5 分急漲急跌提醒；使用者 2026-12-09 裁定，
只通知帶的上下緣、上漲下跌一併、不加註未回測標示）。規格 `docs/tech-levels.md` §7。

## 2026-11-30 技術分析 tab：選擇權改列近期契約前三大履約價

原口徑（未到期契約全部加總、兩側各取最大一個）在部位分散時會挑到遠價外履約價。改為只取最近到期的一個契約與最近到期的月契約、
現價上下 15% 內，兩側各列未平倉前 3 大並顯示口數與距現價 %；三個履約價都列入價位合併。口徑 `docs/tech-levels.md` §3。

## 2026-11-30 技術分析 tab：加權指數盤後暫補當日 K

FinMind 的加權指數日資料晚間才發布，收盤後查不到當日 K。查加權指數時改以 taiwan-flow-live-v2 的 `daysummary/latest.json`（收盤、高、低、成交金額）
與 `intraday/<date>.json`（開盤）暫補一根，畫面標「盤後暫補」並說明口徑；條件不符或讀不到就不補。口徑差異與實測見 `docs/tech-levels.md` §2。只補加權指數。

## 2026-11-30 新增「技術分析」tab（第 21 個）：現貨／期貨的支撐與壓力價位

規格、裁定與驗收條件：`docs/tech-levels.md`。使用者裁定不回測先上線，且本 tab 不標「未經回測」句、不訂事後驗證到期日。

- 現貨（加權／櫃買指數、個股、ETF）與期貨（台指期／小台）；前端即時查 FinMind（token 自備），按查詢才發請求；無新管線、CSP 未改。
- 方法：均線（含十年線 2400 日）、轉折高低、黃金分割、未回補缺口、分價成交金額、爆量 K 棒、錨定成交均價、整數關卡、樞軸點、選擇權最大未平倉、期貨夜盤高低；相近價位併成一檔並列方法種類數與成交佔比。
- 大盤與期貨另列外資期貨淨未平倉（最新值、變化、百分位、折線）。
- 測試 `tests/test_tech_frontend.mjs`（29 項）；既有測試的 tab 數 20→21。
- 2026-11-30 以真實 FinMind 資料實跑六個標的（`docs/tech-levels.md` §6），並據此調整選擇權取法（未到期契約合計、只看價外側）與併檔（缺口列上下緣、門檻 0.25×ATR 或 0.3%）。

## 2026-11-29 市場總覽交集表改版第二批：連續上榜天數、C 去重後合計、名次寫明方向與母數、各來源清單依數值排序

規格與定案：`docs/market-overview.md` §9（§9.3 實作定案）。性質為描述性顯示；**各來源成員、`rows` 的鍵／`count`／`hits`／順序、stale、計票群組完全不變**，
schema 維持 1、只增欄位（以 2026-11-27 的真實輸入對跑新舊兩版，去掉新增欄位後輸出逐位相同；流入側 golden 未重產）。

- **連續上榜天數**：交集列多帶 `streak`、層級多帶 `streak_from`。後端往回讀 `data/overview/daily/` 的每日快照（不讀本日那份 → 同日重建結果相同），
  缺交易日的快照、舊檔沒有流出側、該鍵中斷即停；交易日以 `series.json`／`sector_ranges_lite.json` 的日期清單判斷，讀不到時只排週末。
  畫面在列首行顯示「連續 N 日」（N≥2，中性色）。**不回填、不改寫過去日期的快照檔。**
- **來源 C 的去重後合計**：項目多帶 `m.net`——自 `diff.json` 的 `etfs[].buy／.sell` 逐筆 (ETF, 個股) 取主動淨額，範圍＝該產業入選次產業的聯集、每筆只計一次。
  2026-11-27 實檔：流入半導體 +9.20 億、流出 LED照明產業 −1.76、被動元件 −2.80，與 §8.1 記載的去重值相符。金額不是有限數的筆不計入並記在 `net_skipped`；
  `etfs` 或個股對映不可用時維持第一批的形狀。C 的成員不變、仍不帶名次。
- **名次**由「第 N 名」改為帶方向與母數（例「淨賣第 2／10」「同步買超第 5／30」「大戶增加第 20／20」；來源欄位 `rank_label`）。
- **資料日短標**：週頻、月頻來源在交集列的來源名後標「11/20」「10 月」。**短名**：月營收條目用「月營收」（分類仍由標籤顯示）；C 用「主動 ETF 次產業」（為了手機放大字級不多折一行）。
- **口徑提示**（`metrics[].tip`，放 `title` 與收合說明）：強度＝外資與投信金額較小者、RS 以 100 為分界；b 的「主動淨額」改標「全部 ETF 主動淨額」。
- **各來源清單**：沒有名次的來源改依數值排序顯示（B、C、E、b、c、d；D 沒有數值維持原順序），**只動前端顯示順序、資料檔 `items` 順序不變**。
  方向由後端 `list_desc` 明示：流入側由大到小、流出側由小到大；**流出側的 b′ 例外為由大到小**（第一項是同向 ETF 檔數，待使用者確認）。
- **舊檔相容**：第一批格式（無 `streak`／`rank_label`／`m.net`）與更早格式（無 `metrics`）照常顯示；測試新增第一批格式的原檔 fixture。
- **測試**：後端 +9（streak 的接續／缺口／無 `out` 舊檔／同日重建、C 去重與降級、實檔對照、`rank_label`／`short`／`tip`／`list_desc`、已提交快照可獨立重算），
  前端 +11（含 `via_note` 等拿掉 `esc()` 會紅的突變自證、`via_metric` 形狀不合）。
- **未動**：排序鍵、標示句、我的持股對照與其隱私約束、三站同步碼、`tbl()`、CSP、hash 路由、首屏請求清單。
- **資料檔**：`data/overview/latest.json` 與 `data/overview/daily/2026-11-27.json` 以本機 checkout 的同一份輸入重建（35,805 → 37,376 位元組）。
- **驗收後修正（同日）**：C 合計的標籤由「去重後合計」改為「**入選次產業合計**」，`tip`、`via_note`（「次產業金額不可相加；合計已去重，只含入選次產業」）與收合說明
  寫明不代表整個產業的主動淨額——範圍是入選次產業的聯集，與整個產業常差很多甚至反號（2026-11-27 半導體：流入側 +9.20、流出側 −9.53、整個產業 +3.25）。
  只有一個入選次產業的列不再顯示合計那一格（與下一行同一個數字；`m.net` 仍在資料檔、清單排序照用）。前端 `streak` 只接受 2–9999 的整數。
  資料檔重建後 37,502 位元組。Playwright 重跑 36 組版面全數通過；375 寬收合首屏（名稱＋至少一個數值可見）100% 流入 4／流出 3、130% 2／2、160% 2／1，與改動前逐格相同。上面「去重後合計」的敘述指的就是這個欄位。
- **階段**：①已實作（本機自測）。待獨立驗收、合併後線上截圖、排程首次產出核對 `streak` 與新欄位（⑤）。

## 2026-11-28 市場總覽交集表改版第一批：每列看得到各來源的實際數值、個股收盤與漲跌、說明預設收合、各來源清單

規格與定案表：`docs/market-overview.md` §8（§8.1 定案表、§8.2 與 §8.4 的實作定案）。

- **起因**：使用者以手機截圖回報交集表只有「●／·」沒有任何數值，說明文字多、投資資訊少；類股表的「依據」欄在手機上要橫捲才看得到。
- **後端 `src/build_overview.py`（schema 維持 1、只增欄位）**：每個來源多帶 `metrics`（各數值的 label／單位／小數位／是否帶正負），
  每個項目多帶 `m`（該來源用來入選的實際數值）、`rank`（名次）、`tag`（月營收分類名）、`viam`（C 各入選次產業自己的金額）；
  個股層的項目與交集列多帶 `px`（收盤、當日漲跌%、價格資料日，取自 `data/diag/diag.json`）。四捨五入走 `js_round`（新增 `rnd()`），
  非有限數一律 `null`。**各來源成員、`rows` 的鍵／`count`／`hits`／順序、stale、計票群組完全不變**：以 2026-11-27 的真實輸入對跑新舊兩版，
  去掉新增欄位後輸出逐位相同；流入側 golden 未重產，測試改為去欄後比對（`strip_s8`）。
- **驗收後更正（同日）：C／C′ 不帶上卷合計與名次。** 初版把上卷到同一產業的各次產業金額相加當合計，但同一檔個股常同屬多個次產業、
  `diff.subs[].val` 各自含它，相加會重複計算（2026-11-27：流入側半導體顯示 +22.02 億、去重後 +9.20 億；流出側 LED照明產業 −3.53／−1.76）。
  現在 C 的 `metrics` 為空、項目不帶 `m`／`rank`，只留 `viam`，來源另帶 `via_metric`（單位與格式）與 `via_note`；
  畫面逐一列各次產業金額並註明「同一持股可能同屬多個次產業，不可相加」。C 的成員與交集判定不變。加回歸測試（把合計加回去會紅）。
- **取不到的**：D（連湧／新湧）來源檔只有次產業名、沒有數值；b 的金額是該檔全部 ETF 的主動淨額（不是只加同向的）；
  千張大戶的持股比率本身未帶出（欄位先後語意未查證）；diag 未涵蓋的個股 `px` 為 `null`。
- **前端**：兩張交集表改為每列一個區塊（不經 `tbl()`、不需橫捲、不提供欄位排序）：第一行名稱（個股附側欄鈕、收盤與漲跌）＋清單數，
  其下只列**命中的來源**與其數值、名次、分類、上卷前的次產業；未命中的來源不再顯示「·」。同列在同一計票群組命中 2 個以上來源時歸在一起並標
  「同組算 1 票」。交集區常駐只留標示句、兩側切換、基準日與未計入來源的短句；口徑、計票與來源狀態收進預設收合的「來源與口徑說明」。
  交集表之後新增「各來源清單」（逐來源一個預設收合的 `<details>`，資料檔順序、不另排序不計分；有名次的來源列前 10 項、
  沒有名次的來源全列——後者的資料檔順序是依產業名，截斷會依筆劃丟項目；未計入的來源照列並標明）。
  舊資料檔（沒有 `metrics`／`m`／`px`）只列來源名、不顯示數值。
- **未動**：排序鍵（清單數遞減、同數依鍵）、標示句、我的持股對照（含隱私約束）、三站同步碼、`tbl()`、CSP、hash 路由、首屏請求清單
  （Playwright 對跑改動前的 `index.html`：首屏 4 筆、市場總覽 tab 14 筆，逐項相同；展開／收合與切換兩側 0 筆新請求）。
- **資料檔**：`data/overview/latest.json` 與 `data/overview/daily/2026-11-27.json` 以本機 checkout 的同一份輸入重建（15,353 → 35,805 位元組）；
  更早的每日快照沒有回填新欄位。
- **測試**：`tests/test_overview_build.py` 39 → 49 項（數值／名次／`px`／JS 四捨五入／與前端純函式對跑／實檔欄位守門；11 種突變實測皆紅）；
  `tests/test_overview_frontend.mjs` 34 → 47 項（純函式、舊檔降級、渲染函式實跑的結構與注入、收合結構讀碼；9 種突變實測皆紅）。
- **已知限制**：「各來源清單」中沒有名次的來源依資料檔順序（B、C、D、E 為產業名）全列，不是依數值排序（§8.4 定案段）；
  375×667、字級 160%、流出側收合首屏，第一列命中四個來源、整列不完整在視窗內（名稱與前幾個數值可見）；
  「連續上榜天數」屬第二批，未做。手機實測數據見 `docs/market-overview.md` §8.4 定案段。

## 2026-11-18 早場彙總把前一個交易日的美股數字寫成隔夜美股：閘門改比資料日＋頁面標示

- **事故**：2026-11-18 早場（`data/summary/20261118-am.json`，台北 07:05 產出）的「盤勢綜合研判」寫「隔夜美股利空延續：費半-5.3%、台積電ADR-6.3%（11/17）」，
  那其實是美股 11-16 的數字；11-17 的資料當時尚未入庫（常態約台北 07:40）。
- **根因在上游**：taiwan-flow-live-v2 的 `us.json` 頂層 `date` 取各列資料日的 max，當天 06:37–06:58 三版 24 列中只有 1 列是 11-17，
  `date` 就被推成 `2026-11-17`。上游另案改為眾數（平手取較舊者）。
- **本 repo 的缺口**：am 場齊全閘門第二階段對美股只看 `us.json` 的 `generated_at` 是不是今日（`us_is_today()`）。us 班 05:05 起每輪都重寫
  `generated_at`，所以這個判準對「資料日有沒有推進」沒有鑑別力，早場常態在美股入庫前就放行。
- **修法**：
  1. 閘門改比資料日：`us_is_fresh()`＝`us.json` 的 `date` ≥ `last_expected_us_trading_date(today)`（Worker `lastExpectedUsTradingDate` 的 Python 移植：
     台北二~六＝昨日、日／一＝上週五、美國假日不處理；兩處要同步）。仍是**軟等**：最多 60 分、每 5 分輪詢、逾時照跑不 skip。pm 場未動、不讀 us.json。
  2. 留痕：am 場輸出 JSON 頂層新增 `us_gate: {expected, got, fresh, waited_sec}`（以實際拿去組素材的那份 us.json 計算；`--no-wait` 時 `waited_sec`＝0）；
     `fresh=false` 時 `index.json` 該筆 run 多帶 `us_stale: true`。只增不改，pm 場與舊檔沒有這些鍵。
  3. 前端：市場總覽卡 6 徽章加該場產出時間（台北）；該場 `us_gate.fresh===false` 時顯示一句中性說明（「彙總分析」tab 自動產出展開時同樣顯示）。
     首屏請求清單、`tbl()`、hash 路由、CSP 未動。
- **三站同步碼未動**：`gather_*`／`SYS_*`／`callClaude`／`mdToHtml`／`linkifyStocks`／`ghSaveAnalysis`／`sumCtx*`／`insightCostText` 位元組不變
  ——也就是**模型拿到的素材與指示沒有變**，本批只做「等」與「標示」。
- **已知限制**：
  - 軟等逾時仍會照跑；那一場文中仍可能把前一個交易日的美股數字寫成隔夜美股，只是頁面會標示（LINE 圖卡等其他消費者不會看到這句）。
  - 時間餘裕（依程式與排程推算，未經多日實測）：Worker 在 morning.json 落地後 dispatch（常態約 07:0x～07:1x 起跑），軟等上限 60 分 → 最晚約 08:0x～08:1x 放行；
    美股常態約 07:40 入庫，正常日會在 07:45～07:50 前後放行（早場產出因此比以往晚約 40 分）。美股晚於約 08:00 才入庫的日子仍會逾時照跑。
  - 美國國定假日不處理：假日隔天 `date` 不會推進，早場會白等 60 分並被標成「未達預期」（誤標）。
  - 已產出的 `20261118-am.json` 沒有重產，也沒有 `us_gate`（頁面不會對它顯示說明句）。
  - 上游若尚未改眾數，`date` 仍可能被少數先到的列推前，此時本閘門同樣會被騙——兩個 PR 要都上線才完整。
- 測試：新檔 `tests/test_summary_us_gate.py`（38 項：預期日各星期／跨月跨年、與 Worker JS 逐日對跑、us.date 等於／早於／晚於預期、讀不到與壞形狀、
  軟等逾時照跑、pm 不受影響、`us_gate`／`us_stale` 寫入）；`tests/test_overview_frontend.mjs` 31 → 34 項。三個突變（只看 `generated_at`／週一預期日算成週日／逾時不寫旗標）實測皆紅。

## 2026-11-13 市場總覽：盤勢卡「標籤／數值」列在手機被擠成一字一行（使用者回報）

- 現象：手機上卡 3（外資台指期）、卡 4（市場情緒）的標籤欄過寬，數值被擠成一個字一行直排。
- 原因：`.ov-kv` 為 `grid-template-columns:auto 1fr`；標籤長（含日期）時 `auto` 欄吃掉大部分寬度，而卡片的 `overflow-wrap:anywhere`
  讓數值欄的最小寬度塌成一個字。
- 修正（只動 CSS 兩行）：`.ov-kv` 改 `fit-content(46%) minmax(0,1fr)`（標籤欄最多 46%、數值欄保底拿其餘寬度）；
  `.ov-kv b` 加 `overflow-wrap:break-word`（數字不在中間斷開）。`ovKv()` 有五個呼叫點（卡 1–5），一併受惠；卡 6、7 不使用它。
- 先前驗收只量了交集表的逐格裁切，沒量盤勢卡的數值欄寬——驗收缺口，本次補量：獨立驗收以 8 種寬度（280～1280）× 4 種字級（預設／130%／160%／22px）共 32 組對照：
  「數值本體在數字中間斷行」改動前 26 組有、改動後 0 組；各組最窄數值欄由該列的 4.8%～36.1% 變為 48.9%～51.0%
  （最低 48.88% 出現在 280 寬）；整頁無水平捲軸、pageerror 0。代價：長標籤行數變多（375 寬預設字級 2 行、放大 160% 時最多 4 行）。
  未驗：真實手機的系統字級放大（只以 html 字級模擬）。

## 2026-11-13 市場總覽：加「我的持股對照」

使用者 2026-11-13 裁定「暫以最小作法」：在市場總覽的交集表之後加一段，列出持股出現在哪些流入側／流出側個股層來源。
規格與實作定案 `docs/market-overview.md` §7。純前端、後端與資料檔 schema 未動。

- **做法**：持股清單沿用持股診斷的 `diagHoldings()`（過 `HOLD_CODE_RE`），與已載入的 `data/overview/latest.json` 在瀏覽器內比對
  （純函式 `ovHoldLayer`／`ovHoldMatch`，渲染 `ovHoldHtml`）。只用計入的來源；「在交集表內」取資料檔該側 `stocks.rows`（群組數 ≥2，不重算）；
  兩側並列、列順序＝持股原順序，不排序、不計分、不加燈號；未命中只計數；`out` 缺時只對照流入側。類股層對照需要代號→產業對映檔（會新增請求），未做。
- **隱私（約定 6 不動）**：零新增網路請求；不寫瀏覽器儲存；持股代號不進 URL／hash／history／任何請求；個股欄不放個股摘要側欄鈕
  （它會把代號寫進網址 `stock=`）；「前往持股診斷」只切 tab。Playwright 實測有／無假持股的請求清單 14 筆逐項相同。
- **標示**：對照對象是未經回測的來源清單，四種狀態（未設定持股／資料檔讀不到／全部未命中／正常）都逐字顯示「AI 研判，未經回測，非保證」；用語中性、無操作字樣。
- 未動 `tbl()`（本段是手寫 4 欄表）、CSP、三站同步碼、hash 路由；CSS 只加 `.ov-hold`／`.ov-go`。375／390／1280 整頁無水平捲軸、本段逐格零裁切。
- 測試：`tests/test_overview_frontend.mjs` 25 → 31 項（六個突變實測皆紅）。README tab 表補「市場總覽」列、`docs/date-semantics.md` 補 `out` 一列（上一批漏記）。

## 2026-11-13 市場總覽：交集表加「資金流出側」

使用者 2026-11-13 指示處理先前列為未做的資金流出側；沿用 2026-11-12 的裁定條件（無回測依據、逐字標示「AI 研判，未經回測，非保證」、
每日快照留存、列入事後驗證）。用語一律「資金流出側」，畫面與文件不寫成放空／賣出建議。規格與定案 `docs/market-overview.md` §6。

- **後端**（`src/build_overview.py`）：同一批來源函式加方向參數（`SIDES`），`judge`／`intersect`／容許窗未動，沒有第二份實作。
  資料檔 schema 仍為 1、只增不改：新增頂層 `out:{sectors,stocks}`（形狀同流入側），`daily/<date>.json` 同步帶 `out`。
  流入側輸出逐位不變——以加流出側之前（`23a2cbf`）的輸出為 golden（`tests/fixtures/overview_inflow_golden.json`）測試守門；
  另以線上 raw main 實跑，流入側與 repo 內原有的線上快照除 `generated_at` 外完全相同。
- **來源定案**（逐一打開實檔核對）：A′ r5 三大法人淨賣前 10（基準）；B′ 籌碼雷達 `acc_out`「加速流出」（`acc_in` 的嚴格鏡像；
  保證近 5 日淨額 <0，與 A′ 仍併「法人資金流」一組）；C′ 主動 ETF 次產業減碼前 10（上卷）；E′ 日級輪動雷達連續 3 日「轉弱」或「落後」
  （前端沒有現成鏡像清單，以同一純函式 `rrgdPersistList` 換象限名取得）；a′ `pages.sync.sync_sell`（基準）；b′ `nSellers(s)>=2`；
  d′ 月營收「Miss」「低預期仍Miss」；e′ `radarHolders().down`。**不納入**：D′（`morning.json` 的 `signals` 沒有退潮類訊號）、
  c′（追蹤名單只有選入）、f（同流入側）——三者以 `excluded` 列在來源狀態列。
- **前端**：交集區加「資金流入側／資金流出側」切換（預設流入側；`OV.side` 只存記憶體，不進 hash、不進 localStorage；切換不發請求）；
  流出側同樣有來源狀態列、標示句與說明列（如實列出各來源定案與無對應來源者）；資料檔沒有 `out` 時流出側顯示「尚無資料」、流入側照常。
  未動 `tbl()`、CSP、三站同步碼、hash 路由；CSS 只加 `.ov-sides`。
- **實跑**（2026-11-13，線上 raw main，基準日 2026-11-12）：流出側類股交集 3 列（其他、半導體、醫療器材）、個股交集 6 列
  （2059、2344、2603、3450、3706、5289）。本機姊妹 repo checkout 的 `morning.json` 比線上舊（會讓流入側 D 由計入退回另列），
  故 repo 內快照採 raw main 那次的產出，`--src-root /home/user` 的產出只寫暫存目錄比對（兩者流出側交集列相同）。
- 測試：`tests/test_overview_build.py` 28 → 39 項（流出側方向／門檻／群組／count≥2／stale、與前端口徑對跑含 `nSellers`／`down`／轉弱・落後、
  流入側 golden）、`tests/test_overview_frontend.mjs` 22 → 25 項（`ovSide` 降級、切換只存記憶體、用語）。workflow 未改。
- 未定：`morning.json` 的 `recap.down_subs`（昨退次產業）是否可當 D′，見 `docs/market-overview.md` §6.4。

## 2026-11-13 市場總覽：上線驗證與文件更正（程式行為不變）

- **上線驗證**：PR #38 合併（`ec44f8c`）；線上 `index.html` sha256 與 main 相同；push 觸發的 mktbal run 43339158924 的 overview 步驟成功，
  十個來源自各 repo raw main 全數讀取成功（先前唯一未驗的「CI 跨 repo 讀檔」已實證）；線上 `data/overview/latest.json` 為該班產出。
  **未做**：真瀏覽器開線上頁面（沙箱瀏覽器連不到外網，以 curl 比對檔案）。
- **更正「D 連湧／新湧恆為另列」**：錯的。晚間建置時 D 為 `stale` 不計入；隔天早上 `morning.json` 更新後再建置，D 資料日等於基準日而計入
  （該班 2026-11-12 的類股交集由 4 列變 6 列）。使用者 2026-11-13 裁定：**維持現行行為、只改文件**。
  影響：同一基準日的 `data/overview/daily/<date>.json` 以最後一次寫入為準、可能前後不同；事後驗證以檔內 D 來源的 `counted` 判斷。
  `index.html` 總覽說明列那一句同步改寫（原寫「故只另列、不計入」，D 計入時畫面自相矛盾）；`src/build_overview.py` 只改一行註解。
- 文件數字同步：上一節的 overview 測試項數（28／22）、README「頂列與本區塊」段的 tab 數（20／19）。

## 2026-11-12 市場總覽 tab（`overview`；使用者裁定：標示後先上線）

`index.html` 新增第 20 個 tab「市場總覽」（`TABS` 第一個，預設 tab 仍是 `insight`）＋後端 `src/build_overview.py`。
規格、各來源定案與驗收條件正本 `docs/market-overview.md`。

- **鐵律 8 裁定登錄**：使用者 2026-11-12「標示『AI 研判，未經回測，非保證』後上線」。交集表依「出現在幾個來源清單」排序、無回測依據；
  三種畫面狀態都逐字顯示標示句；每日快照 `data/overview/daily/<date>.json` 留存，列入事後驗證。只做偏多（資金流入）側。
- **盤勢七項**（描述性、每項自帶資料日）：當日總結／三大法人／外資台指期／市場情緒／大盤餘額，另附 AI 文字的盤勢綜合研判與晨報重點（標「AI 研判」）。
  全部同源相對路徑、切到本 tab 才抓，首屏請求清單不變、CSP 未改。
- **交集表來源定案**：類股 A 產業鏈資金流前 10（基準）、B 籌碼雷達加速流入、C 主動 ETF 次產業加碼前 10（上卷到產業）、E 日級輪動雷達改善／領先；
  D 連湧／新湧的資料日是前一交易日，晚間建置時判過期、另列不計入。個股 a 同步買超 Top30（基準）、b 主動 ETF ≥2 檔同買、c 選股二追蹤、
  d 月營收 Beat（月頻容許窗）、e 千張大戶週增前 20（週頻容許窗）；**f 彙總分析精華標的不納入**（八場標題七種寫法，方向無法可靠解析）。
- 分類體系實查：flows chain、classify、chain_daily 三者 47 個產業名完全相同；次產業 484 個中 19 個同名掛多個產業，這些不上卷。
- 首份快照（2026-11-12，本機 checkout 實跑）：類股交集 5 列、個股交集 18 列（**同日驗收後修正為 4 列／18 列，見下**）。
- **獨立驗收（綁 `7e72bf7`）後的修正**：
  - **A、B 重複計票**：兩者讀同檔同窗，`acc_in` 保證近 5 日淨額不為負，B 成員進 A 前 10 就自動 2 票。改為通用的**計票群組**
    （來源帶 `group`）：A、B 併為「法人資金流」只算 1 票，`hits` 與畫面仍分別標出。類股交集 5→4 列（「資通訊安全」原只靠 A＋B 上榜，移出；
    「製藥」3→2 票）；個股層逐對查過無同型問題，18 列不變。
  - **測試缺口**：補 7 支後端測試（count≥2 門檻、A／C 前 10、A 只收正值、B 只收加速流入、E 以真實序列 fixture 走通 build、C／b 過期路徑、
    同來源重複鍵去重、計票群組）；驗收指出的 8 個突變逐一實做，各至少一支測試轉紅後還原。
  - `mktbal.yml` 拿掉 `add_all: "true"`：composite 的 add_all 路徑是 `git add -A … 2>/dev/null || true`，會把主產物的 add 失敗一起吞掉；
    改回原本的 `git add <paths>`、只在 paths 追加 `data/overview`（目錄已在 repo 內，overview 步驟失敗時不會報 pathspec 錯）。`diag.yml` 本來就開著 add_all，行為未變。
  - README 的 tab 數標題同步為二十個；畫面說明列補寫計票群組與 D 只另列的原因。
  - `tests/test_pm_retry.py` 的 e2e 以 `playwright==1.63.0`（與沙箱瀏覽器相符）實跑 8 項全過，含改過的 tab 數斷言。
- 排程：`diag.yml`（pick2 之後）與 `mktbal.yml` 各加一步，`continue-on-error`、commit 之後才轉紅；內容沒變不重寫檔。
- 測試：`tests/test_overview_build.py`（28 項，含 node 對跑前端口徑逐位比對）、`tests/test_overview_frontend.mjs`（22 項）；
  既有測試中寫死的 tab 數同步（19→20；只收純小寫 id 的 regex 為 18→19）。未動 `tbl()` 與三站同步碼。
- 驗證（Playwright，http.server 起在上一層、外網請求擋掉）：20 個 tab 逐一點擊無非網路類 console error／pageerror；首屏請求清單與改動前相同；
  375／390／1280 整頁 `scrollWidth == innerWidth`、兩張表 175 格逐格 `scrollWidth − clientWidth == 0`；`latest.json` 404 與載入中都看得到標示句；
  注入 `<img onerror>` 到來源名稱／日期／AI 文字共 85 處皆以字面顯示、未執行。
- 未驗證：CI 上讀 raw main 的實際連通（只以本機 checkout 實跑）；線上頁面要等合併後才能看。
- 範圍外發現（未處理）：`tests/test_pick2.mjs` 在同層有 taiwan-backtest checkout 時失敗（universe 現為 121 檔、測試寫死 117），與本批無關。

## 2026-11-12 月營收 Beat／Miss：階段一（資料管線）

使用者需求：每月 11 日比較上月營收與預期，聚焦 beat／miss 公司（參考陸行之的月營收分析框架）。規格、口徑與驗收條件正本
`docs/revenue-beatmiss.md`。本批只做階段一：`src/build_revenue.py`、`data/revenue/universe.json`（150 檔、30 個次產業）、
`data/revenue/expect.json`（A／B 層預期 3 筆，皆附來源網址）、`.github/workflows/revenue.yml`、`tests/test_revenue.py`（18 項，離線）。
**未動 `index.html`、未動既有管線與測試；目前沒有任何 tab 讀這份資料。**

- 預期基準三層：A 公司財測、B 媒體引用的外資或市場預估（`expect.json`）、C 模型（趨勢延續與歷史季節性的幾何平均）。
  驚喜%＝季累計 ÷（預期季營收 × 正常進度）− 1；C 層季內第 2、3 個月改算當月增量。門檻 A／B ±10%、C ±15%、認列不穩次產業 ±25%。
- **鐵律 8**：分類沒有回測依據，門檻只用 2026 年 7–10 月試作校準。資料檔自帶 `label`；階段二上畫面前須取得使用者裁定。
- **彭博共識不進本 repo**（使用者 2026-11-12 同意彭博層只走私下流程；repo 與 Pages 皆公開）。
- 排程每月 11–16 日 07:30 台北各一次（申報期限 10 日、遇假日順延）；內容相同時不重寫檔，不產生只有時間戳的 commit。
- 驗證：以同一份營收資料重跑 2026-08／09／10，與試作腳本逐檔比對 447 筆（149 檔 × 3 個月）`cls`／`sur`／`exp_q`／層級全數一致
  （試作端同步移除三筆未查證預期：2330、5269、6515；此比對在移除 2308 之前做，移除後僅 2026-10 的 2308 改走 C 層、其餘 446 筆不變）。`ruff check .` 無違規。
- 獨立驗收（fresh-context，綁 commit `be4c146`）後的修正：`expect.json` 移除 2308（媒體轉引的「市場共識」來源不明，可能出自資料商）；
  規格補寫歷史不足的處理與次產業成分口徑；營收為 0 時年增／月增改回 −100%（原為空值）；`--month` 加格式檢查；
  已公布未達五成不寫檔；抓取失敗超過一成改為立即中止。修正後 `pytest` 260 項全過。
- **鐵律 8 裁定登錄（2026-11-12）**：使用者同意「無回測依據、標示『未經回測』先上線」，階段二畫面須逐字標「AI 研判，未經回測，非保證」，列入事後驗證（階段三回測）。
- 上線結果：`revenue` workflow 實跑成功（2026-10 與回補 2026-08／09，皆 149/150），CI 產出與本機重建內容相同；線上網址未能由雲端 session 直接讀取（網路白名單）；使用者 2026-11-12 回報線上看得到。
- 已知限制：FinMind 全市場單次查詢（不帶 `data_id`）未實測，管線逐檔查 150 次；鴻勁（7769）上市未滿兩年、歷史不足，列在 `missing`。

## 2026-11-12 月營收 Beat／Miss：階段二（前端「月營收」tab）

`index.html` 新增第 19 個 tab `revenue`（標籤「月營收」，排在「市場情緒」之後、「日期」之前）；驗收條件正本 `docs/revenue-beatmiss.md` §5。
**獨立驗收（fresh-context，綁 commit `8d09c7e`）§5 第 1–11 條全數通過；已 push，`tests`／`canon`／pages 部署皆成功。§5.12 線上頁面因雲端 session 連不到 `shihpc.github.io` 未直接驗證，待使用者確認。驗收者的四項建議與兩項待裁示取捨記在 `docs/revenue-beatmiss.md`「階段二結果」。**

- 資料只在切到本 tab 時才抓：`data/revenue/index.json` → 選定月份檔（同源相對路徑、CSP 未改）；in-flight 去重、失敗不重試、不拋錯；
  `months` 空或 `latest` 無效顯示「尚無資料」。首屏請求清單與改動前相同（Playwright 比對 HEAD 版）。
- **鐵律 8**：依使用者 2026-11-12 裁定先上線，畫面三種狀態都逐字標「AI 研判，未經回測，非保證」；資料檔 `label` 缺值或不含該句時退回常數。
  列入事後驗證（階段三回測），結論出來前不得拿掉標示。
- 內容：營收月份／季內第幾個月／已分析檔數／產出時刻徽章、口徑說明（門檻取資料檔 `thresholds`）、`missing` 逐檔明細；
  四類摘要、次產業表（並列台積電年增）、個股表 15 欄（分類與次產業下拉篩選，預設資料檔順序）。月份下拉＋hash `rm`
  （只在 `tab=revenue` 讀寫、白名單、最新月不寫入）。
- 分類為中性色文字、不新增燈號；漲跌著色只用在月增%／年增%／驚喜%。來源欄網址為純文字。CSS 一律 `.rev-*`；`tbl()` 未改。
- 未動三站／四站同步碼、CSP、既有 tab 行為、`src/build_revenue.py` 與 `data/revenue/*`。
- 測試：新增 `tests/test_revenue_frontend.mjs`（18 項）＋`tests/test_revenue_frontend.py`＋`tests/fixtures/revenue_sample.json`；
  既有測試因 tab 數與區段邊界調整四處：`test_frontend_moved.py`（tab 數 18→19、末段順序、另加 `rm` 白名單案例）、
  `test_social_display.py` 與 `test_pm_retry.py`（純小寫 id 的 tab 數 17→18、末段順序）、`test_sentiment_frontend.mjs`
  （市場情緒區段的結尾錨點由「日期 tab」改為「月營收 tab」，因為新區段插在兩者之間）。`pytest` 262 項全過、`ruff check .` 無違規。
- 實測（Playwright，375／390／1280）：19 個 tab 逐一切換，console error 與 HEAD 版相比無新增（本機沒有姊妹 repo 與外網，兩版同樣的 404／連線失敗）；
  整頁無水平捲軸、兩張表逐格零裁切；月份切換、`rm` 深連結、非法 `rm` 退回最新月、篩選、index 404／`months: []`／壞 JSON／月份檔 404 降級、
  惡意字串不執行皆通過。
- 取捨：個股表凍結欄是「分類」（照規格欄序）；篩選狀態不進 hash；手機未藏欄（表格內橫捲）。

## 2026-11-12 月營收 Beat／Miss：階段二之二（月營收 tab 調整）

使用者 2026-11-12 對階段二的兩項取捨與驗收者建議裁示「依建議」；驗收條件正本 `docs/revenue-beatmiss.md` §6。只動 `index.html` 月營收區段
（`applyHash` 的 `rm` 分支未動）。**獨立驗收（fresh-context，綁 commit `422d11d`）§6 八條全數通過，已 push。**

- **凍結欄改為代號**：個股表欄序改為代號、名稱、分類、次產業…（只把分類移到名稱之後，仍 15 欄）；`tbl()` 凍結第一欄，所以手機橫捲時固定的是代號。`tbl()` 未改。
- **來源欄去網址**：新增純函式 `revSrcText()`（`rev-pure` 區段），畫面上把 `https?://` 起至下一個空白或結尾去掉並修剪前後空白，去掉後為空顯示「—」；
  仍經 `esc()`、不產生連結。資料檔不改（網址仍在 `data/revenue/*.json` 與 `expect.json`）。
- **切月重設篩選**：新增 `revSetMonth()` 作為 `REV.month` 唯一賦值處（下拉、hash `rm`、`hashchange`、首次選月都走它）；月份真的改變才把分類與次產業篩選退回「全部」，
  同月份內重繪不重設。處理的是「帶著篩選切月看到 0 檔而誤以為沒資料」。
- **晚到請求不亂重繪**：月份檔請求完成時只有「仍在月營收 tab 且該月份＝目前選定月份」才重繪（資料照樣進快取）；`index.json` 完成時只有仍在本 tab 才重繪
  （這一半原本就是如此，本批補測試）。處理的是非選定月份晚到時整頁重建、表格橫捲位置被重置。
- **不處理**（§6.5）：畫面另列 `fetch_failed`（抓取失敗的檔已在 `missing` 內以原因列出）；月份檔 `month` 不符的訊息區分。
- 測試：`tests/test_revenue_frontend.mjs` 18 → 21 項（欄序斷言更新；新增 `revSrcText` 純函式測試（含實檔三個月逐列）、切月重設篩選、晚到請求——
  後兩項把 `revLoadMonth`／`revSetMonth`／`revEnsure` 原始碼抽出，配假 `loadJSON`／`render` 在 node 沙箱實跑）。`pytest` 262 項全過（mjs 由單一 pytest 案例代跑，
  故總數不變）、`ruff check .` 無違規。
- 實測（Playwright，對照版＝`8fbcc9a` worktree；外網在瀏覽器端一律中止以使兩版環境雜訊一致）：19 個 tab 逐一切換，console error／pageerror 與對照版逐 tab 相同、
  月營收 tab 為 0；375／390／1280 整頁 `scrollWidth == innerWidth`，次產業表（186 格）與個股表（2,250 格）逐格零裁切、無換行；375 下個股表橫捲 400px 後
  代號欄 `position: sticky`、`left` 不動（捲 200 與捲 400 時皆為 9px；未捲時 21px——`tbl()` 既有的 `left:-12px` 內距補償）；2026-10 的 4966／3443／2383
  來源欄不含 `http`、`#main a` 為 0；切月（下拉／網址 `rm`／頁內改 hash）篩選回「全部」且列數＝該月 `rows` 長度，同月份重繪與 hash 帶同月不重設；
  頁內延遲 fetch 讓 9 月晚於 8 月回來，畫面停在 8 月、`#main` 的 MutationObserver 次數不變、橫捲位置保留；請求在途時切到別的 tab 不因月營收請求而重繪該 tab（`dates` 等 tab 自己的既有重繪不在此列，見 docs「階段二之二結果」疑點結案）；
  第一次載入與正常切月（含延遲）仍會畫出。同一支腳本對 `8fbcc9a` 跑，上述新行為各項皆為 FAIL（檢查有鑑別力）。

## 2026-11-13 月營收：階段三（回測腳本）

**本批只有腳本、workflow、測試與文件；尚未實跑、尚無任何回測結果，`data/revenue/backtest/` 尚不存在。** 畫面「AI 研判，未經回測，非保證」標示不變。

**實跑結果（2026-11-13，run 43267484432，資料 commit `c389f4d`；報告 `docs/revenue-backtest.md`）**：評估 2019-04～2026-09 共 90 個月、13,047 筆事件，
`TaiwanStockPriceAdj`（還原價）與加權報酬指數皆取得，抓取失敗 0。主口徑（對股票池等權、20 個交易日）Beat−Miss 每月價差平均 2.508%、月群聚 t＝4.491，
前半期 3.0051%、後半期 2.0108%——**依 §7.2 預先登錄判準機械判定為「有回測支持」**。5 日（t＝0.93）與 10 日（t＝1.975）不成立；
「高預期仍 Beat」（t＝1.809）與「低預期仍 Miss」（t＝−0.962）兩子類各自未達顯著；各類 20 日超額的中位數皆為負、勝率皆低於 50%。
門檻格點：樣本內 t 值最大的是 10／20，但現行 15／25 的樣本外表現較好（2.0108%、t＝2.342），無更動門檻的依據。
**畫面標示與門檻未動，待使用者依報告 §6 裁定。**（上一句「尚未實跑」為腳本 commit 當時的狀態。）

**獨立驗收（fresh-context，驗 commit `a600b9f`／資料 `c389f4d`）§7.4 第 5–7 條通過**：只讀 `events.csv` 重算 2,466 項全部一致；以 FinMind 原始價格抽查 8 筆，進出場日全符、7 筆報酬逐位相同、1 筆差異可由除息解釋；報告四張表 153 格數字全部對得上。驗收指出的 5 處文字偏寬／漏註已修正，並把三項穩健性檢查與集中度、中位數口徑、勝率基準等補充觀察寫入報告 §4b（去掉最好的 5 個月後價差 1.881%、t＝3.652；以中位數計只有 1.377%）。

**使用者裁定（2026-11-13，看過回測報告後）：選項 A——畫面標示維持「AI 研判，未經回測，非保證」不動。**門檻維持 15／25（使用者未裁示更動，報告亦無更動依據）。`index.html` 未動。
設計、預先登錄判準與驗收條件正本 `docs/revenue-beatmiss.md` §7（`ba27fbb` 已定案，本批未改 §7.1–7.3）。
**未動 `index.html`、`src/build_revenue.py`、`data/revenue/` 既有檔、既有測試與其他 workflow。**

- `src/backtest_revenue.py`：分類只呼叫 `build_revenue.parse_series`／`analyze`（不帶 override）／`classify`，只回測 C 層、不讀 `expect.json`。
  事件日（期限日＝公布月 10 日起第一個交易日，t0＝次一交易日開盤，持有 5／10／20 個交易日收盤出場；日曆取 2330）、等權基準超額、
  對加權報酬指數超額（參考）、各類 × 持有期統計、Beat 類合計 − Miss 類合計每月價差與月群聚 t 值、對半切、逐年、
  門檻格點（`TH_C` 10／15／20／25／30，lumpy＋10；前半選、後半驗，樣本內外並列）、§7.2 機械判定 `verdict`。
  產出 `data/revenue/backtest/summary.json`＋`events.csv`；參數 `--cache-dir`／`--out-dir`／`--offline`。
- 門檻格點實作：`th_override()` 暫時覆寫 `build_revenue.TH_C`／`TH_C_LUMPY`、`finally` 還原，仍由 `classify()` 本身分類（不寫第二份分類規則）；
  測試證明預設門檻下逐筆相同、例外時也會還原。
- `.github/workflows/revenue-backtest.yml`：只有 `workflow_dispatch`；`commit-data` 的 `paths: data/revenue/backtest`；timeout 90 分
  （約 302 次 FinMind 請求，正常估 10–20 分鐘、**未實測**；限流最壞約 35–70 分鐘後因失敗超過一成中止）。
- `tests/test_revenue_backtest.py`（28 項，離線）：事件日（10 日為交易日／週末／春節連假／跨年／日曆邊界）、N 日報酬、等權基準與超額、
  月群聚統計手算例、對半切、門檻格點、§7.2 判定、防偷看（合成序列截斷 vs 不截斷逐欄相同；有 `/tmp/revcache` 時另跑真實營收快取，沒有則 skip）、
  合成資料端到端（含由 `events.csv` 重算每月價差與 t 值、退回未還原價、報酬指數缺、失敗超過一成中止）。`pytest` 290 項全過、`ruff check .` 無違規。
- 本機端到端（真實營收快取 150 檔自 2021-01 起＋**合成價格**，產出寫到暫存目錄、未進 repo）流程走通；其數字無意義、不記錄。
- **規格未明定、由實作者補的細節（實跑前請確認，皆已寫進腳本註解）**：①等權基準成員＝同月同持有期股票池內所有算得出報酬的個股，**含無法建立預期的「未分類」個股**
  （這些列寫進 `events.csv` 供重算，但不算事件）；②進場日或出場日該檔無價（停牌／未上市／開收盤 ≤0）＝該持有期無報酬，不以鄰近日代替；
  ③加權報酬指數只有收盤值，指數報酬以「期限日收盤 → 出場日收盤」近似；④對半切＝評估月份前 `len//2` 個為前半；逐年依**營收月份**的年度；
  ⑤格點「最佳門檻」以前半期 20 日價差的月群聚 t 值最大者為準（同值取較小門檻），並另列以平均價差選的結果；
  ⑥§7.2「只有 5／10 日成立」解讀為主口徑兩項皆不成立、但 5 日或 10 日**兩項條件皆成立**；⑦報酬與超額先四捨五入到 4 位小數（%）再做統計，讓 `events.csv` 可重算出相同數字。
- **假設、待實跑確認**：`TaiwanStockPriceAdj`／`TaiwanStockPrice` 有 `date`／`open`／`close` 欄；`TaiwanStockTotalReturnIndex` 以 `data_id=TAIEX` 查、值在 `price` 欄（退而試 `close`）。
  欄位不符時該檔零筆可用價格 → 列入 `fetch_failed.price`，超過一成中止；2330 兩個價格資料集都不可用＝無交易日曆、直接中止；報酬指數不可用只標 `taiex_available: false`。
- 待辦：push 後手動觸發 workflow 實跑（§7.4 第 5 條）、獨立驗收重算（第 6 條）、報告 `docs/revenue-backtest.md`（第 7 條）。

## 2026-10-23 盤後輪動雷達「相對強度領先（領先象限）」：使用者追認現名（裁定 A2′-b）

`rrgd` tab 領先象限候補清單的標籤「相對強度領先（領先象限）」（`index.html` grep `sec("相對強度領先（領先象限）"`，
2026-08-30 由「動能領先」更名，見該日條目）經使用者 2026-10-23 追認、維持現名。依據：排序鍵為 RS-Ratio 遞減
（`rrgdPersistList(..., RRGD_SORT_RATIO)`），名稱與排序一致。**本條只登錄裁定，程式一行未改**。
屬家族鐵律 8 的範圍說明：此清單為純描述性狀態排序、不構成買賣訊號；2026-08-30 條目與 README 輪動雷達段
已記載回測旁證（taiwan-flow-live-v2 `backtest/report_chain_overlap.md` §2.5／§5.3，0/12 顯著、屬方向線索），
**沒有回測證明依此清單操作有超額**，畫面文案維持描述語氣。
同日盤中版（taiwan-flow-live-v2 輪動雷達側欄）的同型頁籤由「動能領先」改為「領先象限（依位移）」，
因那邊排序鍵是 30 分淨位移；兩站排序鍵不同，名稱刻意不同。

## 2026-10-25 選股二追蹤名單：標示 screen.json 未更新

`docs/pick2-score.md` §7.3a 原記「diag 與 screen 的資料日未互檢……建置不擋也不標示」。`build_pick2.py` 改在 `track.json` 加
`inputs`（`diag_date`／`diag_generated_at`／`screen_generated_at`／`screen_stale`）：`screen.generated_at` 早於 `diag.generated_at`
＝本次 screen 步驟沒寫檔 → `screen_stale=true`、log `::warning::`；時刻不可解析＝`null`。前端追蹤名單區塊在 true／null 時顯示一行說明
（`pk2InputsNote`）。**只標示、不擋建置、不改分數與選入**（測試以同輸入、只差 screen 時刻斷言 daily 與 track 其餘欄位逐位相同）。
判定刻意不用 `screen.date`：它是 screen 建置日（`taipei_today()`），深夜那班本來就比 `diag.date` 晚一天，拿來比會天天誤報
（2026-10-16～24 共 12 版實查：screen `px` 與 diag `c` 93 檔全數相同，`screen_stale` 皆 false）。
Worker 只讀 `schema`／`date`／`tracking`／`new_today`，新增鍵不影響推播。

## 2026-10-23 選股二：追蹤表「刪除」鈕改名「停止追蹤」

使用者要求。原本追蹤表每列的「刪除」與下方名單的「刪除勾選」（只存本機）同名，使用者實際按錯過一次。
追蹤相關文案一併改：按鈕、confirm、送出訊息、待生效標示（「待停止追蹤」）、已刪除列（「已停止追蹤 N 檔」）、PAT 說明、tab 說明與 `PK2_TRACK_NOTE`。
**行為與資料契約不變**：`data-pk2t="del"`、`user.json` 的 `act:"del"`、`track.json` 的 `deleted` 鍵名都不動；名單的「刪除勾選」不動。

## 2026-10-19 選股二「追蹤名單」（使用者裁定：無回測、先上線）

使用者 2026-10-19 裁定：自動選入＝台股單日多空總分 ≥80 且有值項 ≥9（不加易經）、**無自動移出**、可手動加入／刪除並寫回 repo、
被刪除的股不再自動選回；無回測依據，依家族鐵律 8 先上線（畫面標「AI 研判，未經回測，非保證」、登錄 `docs/pick2-score.md` §7、
列入事後驗證：追蹤紀錄 vs 候選池等權）。LINE 由 taiwan-flow-live-v2 Worker 另案發。
- 後端 `src/build_pick2.py`（新）：`pk2Score` 的 Python 移植（逐位相同，node 對跑 parity）→ `data/pick2/daily/<date>.json`（候選池台股收盤／分數／有值項）
  ＋`data/pick2/track.json`（`tracking`／`new_today`／`deleted`，含 `ret`／`pool_ret`／`mdd`／`days`）。universe 讀 taiwan-backtest raw main，
  讀不到、`user.json` 壞檔等一律不寫檔、exit 非 0；同 date 重跑冪等。`diag.yml` 在 screen 之後新增 `Build pick2 track`（`continue-on-error`），
  commit 範圍加 `data/pick2`。
- 前端「選股二」：新增「追蹤名單」區塊（切到本 tab 才讀 `data/pick2/track.json`／`user.json`，首屏不變、CSP 未改）；台股代號下「加入追蹤」鈕、
  追蹤表「刪除」鈕（confirm），以記憶體 PAT 對 Contents API 追加寫 `data/pick2/user.json`（帶 sha、409／422 重試 3 次、repo 上壞檔拒寫），
  寫入成功先標「待生效」。新寫 `pk2UserWrite`，三站同步碼 `ghSaveAnalysis`／`callClaude` 未改。
- 初始資料：以 2026-10-19 diag／screen 與 taiwan-backtest `origin/main` 的 universe（93 檔台股）建置，自動選入 5 檔
  （8016 矽創 86.1、1476 儒鴻／3293 鈊象／6414 樺漢 83.3、2603 長榮 80.6，皆 12 項有值）。
- 測試：`tests/test_pick2_build.py`（新，14 項：parity、門檻邊界 79.9／80 與 n 8／9、刪除不選回、手動加入、冪等、報酬／回撤手算、失敗不寫檔）；
  `tests/test_pick2.mjs` 31→39 項（user.json 合併、待生效判斷、寫入流程 stub fetch、靜態守門）。

## 2026-10-18 選股二「多空總分」排序＋股市易經總分（使用者裁定：無回測、可先上線）

使用者 2026-10-18 裁定：「選股二」要有排序；此分數**無回測依據**，依家族鐵律 8 經明確裁定先上線，條件＝畫面標
「AI 研判，未經回測，非保證」、裁定登錄文件、列入事後驗證。規格正本 `docs/pick2-score.md`（與 `index.html` `PK2_SCORE_SPEC`
逐列一致，測試比對）。
- 12 項（趨勢 4 項 w1；外資5日／投信5日／土洋同買／融資5日%／大戶週變化 w2；營收年增 w1、目標價空間 w2（四級含 +0.5）、
  買進＋加碼佔比 w1）；缺值不計分也不計入分母，值存在得 0 分仍計入；`score＝50＋50×Σ(w·s)÷Σw`、一位小數、全缺 null。
  純函式 `pk2Score`／`pk2ScoreItem`／`pk2BuyRatio`／`pk2ScoreTip`／`pk2ScoreCmp` 在 `pick2-pure` 區段。
- 表格新增欄群組「排序分數」：多空總分（tooltip 列各項得分）＋易經短線／波段／中期。**預設依多空總分高→低、同分依代號、
  null 最後**（`tbl` opts `sortI:1, sortD:-1, tie`），點表頭仍可改排。總分欄中性色、不新增紅綠判級色。
- 易經：`PK2_ICH_URL＝../taiwan-stock-iching/data/web/latest.json`（同源、CSP 未改、約 1.4MB，**只在切到本 tab 才抓**，
  去重／失敗記錄比照 universe），取 `stocks[code].short|swing|mid.bs`，頁頂加「股市易經 資料日」；附固定說明句（驗證段結論）。
  **本站因此是 taiwan-stock-iching `data/web/latest.json` 的前端消費者**（`stocks[].short|swing|mid.bs`／`date` 改名或改語意＝跨站變更）。
- **美股不計總分**（同日追加裁定）：美股只有 MA60（above60）與 20日漲幅兩項有值，照算會以 0／50／100 排到台股前面，
  改為 `pk2Score` 對 `m==="US"` 一律回 `score:null`，顯示「—」、tooltip「美股不計總分（資料項不足）」、排在最後（台股在前、美股在後依代號）。
- 事後驗證計畫見 `docs/pick2-score.md` §5（本批不實作）。測試 `tests/test_pick2.mjs` 17→31 項。

## 2026-10-18 移除舊金鑰搬移提示卡（四站同批）

搬移期 `CRED_MIGRATE_UNTIL="2026-10-15"`（台北）已過：四站（postmkt／taiwan-flow-live-v2／taiwan-stock-news／
taiwan-flows）拿掉頁頂提示卡 `#credMigrate`、「刪除本機舊副本」按鈕與 handler，連同 `CRED_MIGRATE_UNTIL` 常數與
日期比較一併移除。`credInit()` 現在載入頁面即**無條件**刪除四把舊 localStorage key `anthropic_key`／`gh_token`／
`fm_token`／`tf_gh_token`（各包 try/catch），其他 key 不動；憑證表單、`CRED`、sessionStorage `cred_tab_*` 行為不變，
`check_sync.py` PASS。見 CLAUDE.md 約定 6 D7。

## 2026-10-14 新增第 18 個 tab「選股二」（`pick2`）

排在「選股」之後。名單＝taiwan-backtest aisc 候選池（`../taiwan-backtest/aisc/universe.json`，現行 117 檔＝台股 93＋美股 24），
欄位取 aisc 每日表 `../taiwan-backtest/output/aisc/daily/latest.csv` 與本站既有 diag.json／screen.json（同源相對路徑、CSP 未改、
只在切到本 tab 才抓，首屏請求清單 Playwright 對跑改動前後相同）。可勾選刪除、新增（代號白名單）、還原預設；增刪只存
localStorage `pm_pick2`（相對預設名單的差異），不進任何網路請求／URL／hash。純描述、無判級無排序建議；頁頂列各來源資料日。
測試 `tests/test_pick2.mjs`（17 項）＋`tests/test_pick2.py`；`tests/test_frontend_moved.py` 的 tab 數 17→18。
**本站成為 taiwan-backtest 兩檔的前端消費者**（改路徑或欄名＝跨站變更）；線上需 taiwan-backtest 那邊的 `latest.csv` 已 push 到 main 才有資料，
否則該來源顯示「讀取失敗」、相關欄「—」。

## 2026-10-11 postmkt.json 整檔載入失敗不再「永久沒數值」

使用者回報（桌機 Chrome）：各盤後 tab 顯示「尚無盤後資料（data/postmkt.json 未產生或載入失敗）」，
主動ETF／選股／大盤餘額有數值，重新整理即恢復。成因（重放驗證）：檔頭 4KB（`ensurePmHead`）成功、
整檔（`ensurePm`）失敗時，頂列照常顯示資料日與狀態，而 `state.pmErr` 一失敗就 sticky、整個分頁期間不再重試。
修法：①整檔失敗後背景退避自動重試 3 次（3／10／30 秒），期間顯示中性「載入中…（自動重試中）」；
②重試用盡後使用者切 tab／再點同 tab／外部改網址會重開一輪；③頂列狀態後附灰字「（完整資料載入失敗，重試中）」
／「（完整資料載入失敗，可重新整理）」，`pmStatus()` 判級未改；④檔頭 Range 請求改 `cache:"no-store"`。
**整檔請求為何失敗未查明**（④是預防，不是已證實的根因）。細節見 README「postmkt.json 整檔失敗的重試」，
測試 `tests/test_pm_retry.py`。

## 2026-10-01 前端金鑰改存瀏覽器密碼管理器（四站＋入口站同批）

Anthropic key／GitHub PAT／FinMind token 不再明文存 localStorage：每種憑證一個 `<form data-cred>`
（readonly username 固定帳號名＋`current-password` 密碼欄），按「載入」才讀值、先打免費唯讀驗證
（FinMind 除外，理由見 CLAUDE.md 約定 6），值只在本分頁記憶體 `CRED`；可選「只在本分頁記住」（sessionStorage）。
舊 key 只用於提示卡與刪除，2026-10-15（台北）後載入即刪。`ghSaveAnalysis`／`callClaude` 位元組不變
（`check_sync.py` PASS）、CSP 未改。**密碼管理器實機行為（儲存提示、自動填入、多筆不互蓋）未驗證**，
待使用者手機實測。規格與決策見 CLAUDE.md 約定 6。

## 2026-09-14 `build_daytrading()` 代號為 None 的當機路徑

`c = r.get("stock_id", "")` 的預設值**只在 key 不存在時生效**，上游給顯式 `None` 時
照樣回 `None`，於是 `codes = sorted({x["c"] for x in by_amount})` 在 None 與任一 str
相比時拋 `TypeError: '<' not supported between instances of 'str' and 'NoneType'`；
該行排在 `if date and codes:` **之前**，`date=""` 也擋不住、無條件執行。與 2026-09-13
`build_lending` 次鍵那條同型。修法：`c = r.get("stock_id") or ""`。

**修正範圍的兩點精確性**（實跑確認，不是推論）：①**單列 None 不會炸**——集合只剩一個
元素時 `sorted` 不做比較，要 None 與至少一個一般代號並存才觸發；②**「缺 key」那形本來
就不會炸**，預設值對它有效，會炸的只有顯式 `None`。

**正常資料回歸檢查——⚠ 這是回歸檢查，不是鑑別檢查，對本次改動的鑑別力是 0**
（實證：把修法故意改壞成 `c = r.get("stock_id") or "__WRONG__"`，同一量法輸出**與正確版
一字不差**）。原因：母體是 `market_daily` 的 2,753 個真實代號、**全部是非空字串**，而對
非空字串 `d.get(k,"")`／`d.get(k) or ""`／`d.get(k) or "任何值"` 三者恆等——要有鑑別力，
母體必須摻進顯式 `None`，**那正是守門測試在做的事（鑑別力由它提供，不是由這個量法提供）**。
它能證明的只有「正常資料路徑沒被改壞」，這仍有價值，但不可讀成「改動已被驗證」。

量法（臨時腳本不進 repo；**下列參數已實測足以重現**，照抄即得同一個 sha）：
母體＝**`git show e5d925e:data/postmkt.json`**（**必須釘住這個 blob**——`data/postmkt.json`
是受版控但**每個交易日被管線覆寫數次**的檔，2026-09-14 當天就寫了 2 次，照「當前檔案」跑
隔天就重現不出來；釘住後 2,753 列、資料日 `2026-09-14`）的 `market_daily.rows` 每列 index 0（`cols` 為
`["c","chg","f","t"]`），**依原順序**；`rng = random.Random(20260914)`；
**單一迴圈** `for i, c in enumerate(codes)`，每檔依序抽：
`vol = rng.choice([0,0,1,500,1000,250000])`（含 `vol<=0` 被濾的路徑）→
`amt = rng.choice([1e6,5e8,5e8,5e8])`（**Buy 與 Sell 共用這一次抽樣的同一個值**，
大量 `amt` 並列以壓排序穩定性）→ 加一列
`{"stock_id":c,"Volume":vol,"BuyAmount":amt,"SellAmount":amt}`；
**僅當 `i % 7`**（即 `i%7==0` 的檔刻意不給 price 列）再依序抽
`rng.choice([0,10000])`／`rng.choice([None,100.0])`／`rng.choice([None,1.5])` 組成
`{"stock_id":c,"Trading_Volume":…,"close":…,"spread":…,"max":101.0,"min":99.0}`。
以 `e060b49`（改動前）與本 commit 分別跑 `build_daytrading("", dt_rows, price_rows, {})`，
`json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",",":"))`
皆 **4,580 bytes、sha256 `aaef3f4345843c81…`**，逐位相同。

> **這一段被退回兩次，兩次都是同一型錯誤，留著當教訓**：
> ①初版寫「以真實 `by_amount` 50 列反推輸入再對跑，5,207 bytes／sha256 `04d72e25…`」
> ——那個 sha **重現不出來**（bytes 完全重現、sha 不同，最可能是反推在某個等長欄位還原
> 不精確），且該量法近乎恆真、50 列全是倖存者碰不到 `[:TOP_N]` 與 `vol<=0`。
> ②第二版（就是在修①的那次編輯）換成上面的合成量法，卻**在同一項上完全恆真**，
> 文字還寫「量法可重現」——實際上覆驗者照文字跑得到 4,574／4,583，**窮舉 32 種組合**
> 才補上沒寫出來的「Buy／Sell 共用一次抽樣」。**在宣告要修「近乎恆真」的段落裡，
> 端出一個完全恆真的替代品**，這是本批最該記住的一次。
> 現在的寫法：參數補全到可重現，並**明說它是回歸檢查、鑑別力為 0**。

**一個未被測試涵蓋的行為改變（退化資料限定，不是回歸）**：`tv`／`px_map`／`close_map`
都是 `{r.get("stock_id"): …}`（**無預設值**），所以 price_rows 有列缺 `stock_id` 時它們
**自己也會有 `None` 鍵**。`c` 由 `None` 變 `""` 後，那一列改去查 `""` 鍵 → `ratio`／
`chg_pct`／`amp_pct` 會由「有值」變 `null`（`vol` 不受影響，它取自當沖列自己的 `Volume`）。
**雜鍵是什麼值，取決於 price_rows 那列的 `stock_id`**——`tv`／`px_map`／`close_map` 都用
`r.get("stock_id")` 當鍵，**缺 key 時雜鍵是 `None`**，`stock_id` 顯式為 `0`／`False`／`0.0`
時雜鍵就是那個值，**同一個誤配機制照樣成立**（實測：兩種情形 old 的 `ratio`／`chg_pct`／
`amp_pct` 皆有值、new 皆 `null`。**這裡刻意不寫出那些值**——它們取決於 fixture 的輸入數值，
寫出來就又是一個不可重現的數字，而要被支持的宣稱是
「有值 vs `null`」，數字不承載任何重量）。所以下表是**在指定場景下的實測列舉，不是通則**。

**這裡刻意只列實測、不下「任何」「唯一」「只」這種全稱斷言**——前五版每一次都是下一個全稱、
被邊緣案例打破、補一層限定、再露新破口（第五次就是「上述機制**只**對 `None` 成立」，被
「price_rows 那列 `stock_id` 顯式為 `0`」推翻）。**列表會過時，全稱斷言則是直接錯。**

下表場景＝前 50 名代號集合 == `{v}`、**price_rows 有一列缺 `stock_id`**（故雜鍵為 `None`）；
範圍＝JSON 能產生的 falsy 值（`null`／`false`／`0`／`0.0`／`""`／`[]`／`{}`）＋兩個 Python 端才有的
對照（空字串 `str` 子類、`set()`）＋**一列不是「值」而是「`stock_id` 這個 key 不存在」**
（那是本修法的對照基準，以值為索引的列舉本來涵蓋不到它）：

| `stock_id` 的值 | 舊碼 | 新碼 | old vs new |
|---|---|---|---|
| `None` | 跑得過 | 跑得過 | **不同**：`ratio`／`chg_pct`／`amp_pct` 由有值變 `null`（本段主旨的誤配機制） |
| `0`／`False`／`0.0` | 跑得過 | 跑得過 | **不同，但只差 `c` 欄**（`0`→`""`）；`ratio` 等兩邊都是 `null`——本場景雜鍵是 `None`、對不到它們 |
| `""` 與空字串的 `str` 子類 | 跑得過 | 跑得過 | **相同**（`.get(k,"")` 與 `or ""` 對它同值） |
| **缺 `stock_id` 這個 key** | 跑得過 | 跑得過 | **相同**（`c` 皆 `""`）——這是本修法的對照基準：`.get` 的預設值對「缺 key」本來就有效 |
| `[]`／`{}`／`set()` | **`TypeError: unhashable type`**（炸在 `tv.get(c)`） | **不炸**，`c` 為 `""` | **這才是全表最大的差異**（old 崩潰 vs new 正常）。另註：這種值連 `{v}` 這個集合都寫不出來，所以上面那個「場景」在文字上也只是示意 |

**而且「差異看得見」還要那列進得了前 50**：一個 `None` 代號排在第 51 名時，舊碼**照樣走過**
`tv.get(None)` 那條分歧路徑、不炸，只是被 `[:TOP_N]` 截掉，old／new 輸出仍逐位相同。
而那個「有值」本身是拿缺代號的當沖列去對缺代號的價格列、
**純屬 `None` 當字典鍵的誤配**。換成 `null` 是變誠實。新測試傳 `price_rows=[]`，
**這條路徑零覆蓋**，記在此處備查。

守門測試 `test_daytrading_sort_tolerates_none_code`（綁確切期望序列，fixture 有 3 個相異
代號故確實走到比較；拿掉修正該測試轉紅，已實跑 mutation 驗證）。

## 2026-09-13 收尾批：`build_lending` 排序決定性、兩個資料日的定位、三條待辦結案

使用者裁決在先，本批照做：①頂列 `pmStatus` 維持用 `pm.date`、**不改程式**，只補文件；
②`MYCHG_STALE_LAG` **不標「無回測依據」**，只寫清楚它為何不落在 CANON 第 8 條的射程內；
③`build_lending` 的排序**要修**（加次鍵）；④`LIVE_TTL` 不在本 repo，略過。

### 唯一的程式變更：`build_lending()` 排序加次鍵 `c`（代號）

`rows_out.sort(key=lambda x: -(x["sys_bal"] + x["otc_bal"]))` 原為**單鍵**，而同函式的
`codes = set(...)` 是集合、迭代序隨 `PYTHONHASHSEED` 每個行程都不同 → **同分列的相對位置
每次建置都重洗**。這不是理論風險，是已落地的實況（本批以 repo 內既有產物實測）：

- `data/postmkt.json`（`generated_at` `2026-09-12T01:20:49+08:00`）`lending.rows` **2,233 列**，
  其中 `sys_bal+otc_bal` 同為 0 者 **164 列**；連同其餘並列值，共 **836 列（37.4%）**落在有並列的鍵上。
- 資料日同為 `2026-09-11`、**成員集合完全相同**的兩個版本（`4b0476e` 與 `068d960`），
  2,233 個位置中有 **552 個**的代號不同——整片與資料無關的位移。

改成 `key=lambda x: (-(x["sys_bal"] + x["otc_bal"]), x["c"])`。**代號欄名實查是 `c`**（不是猜的）。

**一次性重排的量級（實測，2026-09-13 驗收者量測後更正——原寫「⚠ 一次性大 diff」是把量級放大了）**：

- **前提：`data/postmkt.json` 是單行 JSON**（`build_postmkt.py` 的 `json.dumps(..., separators=(",",":"))`，
  `wc -l` ＝ 0），所以**文字層面的 git diff 每次 data commit 本來就是整行變更**——
  無論有沒有這次修改都一樣。「diff 變大／變小」在文字層面根本不成立，能談的只有 packfile。
- **packfile 實測**：單版 base **約 306,103 B**；「同資料重跑、舊碼（單鍵）」增量 **≈4,375 B**；
  「一次性重排」增量 **≈3,794 B**（2,233 個位置中 **536 個**代號不同＝24.0%）。
- 也就是說，這次修改的帳是 **一次性約 3.8KB ＋ 此後每次重跑省下約 4.4KB 的噪音**，
  **不是「很大的 diff」**。方向正確、值得修，但量級要照實說。
- **不會**額外得到「重跑產物逐位元組相同因此不 commit」的好處：`generated_at` 每次都變。

下一班 `build.yml` 的產出會帶上述一次性重排，之後才穩定下來；這是預期行為，不要誤判成資料壞掉。

**已知行為改變：異常日的並列順序會從「隨機」變成「代號升冪」**（不改程式，記為已知）。
像 `44ef7e7` 那種「TWSE 借券整批抓空、全表 `sys_bal+otc_bal` 並列 0」的日子，主鍵整欄並列，
次鍵 `c` 就成為唯一決定順序的鍵。兩個消費端受影響的程度**不同，不可混講**：
`build_summary.py` 的 `lr[:25]`（與 `index.html` `insightGatherContext()` 的 `lr.slice(0,25)`，
同口徑、同為送進 LLM 的摘要素材）取到的會從**隨機 25 檔**變成**代號最小的 25 檔**；
而**前端「融借券」tab 的整合排行渲染整張表、沒有任何截斷**——`index.html` 是
`tbl([...], allRows)` 且 `allRows = l.rows`，`tbl()` 只在列數超過 `VIRTUAL_THRESHOLD`
時做**虛擬捲動**（只決定當下畫幾列 DOM，不丟任何列），所以**整張 2,233 列的順序
都變成代號升冪**，影響面反而比原本記的更大。
（**2026-09-13 更正**：原寫「前端排行榜前 50／50 檔」是虛構的截斷——`index.html` 實查
`grep -n 'slice(0,50)\|TOP_N' index.html` **零命中**；`TOP_N = 50` 只存在於
`build_postmkt.py`，且**不套用在 `lending.rows`**——`build_lending()` 回傳完整 `rows_out`，
TOP_N 用於別的函式產的榜：`build_margin()` 的融資增加／減少／使用率（排序鍵 `chg = bal - prev`
＝**融資餘額異動**，**不是漲跌幅**）、`build_short_balance()` 的 `margin_short`／`sbl`、
`build_daytrading()` 的當沖金額榜。（**二次更正**：上一版寫成「漲跌幅／使用率／當沖」且
全掛在 `build_short_balance()` 名下，兩點都錯，覆驗抓到——修事實錯誤的 commit 自己又寫錯一次。）
2,233 為 `data/postmkt.json` 的 `lending.rows` 實測列數，資料日 2026-09-11。）
這些順序都沒有意義（資料本來就壞了），但**確定性版本在畫面上更像真的、
反而可能掩蓋異常**——隨機順序至少每次重跑都不一樣，看久了還看得出不對勁。
權衡後仍選確定性（可重現 > 靠抖動示警），異常日的示警責任本來就在
`sys_available`／`otc_available` 兩個旗標與管線警告，不該由排序抖動兼任。

**已知行為改變之二：借券 tab「個股查詢」的前 20 會變**（2026-09-13 第三版才數對，見下方更正史）

`index.html` `lendSearchAreaHtml()` 對 `allRows`（＝`d.lending.rows`）`filter` 保序後 `.slice(0,20)`，
是**使用者看得到的畫面**。**變化的方向是「由不確定變確定」，不是「從一個正確答案變成另一個」**：
全表 2,233 列中相鄰同鍵位置 568 個、836 列（37.4%）落在並列鍵上，而舊行為的前 20
**本來就取決於 `codes = set(...)` 的走訪序**，該走訪序由 `PYTHONHASHSEED` 決定、CI 未釘死
（`grep -rn PYTHONHASHSEED .github/` 零命中），**每個行程都不同**（實測 15 個 seed 得 15 個相異序）。

量法（不依賴任何一版舊輸出當基準）：候選查詢＝**代號與名稱各自**取 1~2 字子字串、
**轉小寫**後聯集（＝畫面 `q.toLowerCase()` 對 `c/n.toLowerCase()` 的比對口徑）共 **4,469** 個；
以真實 `PYTHONHASHSEED` 走訪序產生多個舊序對跑 —— **排列會變的 86 個、成員會變的 9 個**，
清單穩定：`+`／`利`／`台新`／`宏`／`年`／`建`／`復華`／`業`／`訊`。新行為下這些全部變成確定的。
**86／9 這個飽和值本身穩健**——覆驗者以 **120 個獨立隨機 seed** 量得 86／9、9 名清單相同（**這一項是
覆驗者的量測，我方未重跑該規模**；我方自己驗過的是下面三組小樣本）。
**但「要幾個樣本才收斂」完全不是性質，連 10 個樣本都不保證**：seeds 0–7（8 個）即到 86／9；
seeds 100–107（8 個）只到 85／8、要第 10 個才到；**seeds 7000–7009（10 個）只到 84／8**
——清單少一個「年」（此三組皆我方實測）。
**不要為「幾個樣本才夠」訂任何數字。**
（**兩次同型更正**：①初版寫「5 個樣本量到 85、8 個以上飽和於 86」；②改寫後又寫成「三組互不相干的
seed 各取 ≥10 個樣本皆收斂」——**後者是假的**，seeds 7000–7009 就是反例，而那句正是在修①的同一次
編輯裡寫下的。同批另刪掉一句「隨機 8-seed 子集約 26% 到不了 86」：那個數字**我方從未量過、是轉述**，
且照字面「隨機 8-seed」重做會得到約 32~34%（覆驗者量），26% 的真正母體是「上述兩組各 10 個 seed
內部窮舉 C(10,8)」——**母體沒寫出來的百分比等於不可重現**。這整串正是本批一直在修的
「數字比量到的更普適」，連修它的過程都又犯了兩次。）

> **更正史（這一條本身被數錯兩次，記著當教訓）**：v1（`53c5ac0`）寫「`lr[:25]` 與**前端排行榜的
> `TOP_N`**」——後者是虛構的，`grep -c TOP_N index.html` ＝ 0。v2（`fabd247`）改成「**恰有兩處**，
> 都是取前 25」——漏掉這一處。v3（`9d7c9b4`）數對了三處，但**候選查詢數 5,870 與它自己寫的定義
> 不符**（那個數字是把代號與名稱**串接後**再切、且未轉小寫得到的，會產生 `0台` 這種兩邊都不存在
> 的跨界字串，其中 1,387 個一列都比不中），現已改為 4,469。
> 另有一處主對話自己的誤判要記：v3 曾以「例子取決於拿哪一版舊序當基準」為由否定覆驗者舉的
> 「宏／復華／訊／年」——**那是錯的**，這四個全都在上面那 9 個穩定清單裡，任兩個相異輸入序之間
> 成員都會變。當時的隨機洗牌模型沒撞到，卻被當成對方的錯。**模型沒量到 ≠ 對方講錯。**

**先講清楚分類**：下面用「切片」限定，是為了分類、**不是說只有切片會受列序影響**。融借券整合排行
主表 `tbl([...], allRows)` 沒有預設排序（`sort:{i:null}`），**畫面預設列序就是 JSON 列序、
2,233 列一列都不截斷**（`rows.length > VIRTUAL_THRESHOLD`＝200 會走虛擬捲動，那只決定當下畫幾列
DOM、**不丟任何列**——所以不可說成「2,233 列全渲染」）。那才是最大的順序消費端，已記在上方
「已知行為改變」那段。

**逐項確認過、不受影響的東西**（讀過程式碼，不是「應該不影響」）：

- **三處衍生欄公式**：`index.html` 的 `augmentLending()`（`for (const r of rows)`）與
  `build_summary.py` 的 `_augment_lending()`（`for r in rows`）都是**逐列就地計算**，
  只讀該列自己的欄位、不讀前後列、不用索引 → 與列序無關。
- **另外兩處消費列序的切片，輸出不變**：①`build_summary.py` 的 `lr[:25]`、
  ②`index.html` `insightGatherContext()` 的 `lr.slice(0,25)`。兩處都取前 25，而實測
  `data/postmkt.json` 排序鍵 `k[i] == k[i+1]` 在前 25 內零命中（前 50、前 100 內也是零），
  且**切點本身無跨界並列**（`k[24] != k[25]`、`k[19] != k[20]`——這才是「成員不變」真正依賴的條件，
  第一個相鄰並列出現在 index 133）。
  （**措辭更正**：②原寫「畫面標籤」是錯的——`insightGatherContext()` 產的是**送 LLM 的 prompt
  文字**，`dlabel(...)` 是 prompt 段落標題，全檔追 `g.text` 的去向沒有任何渲染到畫面的路徑。）
- **`c` 在 `lending.rows` 內實測唯一**（2,233 列、2,233 個相異 `c`、無 `None`），所以
  `find`／first-wins／last-wins 那幾類消費端（`stkFindC`／`buildBkNm`／`stockCodeSet`／
  `build_diag.py` 的 `pm_map`）與走訪序無關。
  （**2026-09-13 三次更正**：本條原寫「與前端排行榜的 `TOP_N`」——那是同一個虛構物的最後一份
  殘留，與本則上方「`grep -n 'slice(0,50)\|TOP_N' index.html` 零命中」那句**直接打架**。
  `grep -c TOP_N index.html` ＝ 0；更根本的是 `margin`／`lending`／`short_balance`／`daytrading`
  四支 builder 在 `main()` 裡是**平行呼叫、各吃各的上游列表**，沒有任何一支收到 `rows_out`，
  所以 TOP_N 在**結構上**就不可能消費 `lending.rows` 的列序。連帶把切點由 50 改回真正相關的
  25——原本的「前 50」正是從那個不存在的 TOP_N 推來的。）
- **既有測試沒有綁順序**：`tests/test_postmkt_build.py` 的 lending 三支測試都用單列 fixture
  取 `["rows"][0]`，`tests/test_summary_gates.py` 的 `_augment_lending` 四支是純函式對照，
  兩者都與多列排序無關。

### 新測試三組（各做過突變測試，證明會紅）

| 測試 | 守什麼 | 突變 → 結果 |
|---|---|---|
| `test_lending_row_order_is_stable_across_hash_seeds` | 三個 `PYTHONHASHSEED`（0／1／12345）各開一個子行程跑 `build_lending`，列序必須**逐字相同**，且等於確定性期望值（主鍵降冪＋同分段代號升冪） | 拿掉次鍵 → **紅**（`At index 12 diff: '8629' != '8543'`） |
| `test_main_never_passes_mismatched_inst_date_to_market_daily`（3 個情境） | 釘住「`build_market_daily` 的 `inst_date != date` 守門從 `main()` 呼叫恆假」這個**前提**——攔截該函式記錄實際參數，斷言 `date == inst_date` 或 `inst_date` 為空 | ①`md_date = d_inst or lend_date` → `lend_date`：**紅**；②把 `inst_date` 引數由 `d_inst` 改成 `d_dt`：**紅**（這一個**既有測試抓不到**，證明本測試不是冗餘） |
| `test_main_extra_price_query_when_all_three_dates_differ` | `main()` 選價格的 `else` 分支（`d_inst`／`d_dt`／`lend_date` 三者互異 → 額外查一次 `TaiwanStockPrice`），原本**零覆蓋** | `else` 改成沿用 `r_price` → **紅** |
| `test_build_lending_sort_tolerates_none_code` | 次鍵**引進的新當機路徑**：`margin_by_c`／`short_by_c` 以 `r.get("stock_id")` 建鍵且無預設值 → `codes` 可能混進 `None`，主鍵並列時 `str` vs `None` 會拋 `TypeError`（單鍵版不會炸）。修法 `x["c"] or ""`，本測試斷言不拋例外、列數正確、並列段仍為確定性順序 | 拿掉 `or ""` → **紅**（`TypeError: '<' not supported between instances of 'str' and 'NoneType'`；1 failed / 125 passed，還原後 126 passed） |
| `test_pm_cutoff_does_not_bind_after_midnight`（`tests/test_summary_batch.py`） | `batch_deadline` 的**跨午夜**路徑：`now` 在台北 00:xx 時牌鐘（同日 23:00）不綁、回落 180 分上界；原本只有註解描述、零測試 | 把清晨的牌鐘當成「昨天那個 23:00」→ **紅**（回 0＝整包跳過 batch） |

**`PM_BATCH_CUTOFF_HM` 的值與 `batch_deadline` 的算式一個字都沒動**，新測試只是把既有行為釘住。

### 文件與註解（無行為變更）

1. **兩個資料日的定位**（裁決 1，純文件）：`CLAUDE.md` 持股異動節與 `README.md` 第五軸都補上
   「頂列與區塊是**不同的軸**、刻意不統一」的理由——頂列答「這份檔整體走到哪一天」，
   區塊答「這張表是哪一天」；要頂列跟隨單一區塊就得從 14 個 tab 挑一個當代表，
   會讓**其餘 13 個 tab 的頂列變得不準**。正解是每段自帶自己的資料日＋不同時明講。
2. **`pm.date` 的定義修正**：原寫「各段 date 取 max」是**過寬**的——實為
   **七支 FinMind dataset**（margin／lend／short／dt／block／inst／hold）取 max，
   **不含兩支 TWSE 零股日** `d_oddi`／`d_odda`。改了 `CLAUDE.md` 與
   `docs/date-semantics.md`（後者的 `date` 列與 `market_daily.date` 列各一處）。
3. **`README.md` 架構節的 `market_daily.date` ＝ `lending.date` 是舊事實**（2026-09-09 脫鉤那批
   漏改這一句）→ 改成「＝法人日 `d_inst`，取不到才退回 `lend_date`」。這條**不在本批驗收條件內**，
   是改文件時撞見的直接矛盾，順手修掉並記在這裡。
4. **`MYCHG_STALE_LAG` 的註解重寫**（裁決 2）：**拿掉「無回測依據」標記**，改寫清楚它為何不適用
   CANON 第 8 條——它不參與排序／篩選／達標判定／分級，只決定「要不要多出一段資料偏舊的說明」，
   改它**畫面上列出的股票與數字一個都不會變**，屬同條後半的「純描述性顯示」。
   同時點明它與 `±100 張`／`±3%` **性質不同、刻意不同標**（那兩個會決定哪幾檔出現在使用者眼前
   ＝影響候選排序，所以三處畫面文案都帶「無回測依據，不是買賣訊號」；本常數不進畫面文案）。
   也誠實寫明「2」這個值**本身沒有量測依據，是餘裕的選擇**。
5. **`index.html` 兩個自我指涉計數改正**（結案「待下批同步」前兩條）：
   `grep -o 'location.hash = ' index.html | wc -l` ＝ **3**（上方例外說明 1、計數說明本行 1、
   實作賦值 1）——**「全站唯一的『賦值』是它」為真、「唯一命中」為假**；
   `grep -o data-mychg index.html | wc -l` ＝ **5**（舊寫 4，少算的正是宣稱句自己）。
   **兩個數字都在改完之後重數過**，並把「怎麼數的」寫進註解：固定用 `grep -o …|wc -l`（出現次數），
   `grep -c`（行數）在這兩個字串上**恰好也是 3 與 5**，因為沒有任何一行出現兩次——**巧合相等、
   不可互相取代**。計數範圍僅限 `index.html`。
6. **六軸序號對齊**（結案第三條）：`index.html` 的 ③④ 以 **README 的軸序**為準對調
   （③＝`chg`／`f`／`t` 三欄全 `null`、④＝整表殘缺），三方的**集合**與**序號**現已一致。
   **六軸的規範內容一字未改**，只動序號與兩段的先後。`CLAUDE.md` 裡引用舊編號的那句歷史敘述
   （「與 `index.html` ③ 直接相反」）同批標明「當時編號 ③、重編號後為 ④」，免得日後對不上。
   **2026-09-13 補完**：首版只對齊了 ①–⑥ 列舉區塊，同檔另有**四行**引用舊軸號且明文寫「README 第N軸」
   （`index.html` 的整表健康度兩處寫「第三軸」應為**第四軸**、三欄全 `null` 兩處寫「第四軸」應為**第三軸**），
   於是變成同檔自我矛盾。四處已改正，判準＝`grep -n '第三軸\|第四軸' index.html` 每一處都與 README 軸序一致。
   純註解變更。
7. **`README.md` 第五軸的 `build_postmkt.py` 行號**由 `:768-769`／`:765-766` 更新為
   `:777-778`／`:774-775`——本批在 `build_lending()` 排序上方加了 9 行說明註解，把 `main()`
   整段往下推。同時補一句「行號會漂、宣告式不會」並給出可 grep 的宣告式錨點。

### 沒做／不確定（誠實列出）

- **本批未經 fresh-context subagent 驗收**（CANON 第 3 條要求由主對話另行派工）。
- **`data/postmkt.json` 沒有重跑**（需要 `FINMIND_TOKEN` 與網路）。**但一次性重排的規模已由
  驗收者離線實測**（拿既有產物重排後量 packfile，見上方「一次性重排的量級」：536/2,233＝24.0%、
  pack 增量 ≈3,794 B），不再是推估。真正沒驗到的是「下一班線上產出確實如此」。
  排序修正本身由離線三 seed 測試守著。
- 前端只跑了 `node --check`（語法），**沒有**做 14 tab 逐一點擊的 console 檢查——
  本批對 `index.html` 的改動實查（`git diff -U0 | grep -v '^[+-]//'`）只有**一行非註解**：
  `const MYCHG_STALE_LAG = 2;` 的**行尾註解被移到上方**、常數值與語句本身逐字不變，
  其餘全是 `//` 註解行。但「沒實際開過瀏覽器」這件事要說清楚。

## 2026-09-09（同日修正之六）`market_daily` 基準日與 `lend_date` 脫鉤：修「每晚 f/t 整欄 null」

**線上實證的缺陷，不是推測。** raw main 的 `data/postmkt.json`（`generated_at`
`2026-09-09T20:55:42+08:00` 那版）實打結果：

- `date_mismatch` ＝ 融資／借券成交／三大法人／當沖 **四項全為 `2026-09-09`**
  → 代表基準 `lend_date` 不是 09-09，而是 `d_short`（`TaiwanDailyShortSaleBalances`）的 **09-08**
- `market_daily.date` ＝ `2026-09-08`、`rows` **2,757 檔**
- **`f` 非 null 0 檔、`t` 非 null 0 檔**（`chg` 非 null 2,711 檔）

### 根因

`main()` 原本把 `market_daily` 的基準日綁在 `lend_date`（＝`d_short or latest`），純粹是為了
重用已在手的 `r_price_lend`。但短賣餘額是全批**最慢**的一支，晚場 20:5x 那班常落後一天，於是
`build_market_daily()` 的「法人資料日 ≠ 基準日」守門**必然觸發**、`inst_by_c` 被清空、f/t 整欄
寫 null。使用者從約 21:00 到隔日 01:xx 那班短賣餘額補上前，「持股異動」整晚都顯示「當日法人
資料未到」——**功能不是壞掉，是每天有好幾個小時是廢的**。

### 改法

`md_date = d_inst or lend_date`（`build_postmkt.py` grep `md_date = d_inst or lend_date`），
價格沿用**同一天、已在手**的那份：`md_date == d_dt`（常態，法人與當沖都約 21:00 更新）→ 重用
`r_price`；`md_date == lend_date` → 重用 `r_price_lend`；三者都不同才多打一次全市場
`TaiwanStockPrice`（實務上不該發生）；`d_inst` 為空 → 退回 `lend_date`＋`r_price_lend`＝舊行為。

**刻意不動的東西**：`build_lending()` 與 `out["lending"]` **逐字未變**（借券 tab 照舊以
`lend_date` 為基準，三處衍生欄公式約定不變；`git diff -U0` 的 hunk 與該函式行範圍零重疊）；
`date_mismatch` 的組成與語意不動（那是借券 tab 的徽章）；`out["date"]` 仍是 `latest`；
`build_market_daily()` 的宇宙過濾、null 語意、示警分支不動。
**`inst_date != date` 守門保留，但地位要說清楚**——**從 `main()` 呼叫時它已是恆假的死碼**：
`date`（＝`md_date`）與 `inst_date` 都由 `d_inst` 決定，`d_inst` 為真則兩者相等、條件不成立；
`d_inst` 為假（退回分支）則 `inst_date` 為空、條件第一項就短路，兩路窮盡。退回分支之所以安全，
是因為 `r_inst` 同時為空、`inst_by_c` 自然是 `{}`，**與這道守門無關**。保留的理由是
`build_market_daily()` 作為獨立函式仍可能被其他呼叫端／未來重構以不同的 `date`／`inst_date`
組合呼叫（現行單元測試 `test_market_daily_inst_date_mismatch_blanks_f_t` 就是這樣直接呼叫它的），
屆時仍需寧缺勿混；拿掉等於把「寧缺勿混」拆了。README「前端消費 `market_daily` 的必要條件」**六軸的規範一字未改**（2026-09-10 更正措辭：
原寫「六軸一字未改」，但同批確實改過第五軸的**出處敘述**——見下方「README 兩處出處敘述同步更正」——
未改的是**規範**，不是那一節的每個字；README 自己寫的就是「本軸的**規範**一字不改」，兩份說法現已一致）：
六軸講的是前端不可說錯的話，脫鉤不改變任何一軸（`f`／`t` 仍可能為 null）。

### 驗證

`tests/test_postmkt_build.py` 新增兩支離線測試（免 token 免網路，跑真正的 `main()`）：
`test_output_market_daily_date_follows_inst_not_short_sale` 構造「`d_short` 落後一天、
`d_inst == d_dt` 為今日」，驗 `market_daily.date == d_inst`、`!= lending.date`、f/t 非 null > 0；
`test_output_market_daily_falls_back_to_lend_date_when_no_inst` 構造 `d_inst` 為空，驗退回
`lend_date`。突變測試各自單獨改再還原：`md_date` 改回 `lend_date` → 前者紅；拿掉
`inst_date != date` 守門 → 既有的 `test_market_daily_inst_date_mismatch_blanks_f_t` 紅。
`python -m pytest tests/ -q` 115 passed、`ruff check .` 零違規。

**尚無線上樣本**：本批只有離線重現與程式碼依據，脫鉤後的實際形狀要等下一班 build 產出
`data/postmkt.json` 才驗得到（鐵律 6）。

### README 兩處出處敘述同步更正（同批補上）

`README.md` 第五軸那段與 tab 對照表那列原本都寫「`market_daily.date` ＝
`build_market_daily(lend_date, …)` 傳進去的 `lending.date`（價格／借券資料日）……**系統性差一天**」
——**脫鉤後這兩處的出處敘述已不成立**，已改為「法人日 `d_inst`（價格／法人資料日）」。

**六軸的規範內容一字未改**，第五軸也**沒有**因此變弱：`market_daily.date` 與頂層 `date`
（＝margin／lend／short／dt／block／inst／hold **七支 FinMind dataset 的日期取 max**，
**不含**兩支 TWSE 零股日期 `d_oddi`／`d_odda`——2026-09-10 更正，原寫「所有資料源的最大日」是過寬的，
與同批 README 第五軸的收緊寫法不一致）脫鉤後常態相等，但只要有任何一支資料源比法人更新，兩者就會再度分開，
**相等不是保證**。脫鉤縮小的是發生頻率，不是消滅這個狀態——所以畫面主語仍然不得寫「今天」。
原本的「系統性差一天」實測（線上 `44ef7e7`）改寫成**脫鉤前**的成因證據保留，不刪除。

## 2026-09-10 pm 摘要 batch 期限改走**牌鐘截止點**（台北 23:00）——同日第一版「砍成固定 30 分」已被當晚實測推翻

**起因是一則 LINE 告警**：v2 Worker 的日終健檢（台北 23:50）報「summary-pm(無檔)」。
查下去檔案根本沒缺——`20260909-pm.json` 3/3 頁成功、彙總有產出、三個資料日都是 09-09，
只是**台北 09-10 00:45 才落地**，比健檢晚 55 分鐘。近三天都一樣（00:18／00:23／00:45），
09-01 以前則是 21:07~23:27、都在健檢前。分水嶺在 09-02。

**根因（job log 逐行，run 34356423382）**：

```
13:20:22  齊全閘門（pm）→ 同秒通過      ← 0 秒。資料早就齊了，不是資料問題
13:20:35  batch[摘要] 已提交（3 筆，期限 180 分）
16:20:39  batch[摘要] 超過期限仍未 ended（in_progress）→ cancel 並全數同步回退
16:24:56  摘要完成：3/3 份成功          ← 同步回退只花 4 分 17 秒
16:24:57  batch[彙總] 已提交（1 筆，期限 25 分）
16:45:11  batch[彙總] 完成（1214s）
```

整場 3 小時 25 分，**真正在做事的約 25 分鐘；180 分鐘拿去等一包最後被取消丟掉的 batch**。
被丟掉時狀態是 `in_progress`——不是失敗也不是過期，就是還在排隊。三天的 `via` 欄一致：
摘要三筆全 `sync`、彙總 `batch`。**半價一毛沒省到**（摘要那包全走原價同步），還把產出延後 3 小時。

**對照組（同程式、同三筆）**：am 場 `via` 全是 `batch`、全程 6 分 27 秒。差別只有期限
（am 25 分／pm 180 分）與提交時刻（am UTC 22:5x／pm UTC 13:2x）。**推測** batch 佇列在
UTC 13:2x（美國上午）特別慢——看不到 Anthropic 佇列內部，**未證實**；但「同程式換時段就成功」是實測。

**另一個差點出事的副作用**：摘要燒掉 180 分後，`batch_deadline` 折算給彙總的只剩 **25 分**，
而彙總實際跑 20 分 14 秒——**只差 5 分鐘連彙總也會被迫回退**。

### 第一版改法（同日稍早，**已作廢**）

`BATCH_DEADLINE_SEC["pm"]` 180 分 → **30 分**（am 不動），理由寫的是「現況下**沒有代價**，
因為那包 batch **本來就沒成功過**」。

### 第二版改法：牌鐘截止點（現行）

**第一版那句理由已被 2026-09-10 當晚那班推翻**（run 34481046459，job log 實查）：

```
13:11:09  Build summary 起跑
14:55:19  摘要三筆全數完成，via 全是 batch   ← 那包 batch 實跑約 104 分鐘
14:55:2x  batch[彙總] 已提交（1 筆，期限 105 分＝預算折算後的餘額）
14:58:42  產物落地（202 秒）＝台北 22:58     ← 早於日終健檢 23:50
```

30 分的期限會在 13:41Z 就把這包 cancel 掉，**這種日子會白白付原價**。所以「沒有代價」不成立，
「**每天**白等」也講得太滿——實際分布是**三失敗兩成功**
（**2026-09-13 補上 09-11，原寫「四天三失敗一成功」已過期**）：

| 日期 | 摘要 batch | 整場耗時 | 結果 |
|------|-----------|---------|------|
| 09-07／09-08／09-09 | 逾 180 分仍 `in_progress` → cancel | 3h07／3h08／3h25 | 三筆全 `sync` 回退（原價） |
| 09-10 | 約 **104 分** ended | 1h47 | 三筆全 `batch`（半價），產物台北 22:58 |
| **09-11** | **上界約 5 分** ended | **7m32s**（run `34602845627`） | 三筆全 `batch`，產物台北 **21:18** |

**09-11 那天健檢沒有響**（21:18 遠早於 23:50）——當時主對話預測「今晚會再報一次告警」，
那個預測**錯了**，因為它假設舊的 180 分碼一定會燒滿，而那天 batch 幾分鐘就完成。
同一包三筆、同一個提交時段（UTC 13:1x），完成時間橫跨約 **5 分 ~ 104 分 ~ >180 分**
——**分布極寬**，任何固定分鐘數都是在賭它，牌鐘的意義正在於不必賭。

固定分鐘數兩頭都不對：短了砍掉會成功的那天，長了（180 分）則在失敗的那天把產物推到
00:1x~00:4x、晚於健檢。**改法＝能等多久就等多久，但保證在健檢前落地**：

- 新增 `PM_BATCH_CUTOFF_HM = (23, 0)`（台北 23:00），**只對 pm 生效**——am 自己 25 分就結束，
  且晨間健檢在 09:30、am 場 06:23 起跑，沒有這個問題。
- `batch_deadline(slot, t_start, now=None)` 回
  `min(場次期限, 全場剩餘預算−同步保留, 距截止點剩餘)`，仍是「<60 秒回 0」。
  `now` 供測試注入（預設 `taipei_now()`），測試因此不依賴真實牆鐘。
- 已過截止點 → 距截止剩餘 ≤0 → 回 0 → **沿既有路徑整包跳過 batch 直接同步**，不新增分支。
- `BATCH_DEADLINE_SEC["pm"]` **改回 180 分**：牌鐘才是實際綁住 pm 的那條，180 分只在
  「job 極早開跑」（距 23:00 超過 3 小時）時才會先撞到。

**23:00 是餘裕的選擇、不是量出來的最適值**——**不可讀成實測結論**。算的是餘裕：截止之後最壞
情況還要跑摘要同步回退（實測 4 分 17 秒）＋彙總（batch 或同步；彙總實測 20 分 14 秒），
留 50 分鐘足夠兩包都回退仍趕在 23:50 前。要算真正的最適截止點，需要更多天的 batch 完成時間
分布，本批沒有那份資料。

**已知不處理的情形**：pm 場被 GitHub Actions 延到跨午夜才啟動時（走 `slot_trading_day()` 的
`hour<12` 那條路），同日 23:00 的截止點在約 23 小時之後、等於不生效，於是回落到 180 分上界。
那一天的健檢（前一晚 23:50）本來就已經跑完、牌鐘救不了，**刻意不為它加分支**（範圍外）。

**可觀測範圍的誠實邊界**：`-pm.json` 只留最近 3 日（管線刪 3 日前舊檔），`via` 欄只驗得到
最近三天。09-02~09-04 只有落地時間（16:31／16:26／16:40 UTC），時間形狀一致，
**推斷同因、無直接證據**。

**要調整之前，先看幾天 `-pm.json` 的 `via` 欄**（`sync`＝那包 batch 又沒趕上牌鐘）。

### 驗證

`tests/test_summary_batch.py` 新增四支離線測試（免 token 免網路，時點一律注入、不碰真實牆鐘）：
`test_pm_cutoff_binds_when_near_2300`（距截止 20 分／100 分時取截止剩餘）、
`test_pm_cutoff_zero_after_2300_skips_batch`（23:00 到點、23:05、23:59 與「剩 30 秒 < 60 秒門檻」全回 0，
並以「剩 5 分 → 300」反證不是被別的條件砍掉）、
`test_am_ignores_pm_cutoff`（am 在 22:40／23:00／23:30 一律 25 分）、
`test_now_is_injectable_and_defaults_to_taipei_now`（四個時點重演＋monkeypatch `taipei_now` 驗預設值）。
既有 `test_batch_deadline_budget` 改為注入台北 19:00（牌鐘不綁）並依 pm 改回 180 分更新四個區間；
`test_deadline_constants_match_spec` 加驗 `PM_BATCH_CUTOFF_HM == (23, 0)`。
**突變測試各自單獨改再還原**：`batch_deadline` 的 `min()` 拿掉截止那一項 → 上述前三支中的三支紅
（`binds_near_2300`／`zero_after_2300`／`now_is_injectable`）；把截止點也套到 am
（`if slot in ("pm", "am")`）→ `test_am_ignores_pm_cutoff` 紅。還原後
`python -m pytest tests/ -q` **119 passed**、`ruff check .` 零違規。

**尚無線上樣本**：牌鐘的實際效果要等合併後第一個交易日的 `-pm.json`（看 `generated_at` 與
`via` 欄）才驗得到，本批只有離線測試與程式碼依據（鐵律 6）。

## 2026-09-09（同日修正之五）手機驗收條件更正：「375px 不溢出」被實測推翻

**純文件批**：`index.html` 與 `build_postmkt.py` 位元組層零變更（md5 前後相同）。
起因是「持股異動」tab 的驗收句宣稱「375／390／1280 三寬度 `scrollWidth == innerWidth` 不溢出」，
獨立實測發現**那句把兩件事混成一件**——整頁的確沒有水平捲軸，但表格容器 `.tblbox` 自己在
375px 且法人欄為 6 位數張數時會溢出幾 px。

### 版面機制（實測，不是推論）

`.mtable` 是 `width:100%`（`index.html:79`）＋ `th,td{white-space:nowrap}`（`:80-81`），
所以**表格總寬先被鎖在容器寬、四欄互相重分配**；一路壓到 min-content 才停，之後由
`.tblbox`（`overflow:auto`，`padding:6px 12px 10px`，`:67-68`）橫捲吸收。
因此「會不會溢出」同時取決於**法人欄的位數**與**第一欄股名的長度**。

本批實測（Playwright Chromium headless，本機 `python -m http.server 8000`＋`page.route` 餵人工
fixture；fixture 改自本機 `data/postmkt.json`，`market_daily` 資料日 2026-09-08、2757 列；
持股 5 檔，`f`／`t` 三情境 × 股名長短兩組，各量 375／390／1280 三寬度，共 18 組）：

| 股名組 | `f`／`t` 情境 | 375px 表寬 | 375px `.tblbox` scroll/client | 375px 溢出 | 不溢出所需最小視窗寬 |
|---|---|---|---|---|---|
| 短（`0050 元大台灣50` 等 5 檔） | 全 `null`（線上現況） | 333.00 | 357/357 | 0 | 300 |
| 短 | 5 位數（±99,999） | 333.00 | 357/357 | 0 | 331 |
| 短 | 6 位數（±374,476） | 333.00 | 357/357 | 0 | 347 |
| 長（`00890B 凱基ESG BBB債15+` 等 5 檔，本機 `BK_NM` 最長股名 13 字） | 全 `null` | 333.00 | 357/357 | 0 | 333 |
| 長 | 5 位數 | 333.00 | 357/357 | 0 | 366 |
| 長 | 6 位數 | 339.48 | **363/357** | **+6px** | **381** |

- **18 組全部 `document.documentElement.scrollWidth == window.innerWidth`**（整頁無水平捲軸），
  **20 個儲存格逐格 `scrollWidth - clientWidth == 0`**（零裁切；`white-space:nowrap` 之下也不可能換行）。
  390px 與 1280px 六組全部零溢出。
- **那 6px 溢出使用者看不到**：`.tblbox` 的 `overflow` 裁切邊界是 **padding box**（根因與註解在
  `index.html:84-89`），右內距 12px，所以末欄右緣 360.48 仍在裁切邊界 366.00 之內、**餘裕 5.52px**
  ——不捲動也完整可見。340~381px 抽樣掃（340／350／355／360／365／370／375／378／380／381）佐證：
  表寬鎖在 min-content 339.48 不再變、溢出量＝`381 − 視窗寬`，而「末欄右緣到裁切邊界」的餘裕在
  370px（溢出 11px）仍為 `+0.52`、要到 365px（溢出 16px）才轉負、內容才真的被裁掉需要橫捲。
  換句話說**溢出量只要不超過那 12px 右內距，畫面就一格都不會少**。
- **與前一批驗收 4px 的差異已查明**：那批以另一組 fixture 量到 4px／門檻 379px，本批以本機
  `BK_NM` 最長股名量到 6px／門檻 381px。**差異全來自第一欄股名長度**，結論方向相同。
  所以**不要把「4px」或「6px」當成常數**——會動的是門檻，不動的是「整頁無捲軸、零裁切、
  溢出落在 12px 右內距內」這三件事。

### 6 位數張數的發生頻率（實查，非估計）

以 `taiwan-flows` 的 `data/daily/`（`origin/main`）**近 29 個交易日＝2026-07-31 ~ 2026-09-09**
逐日掃全市場 `f_net`／`t_net` 絕對值：**8 天（27.6%）出現 ≥100,000 張**，最大為
`00981A` 於 **2026-07-31 的 374,476 張**（八天分別為 07-31、08-03、08-05、08-12、08-14、
08-28、09-01、09-07）。**6 位數不是罕見尾端**，所以上表最後一列是必須寫進驗收條件的常態情境，
不是邊角案例。

> **一個未驗證的前提（引用上述頻率時必須一起講）**：那些張數是拿 `taiwan-flows` 的
> `f_net`／`t_net` 當**代理推估**的。線上 `market_daily` 的 `f`／`t` **至今從未出現過非 `null` 值**
> ——兩個帶 `market_daily` 的資料 commit（`44ef7e7`／`72b3f51`）皆為 `f` 0/2757、`t` 0/2757 非 null。
> 「兩者同單位（張）、同量級」屬**推定、無直接證據**。若日後實際落地的單位不同
> （例如股數未除 1000），欄寬結論要整段重驗。

### 決定：接受現狀、只改寫驗收條件（不動 `index.html`）

實測者提了四個修法，裁定選「接受現狀」，理由逐條記下來，免得下次又有人「順手修一下」：

1. **那 4~6px 對使用者完全不可見**：落在 `.tblbox` 的 12px 右內距裡、不捲也看得到、零裁切、
   零換行。修一個看不見的東西，收益是 0。
2. **選項「`@media (max-width:640px)` 內把 `.mtable` 的 padding 收 1px」會縮小手機點擊區**。
   （該選項的效果本批實測過：`padding:5px 6px` → `5px 5px` 讓 min-content 由 339.48 降到
   331.48，**正好回收 8px**＝4 欄 × 左右各 1px × 2，375px 下溢出由 +6 變 0。）
   為看不見的幾 px 換點擊區變小，不划算。
3. 另外兩個選項——**去掉儲存格的「張」字**（`zh()` 是全站共用格式器，屬**跨 tab 影響**）、
   **改成「37.4萬張」縮寫**（**改變數字呈現口徑**）——成本與風險都更高。
4. **若日後真的要修，選項 1（padding 收 1px）是首選**：最小改動、可回收 8px、效果已實測。

驗收條件的正確版本同時寫進 `CLAUDE.md`「驗證方式」節（那裡才是「怎麼驗」的常青位置）。

### 同批清掉上一輪驗收留的 3 條非阻擋建議

1. **`README.md` 的「第五／第六軸在本節末尾兩則」位置講錯**：該節頂層實有 **9 則** bullet
   （實查 `awk` 掃 `^- `：134／137／144／150／161／191／207／224／232 行），第五軸是第 **7** 則、
   第六軸是第 **8** 則，其後還有第 **9** 則「股名對照」。改成**行首形式**的 grep 錨點
   `'^- \*\*第五軸'`／`'^- \*\*第六軸'`（實測各在 `README.md` 唯一命中）＋明講第 9 則不屬六軸
   ——位置語會隨改檔漂移，錨點不會。
   **順帶踩到本 session 的老陷阱**：初稿把錨點寫成裸名 `**第五軸：`，並宣稱它唯一——
   寫完 grep 一跑就是 **2 行**，因為**那句宣稱自己就是第二次命中**（同 `data-mychg`
   4 處／5 處那次的同型第三次）。改用行首形式後才真的唯一，README 也就地註明了這件事。
2. **`CLAUDE.md` 的「（在 `myChgHtml()` 的點擊 handler 內）」不實**：`location.hash = ` 的賦值在
   `renderMyChg()` **之後**那個 document 級委派 listener 裡（`index.html` 第 1262 行
   `function myChgHtml` 起、第 1359 行 `function renderMyChg`、第 1370 行
   `closest(".clk[data-mychg]")`——賦值在 `myChgHtml()` 的函式體之外）。`myChgHtml()` 只吐出帶
   `data-mychg` 屬性的字串。已改成 grep 錨點 `closest(".clk[data-mychg]")`。
3. **`CLAUDE.md` 寫「三方必須逐項對得上」與本檔「待下批同步」自相矛盾**（那裡已承認
   `index.html` 的 ③④ 與 README 的軸3／軸4 序號互換未解）。改成「**集合**必須一致、
   **序號**尚未對齊且指向本檔待辦」，兩處不再打架。

## 2026-09-09（合併前最終驗收回修）文件計數與錨點唯一性：純文件批

獨立驗收在 `26e3a73` 之後找到 4 項必修，**全部是文件的計數／唯一性宣稱錯誤**。
本批**只動 `.md`**：`index.html` 與 `build_postmkt.py` 位元組層零變更（md5 前後相同）。

1. **`CLAUDE.md` 的「六種說錯話」被 `26e3a73` 改成與 `index.html`／README 相反（必修，最嚴重）**。
   `26e3a73` 之前，三方的六項完全一致＝{本表不涵蓋／`f`／`t` 為 `null`／三欄全 `null`／
   整表殘缺／資料日不是今天／徽章報成正常涵蓋}（實查 `git show 26e3a73^:CLAUDE.md` 與
   `index.html` 的 ①–⑥、README 的「下列N軸／另外三軸／前四軸／第五軸／第六軸」）。
   `26e3a73` 把「查無此代號」提成六項之一、又寫下「整表殘缺……**不進**上述逐檔分類」，
   於是 `index.html` 把整表殘缺列為 ③、README 把它算進「前四軸」、`CLAUDE.md` 卻說它不算——
   **三方直接相反**。本批把 `CLAUDE.md` 改回原本那六項，「查無此代號」改寫成**不影響計數**的
   對照項說明（它本來就是第一軸與整表殘缺軸「不可說錯成這個」的那一端）。
   **教訓**：上一批是「照著驗收指示改、沒有自己驗證那個指示」——驗收說「漏了查無此代號」，
   改的人沒去比對另外兩方就照做，結果把原本一致的三份文件改成互相矛盾。
   **收到修改指示時，指示裡的事實主張同樣要自己驗一次。**
2. **`data-mychg` 宣稱 4 處、實際 5 處**。少算的正是**宣稱句自身**那一次
   （`grep 'data-mychg' index.html` ＝註解 3 行＋表格欄屬性＋handler 的 `closest()`）。
   `CLAUDE.md` 已改（並寫明「宣稱句本身也算一次命中」）。
3. **`README.md` 三處「grep 唯一命中」不成立**：`RE_MARKET_CODE`／`RE_MARKET_EXCLUDE` 在
   `build_postmkt.py` 各 **5 行**、`MARKET_DAILY_MIN_ROWS` **4 行**（三者另各出現於
   `index.html` 與 `tests/test_postmkt_build.py`）。改成**宣告式錨點**
   （`RE_MARKET_CODE = ` 等，實測各唯一）並附上裸名的真實處數。
4. **`'location.hash = '`「全站唯一命中」實為 3 處**（兩行註解＋一處真賦值）。
   「全站唯一的**賦值**」為真、「唯一命中」為假，`CLAUDE.md` 已分開講。

**同批順手（同類、都實測過）**：
- `MYCHG_MIN_ROWS` 錨點改 `const MYCHG_MIN_ROWS`（裸名在 `index.html` 4 處命中，宣告式唯一）。
- `README.md:117` 原寫「下列**四軸**」，該節實際有六軸（第五、第六軸補上時漏改計數）→ 改「六軸」。
- `README.md:22` 摘要列原本也把「查無此代號」列成六項之一、把「整表殘缺」擺在六項之外，
  **與同檔下方「前四軸／另外三軸」自相矛盾**（此列不在 `26e3a73` 的 diff 裡，是更早就存在的）
  → 一併對齊。

### 待下批同步（本批刻意不動：那些是程式檔註解，改了會動到 `index.html` 位元組）

**✅ 三條全數於 2026-09-13 結案**（見本檔最上方該日條目）：

- ~~`index.html` 的 `grep 'location.hash = '` 註解仍寫「全站唯一命中」（應為「唯一的賦值」）。~~
  → 已改成 **3 處**（上方例外說明 1、計數說明 1、實作賦值 1），並明講「唯一賦值為真、唯一命中為假」。
- ~~`index.html` 的 `grep data-mychg` 註解仍寫「則有 4 處」（應為 5 處）。~~ → 已改成 **5 處**，
  逐處列出並附數法（`grep -o …|wc -l`）。
- ~~`index.html` 的 `myChgHtml()` 內註解稱「三欄全 `null`」為**第四軸**…③④ 與 README 的軸3／軸4
  **順序互換**。~~ → 已以 README 軸序為準對調（③＝三欄全 `null`、④＝整表殘缺），
  **六軸規範內容一字未改**。

### 範圍外、只記錄不處理（本批不動，CANON 第 5 條）

- **`CLAUDE.md` 側欄那段寫「taiwan-flows 與 taiwan-flow-live-v2 沒有 hash 路由」，對
  taiwan-flows 已經過期**：本機 `taiwan-flows/index.html` `grep -c location.hash` ＝ **3**，
  且該 repo 自己的 `CLAUDE.md` 記載 hash 路由於 2026-09-07（批次三 #15）上線
  （`#tab=&mode=&d1=&d2=&side=&rank=&etype=&inv=&sec=&sub=`）。`taiwan-flow-live-v2` 本機
  `grep -c location.hash` ＝ **0**，那半句仍成立。**線上狀態本批未驗**（沙箱未實打該站），
  且改這句連帶要決定 `stkSecLinks()` 要不要吐 taiwan-flows 深連結＝**動 `index.html`**，
  超出「純文件」範圍，故只記錄。下批處理時：先實打線上 `index.html` 確認格式，
  再一起改程式與文件，**不得只憑本機 repo 就編造深連結格式**。

### 貫穿本 session 的教訓：自我指涉的計數，與「沒跑過的數字」

**「宣稱 grep X 唯一命中」這句話本身會讓 X 多一次命中**——文件寫下錨點的同時就改變了被計數的
母體，是典型的自我指涉計數錯誤（本批第 2 項就是它：少算的那一次正是宣稱句自己）。

本 session 在「宣稱數量」與「宣稱唯一性」這兩類上反覆出錯：`120 筆` cron 延遲樣本／
`>10h 為 0 筆`／「三種缺資料狀態」／「六種說錯話」／「13 個 tab」／「22 支測試」／「347 行」／
多處「grep 唯一命中」。**共通點是它們全都能用一行指令驗證，卻沒有人去跑。**

往後的規矩：
1. 文件裡的錨點一律用**宣告式**（`const X`／`function X`／`X = `），不要用裸名——裸名會命中
   註解、測試與文件自身。
2. 寫下任何「唯一／N 處／N 筆／N 支／N 行」之前**實跑一次**（`grep -o … | wc -l` 數的是
   **出現次數**、`grep -c` 數的是**行數**，兩者不同，講清楚是哪一種）。
3. 錨點寫進文件後**再跑一次**——因為這句話本身可能就改變了計數。
4. 收到別人（含驗收）給的事實主張，先驗證再照做。

## 2026-09-09（持股異動獨立驗收回修）第五軸「資料日不是今天」＋兩處畫面／文件不實敘述

獨立驗收（fresh-context）在上一批「持股異動」tab 找到 2 項必修＋3 處不精確敘述，本批全數修掉。
**管線 `build_postmkt.py` 一行未動，其餘 13 個 tab 未動。**

1. **第五軸：資料日被講成「今天」（必修，同型錯誤第五次）**。`market_daily.date` ＝管線的
   `lending.date`（價格／借券資料日），與頂列 `pmStatus` 取的 `pm.date`（全檔基準日）**是兩個
   不同的日期**——線上 `44ef7e7` 實測頂列 `2026-09-09`、本區塊 `2026-09-08`，**系統性差一天**。
   舊版把 `date` 改成一個多月前，畫面照樣說「持股中**今日**沒有任何一檔達門檻」，真正的資料日
   只在最底下 0.74rem 灰字裡——**又一次把不明時點的資料呈現成今天的正常狀態**。
   - 新增 `myChgDateInfo()`／`myChgWhen()`／`myChgAt()`（`MYCHG_STALE_LAG` = 2）。免責卡、段落
     標題、主句與每一條說明**一律寫出實際日期**，`grep 今日/當日` 在該區塊的畫面字串上零命中；
     日期缺失時說「本區塊資料日（不明）」，**不退回「今天」**。
   - 資料日落後今日 ≥2 個交易日、晚於今日、或缺失時，另出一段與免責卡同重量的 `.diag-disc`
     說明（不是 0.74rem 灰字）。交易日距離沿用既有 `dayDiff()`（只排週末的已知近似）。
     **刻意不新增紅黃綠判級**（判級語意未經裁決，CANON 第 8 條），只敘述「這些數字是哪一天的」。
   - `market_daily.date` ≠ `pm.date` 時多一條說明，指出頂列那個是全檔基準日、本區塊另有自己的
     資料日（比照 CLAUDE.md 個股摘要側欄「每段自帶自己的資料日」）。
2. **畫面上的假話：「本 tab 也不發任何網路請求」（必修）**。直接開 `#tab=mychg` 時 `ensurePm()`
   就會抓 `data/postmkt.json`。改成真正成立的保證——「**持股代號不進任何網路請求**（本 tab
   不新增網路請求，資料取自各盤後 tab 共用、已載入的 `data/postmkt.json`）」，隱私承諾不弱化。
   `SUBS.mychg`、README、CLAUDE.md 同批改，並在三處註明「不可再寫『不發任何網路請求』」。
3. **「多為匯率避險型 ETF 與 ETN」與實檔不符（必修）**。把 `44ef7e7` 版 46 檔 `chg=null` 全數
   分類：ETN（`02` 開頭）**7 檔**、`00` 開頭 ETF **6 檔**（R／K／U 尾碼 3／2／1）、
   **其餘 33 檔（72%）是一般證券代號**（31 檔純 4 位數字，另 `1312A`、`910322` 各 1）
   ——**ETF＋ETN 只佔 13/46（28%）**。README 與 `index.html` 註解兩處都改成與實檔相符的描述。
4. **`46/2757` 標明是 n=1 的單日單次觀測**：`market_daily` 2026-09-09 才上線，
   `data/postmkt.json` 近 20 個 commit 只有 `44ef7e7` 帶這個區塊，日常分布未知。
5. **「grep `data-mychg` 唯一命中」不實**（實際 4 處：兩段註解＋表格欄屬性＋handler 選擇器）。
   改成可驗證的說法：`grep 'location.hash = '`（帶等號的賦值）才是全站唯一命中。
   `index.html` 與 `CLAUDE.md` 同步改。
6. **第六軸（本輪主動自查找到並一併修掉）：整表不可用時頂列徽章仍報「N 檔涵蓋」**。
   `renderStats()` 的 `mychg` 分支自己算 `(md.rows||[]).length`，與內文的健康度判斷各寫一份，於是
   `cols` 形狀不符時徽章顯示「資料日 2026-09-08 · **2757 檔涵蓋**」、內文卻是「無法取得異動資料」
   （三種殘缺情境實測皆如此）。健康度抽成唯一事實來源 `myChgUnusable(md)`，徽章與內文共用，
   徽章逐字沿用「無法取得異動資料」、成因放 `title`，**刻意不上色**。
7. **標明兩個不可達分支**：`instMissPx` 的「其中 N 檔」與「整句不加」在現行管線下觸發不到
   ——`build_market_daily()` 的 `it = inst_by_c.get(c)` 以同一個 `it` 真假值同時決定 `f` 與 `t`，
   單欄 `null` 不可能發生；而 `rated` 已排除三欄全 `null`。**兩個分支是防禦性的、不刪**
   （第三方或未來的資料形狀可能單欄缺），改在程式與 README 註明其不可達性。

## 2026-09-09 新增第 14 個 tab「持股異動」（由入口站「我的異動」搬遷，第一階段：只做 postmkt 前端）

**入口站 `shihpc.github.io` 這階段零改動**（移除是下一階段）。搬家的兩個理由：①持股清單
（localStorage `pm_holdings`）本來就由本站寫入，本站才是擁有者；②入口站那張表 6 欄，
手機上只看得到前 2 欄，外資／投信／漲跌三個關鍵數字全在畫面外。

- **版面**：改用共用 `tbl()` 框架的 **4 欄**（`nameCell` 代號＋名稱兩行合成一格／外資(張)／
  投信(張)／漲跌%），資料日不佔欄位、改走 `renderStats()` 徽章——**取 `market_daily.date`
  而不是 `pm.date`**（兩者語意不同、值常常不同，例 `44ef7e7` 是 09-09 vs 09-08）。
- **資料源**：`data/postmkt.json` 的 `market_daily`，走既有 `ensurePm()`，**本 tab 零新增網路
  請求**；持股代號絕不進任何請求的 URL／header／body（CANON 第 1 條＋CLAUDE.md 約定 6），
  比對全在瀏覽器端。Playwright 逐請求稽核（URL＋body＋headers）零命中。
- **三種「缺資料」分開講**（實作 README「前端消費 `market_daily` 的必要條件」）：
  ①代號不在 `rows` 且屬權證（`MYCHG_WARRANT_RE`）或偽代號（非數字開頭，`MYCHG_SEC_RE`）
  → 「本表不涵蓋」，不說「查無此代號」；②`f`／`t` 為 `null` → 「當日法人資料未到（不是 0、
  也不是無顯著異動）」，**同列 `chg` 照常判讀、不整檔靜音**；③`rows` 為空或 `< MYCHG_MIN_ROWS`
  (2000，同管線 `MARKET_DAILY_MIN_ROWS`) → 整段「無法取得異動資料」，不逐檔說成查無此代號。
- **誠實原則（CANON 第 8 條）逐字保留**：「門檻：法人淨買賣 ±100 張或漲跌 ±3%，為顯示用可調
  常數、無回測依據，不是買賣訊號，只是相對變化提醒」。
- **動到的地方**：`TABS`／`SUBS`／`render()` 分派（**else 鏈末端是 fallback 到 `renderPM()`，
  沒加分支會掉進去**）／`renderStats()`／新區塊 `function myChgHtml`＋`function renderMyChg`
  ＋`.clk[data-mychg]` 委派（點個股走內部 hash `#tab=diag&code=`，同站切 tab 不開新分頁）。
  `HASH_TABS` 由 `TABS` 自動生成，未手改。
- **驗收（Playwright，本機 `http.server`）**：14 tab 逐一點擊 console error 0／pageerror 0；
  三種狀態各自實測（正常有值／`f`,`t` 全 null＝線上 `44ef7e7` 天然狀態／`rows: []`＋1500 列殘缺
  ＋`cols` 形狀不符＋整包 500）；權證 `030018` 走「本表不涵蓋」、`9999` 走「查無此代號」、
  `TAIEX` 走「不是證券代號」；手機三寬度的正確敘述見本檔「（同日修正之五）手機驗收條件更正」節
  （**本節原寫的「375／390／1280 三寬度 `scrollWidth == innerWidth` 不溢出」已被實測推翻**：
  整頁無水平捲軸成立，但 375px＋6 位數張數時 `.tblbox` 本身會溢出數 px）；
  代號與股名含 `<img onerror>` 未執行（`window.__xss` 為 null、`#main` 內 `img` 0 個、以字面文字顯示）。

## 2026-09-09（同日修正之四）真實建置數字回填文件＋「必要條件」補兩種「缺資料被說成別的東西」

**全部是文件與告警條件，宇宙判準（`RE_MARKET_CODE`／`RE_MARKET_EXCLUDE`）與 `build_market_daily()`
的既有輸出行為一行未動**（唯一的程式改動是告警條件，見下第 3 點）。

1. **用真實建置數字取代已被證偽的點預測**（詳見「同日修正之三」的「體積與宇宙」段，已就地改寫）：
   `ec50d80` 的 CI run [`34321284815`](https://github.com/shihpc/postmkt/actions/runs/34321284815)
   實測 **宇宙 2,757 檔**（點預測分毫不差）、**全檔 1,706,347 bytes**（**點預測
   1,708,100–1,708,240 B 被證偽，實測低 1,753 B／−0.10%**）。成因是 TWSE 盤後零股 `TWT53U`
   兩個 run 取到不同日（錨點 `2026-09-08`、本 run `2026-09-09`），差在 `oddlot` 區塊、
   **與宇宙規則無關**。日常區間 2,730–2,830 檔／1.70–1.72 MB 仍成立，且現在有兩次真實建置背書。
   `README.md` 對應段落同步改為實測值，並改寫成「全檔只給區間、不做點預測」。
2. **`README.md`「前端消費 `market_daily` 的必要條件」補兩條**（原本只寫了「涵蓋／不涵蓋」，
   漏了另外兩種同型的「缺資料被呈現成別的東西」）：
   - **`f`／`t` 為 `null` ≠ 無異動**：法人資料日 ≠ 基準日時整欄寫 `null` 是刻意設計、有測試守著，
     前端把它當 0 或「無顯著異動」就是**完全複製**該節自己引用的入口站舊坑
     （911 檔達門檻者有 687 檔被寫成「無顯著異動」）。正確文案＝「當日法人資料未到」；
     `chg` 那天仍有效、不必整檔靜音。
   - **`rows` 為空／殘缺 ＝「無法取得異動資料」**：不得逐檔說成「查無此代號（已下市／停牌／
     代號有誤）」。判準給到 `len(rows) < 2000`（同 `MARKET_DAILY_MIN_ROWS`），文案逐字沿用
     入口站 `shihpc.github.io/index.html` `loadMyChanges()` 既有的失敗路徑
     （`body.textContent = "無法取得異動資料"`）。
3. **管線端告警放寬（唯一的程式行為改動）**：原條件
   `if price_rows and nm and len(rows_out) < MARKET_DAILY_MIN_ROWS`——**`price_rows`（或 `nm`）
   為空時前兩個條件就短路，最該示警的情況反而連警告都不印**，區塊照樣以 `rows: []` 靜默輸出。
   改成兩條分支：整包為空 → `⚠ market_daily：上游輸入為空（…），前端須整段顯示
   「無法取得異動資料」而非逐檔「查無此代號」`；有輸入但列數不足 → 沿用原訊息逐字不變。
   **只加一條 print，不改任何回傳值**。守門測試
   `test_market_daily_warns_when_upstream_input_is_empty`（三種空輸入都要示警＋對照組不得誤報成
   「上游輸入為空」）。
4. **`CHANGELOG.md`「同日修正之二」ETN 分類計數就地更正**：原寫「『ETN』20＋『指數投資證券(ETN)』28」，
   **兩個數字對調**（本次重新匿名拉 `TaiwanStockInfo` 全表逐項計數：`ETN` **28**、
   `指數投資證券(ETN)` **20**）；總數 48 無誤，同檔「同日修正之三」與 `build_postmkt.py:50`
   的註解本來就是對的。

**`lending` 一個 byte 都沒動**：本次 `build_postmkt.py` 的 diff 只有三個 hunk
（`MARKET_DAILY_MIN_ROWS` 上方註解、`build_market_daily()` docstring、告警的兩條分支），
`build_lending()`／`stock_names()`／`_agg_*` 一行未動；另以同一份 fixture 跑 `ec50d80` 與本次，
`PYTHONHASHSEED` 取 0／1／2 各一次，離線輸入（`date=""`）**672 bytes**、真實輸入
（`date="2026-09-08"`，實打 TWSE SLB/NLB）**1,227,628 bytes**，兩種都逐位相同。

**突變測試（自測，六種全紅照舊＋新守門一種）**：①`market_daily` 移到 `out` 第一個 key → 2 紅；
②`rows_out[:TOP_N]` → 7 紅；③拿掉宇宙過濾 → 5 紅；④拿掉基準日過濾 → 1 紅；
⑤`RE_MARKET_CODE` 退回舊白名單 → 7 紅；⑥`RE_MARKET_EXCLUDE` 退回擋 ETN → 5 紅；
⑦**告警條件退回 `price_rows and nm and …`** → 1 紅（本次新增的守門）。

## 2026-09-09（同日修正之三）`market_daily` 宇宙**納入 ETN**，黑名單只剩權證

**裁定與理由**：上一節把 ETN 排除，同時自承「ETN 是**可以被持有的證券**，排除後前端會呈現成
『查無此代號（已下市/停牌/代號有誤）』——與事實不符」。使用者裁定**納入 ETN**（48 檔、
體積代價 ~1.3KB 量級）。

**規則變更**（`build_postmkt.py`，grep `RE_MARKET_EXCLUDE`）：

| | 舊（`8dc1f0b`） | 新 |
|---|---|---|
| `RE_MARKET_CODE` | `^\d[0-9A-Z]{2,7}$` | **不變** |
| `RE_MARKET_EXCLUDE` | `^(?:0[2-9]\d{3}[0-9A-Z]｜7\d{4}[0-9A-Z]｜\d{6}U)$` | `^(?:0[3-9]\d{3}[0-9A-Z]｜7\d{4}[0-9A-Z])$` |

＝`0[2-9]` → `0[3-9]`（放行 `02` 開頭的 ETN）＋拿掉 `\d{6}U`。**上一節留下的兩句話要對起來**：
它同時寫了「退回方式＝把 `0[2-9]` 改成 `0[3-9]`、拿掉 `\d{6}U`」與「FinMind 實際的 ETN 代號是
`020041`／`02001L` 這種**不帶 U** 的寫法」。本次覆驗的結論是**兩句都對、但份量不同**：
真正放行那 48 檔 ETN 的是 `0[2-9]`→`0[3-9]`；**拿掉 `\d{6}U` 對真實資料是零影響**
（`TaiwanStockInfo` 全表沒有任何 `\d{6}U` 形狀的代號），一起改只是讓「黑名單裡不再有任何一條
是為了擋 ETN 而存在」在規則上也成立。改完黑名單**只剩權證**。

**驗證母體＝FinMind `TaiwanStockInfo` 全表**（2026-09-09 **匿名**取得，本沙箱可直接打
`api.finmindtrade.com/api/v4/data?dataset=TaiwanStockInfo`，免 token；**全市場單日
`TaiwanStockPrice` 匿名會回 400「Your level is free」，逐檔 `data_id=` 則可**）。
**刻意不用 taiwan-flows 的 daily 檔當母體**（與規則同源，循環論證）。原始列 4,319、
去重後 **3,147 檔**——與 CI log 的 `TaiwanStockInfo: 3147 檔對照` 相符。以**程式裡的
regex 本體**（`import build_postmkt` 後直接呼叫 `bp.RE_MARKET_CODE`／`bp.RE_MARKET_EXCLUDE`）
逐檔對跑：

| 類別（`industry_category`） | 檔數 | 新規則 | 點名實例 |
|---|---|---|---|
| ETN（「ETN」28＋「指數投資證券(ETN)」20） | 48 | **全部放行** ✅ | `020000`／`020041`／`02001L`／`02003L` |
| 權證（「所有證券」） | 36 | **全部被擋** ✅ | `710553`／`73107P`／`708785`／`711145` |
| 產業別／指數偽代號（`Index` 30＋`大盤` 2） | 32 | **全部被擋** ✅ | `TAIEX`／`TPEx`／`Semiconductor` |
| 其餘（個股／ETF／DR／REIT／特別股…） | 3,031 | 全部放行 | `0050`／`00637L`／`00981A`／`910322`／`01002T`／`2887Z1`／`2887F` |

- **通過 3,079、被擋 68**，被擋的**恰為權證 36＋偽代號 32、沒有第三類**。
- **相對 `8dc1f0b` 逐檔對跑：新增放行 48 檔（恰為全部 ETN），新增被擋 0 檔**（零回歸）。
- **`TaiwanStockInfo` 收的 36 檔權證全部是 `7` 開頭**（`708785`–`711145`／`73107P`／`73193P`），
  `03`–`09` 開頭的上市權證**一檔都不在該表內** → 黑名單第一條分支對現況是**防禦性**的
  （真的漏進 `nm` 才用得到）；測試 fixture 仍把 `030018`／`715001` 放進 `nm` 守著它。

**體積與宇宙：預測 → 真實建置實測（2026-09-09 補記，實測值已取代點預測）**

**單位口徑：本節 MB 一律 10⁶ 進位**（`1 MB = 1,000,000 bytes`）。錨點 `1,707,249 bytes`
＝ **1.707 MB(10⁶)** ＝ 1.628 MiB(2²⁰)；上一節同時出現 MB／MiB 兩種讀法，本節起統一為前者。

- **錨點（本次直接讀 CI log 覆驗，非轉述）**：run [`34317606227`](https://github.com/shihpc/postmkt/actions/runs/34317606227)
  （`c44937b`）的 build 步驟 log 逐字為 `TaiwanStockInfo: 3147 檔對照`、
  `TaiwanStockDayTrading: 2026-09-08 -> 2079 筆；TaiwanStockPrice -> 45675 筆`、
  `market_daily：宇宙 2724 檔`、`輸出 …/data/postmkt.json（1,707,249 bytes）`。**基準日 2026-09-08**。
  （該 run 整體 conclusion 是 failure，但失敗的是最後的 `Commit & push`（分支落後遠端），
  build 步驟本身 success——結論可用。）
- **✅ 真實建置實測（本節規則實際跑出來的結果，2026-09-09 補記）**：run
  [`34321284815`](https://github.com/shihpc/postmkt/actions/runs/34321284815)（head_sha `ec50d80`，
  2026-09-09T06:55Z 起跑）的 build 步驟 log 逐字兩行——
  `market_daily：宇宙 2757 檔（TaiwanStockPrice 45675 列、TaiwanStockInfo 3147 檔對照）`、
  `輸出 /home/runner/work/postmkt/postmkt/data/postmkt.json（1,706,347 bytes）`。
  **基準日 2026-09-08**（同 run `TaiwanStockDayTrading: 2026-09-08 -> 2079 筆`）。該 run 整體
  conclusion 同樣是 failure，失敗的一樣是最後的 `Commit & push`（feature branch 落後遠端），
  **build 步驟本身 success**，數字可用。
- **宇宙 2,757 檔：點預測分毫不差** ✅。預測式＝2,724 ＋ 12（DR／REIT／`2887Z1`，`8dc1f0b`
  放行的）＋ **21（ETN）**；兩組加項都是**逐檔實打
  `TaiwanStockPrice&data_id=…&start_date=end_date=2026-09-08`** 得到的（不是沿用上一節的數字）：
  34 檔中 12 檔當日有列（`01001T`／`01002T`／`01004T`／`01007T`／`01009T`／`2887Z1`／`910322`／
  `910861`／`911608`／`911622`／`911868`／`912000`，與上一節逐檔相符）；48 檔 ETN 中 **21 檔**
  當日有列（`020000`／`020001`／`020011`／`020012`／`02001L`／`020020`／`020025`／`020028`–`020041`）。
- **❌ 全檔的「點預測」被證偽（原寫 1,708,100–1,708,240 bytes ≒ 1.708 MB）**：那個區間是把新增
  33 列以 `json.dumps(separators=(",",":"))` 逐列實算（858 B 全 null ～ 990 B）加在錨點上得到的。
  **實測 1,706,347 bytes，比預測下界還低 1,753 bytes（−0.10%）**。
  **成因不在 `market_daily`、也不在宇宙規則，在 `oddlot` 區塊**：兩個 run 的 FinMind 輸入逐項相同
  （`TaiwanStockInfo 3147`／`TaiwanStockPrice 45675`／`TaiwanStockDayTrading 2079`／
  `InstitutionalInvestorsBuySell 108338`／`Shareholding 2371`／`MarginPurchaseShortSale 2217`／
  `SecuritiesLending 884`／`ShortSaleBalances 2232`／`BlockTrade 30`，兩份 log 逐行比對），
  **唯一不同的是 TWSE 盤後零股 `TWT53U`：錨點 run 取到 `2026-09-08`、本 run 取到 `2026-09-09`**
  （兩者都是 1368 筆，但是不同一天的內容，代號與金額都不同 → 序列化長度不同）。`TWT53U` 餵的是
  `build_oddlot()` 的盤後零股段（`build_postmkt.py` grep `TWT53U`），與 `market_daily` 無關。
- **教訓：全檔 byte 數不可做點預測**。`postmkt.json` 是十幾個區塊合成的單一檔案，**任一區塊
  當天的內容都會左右全檔長度**，所以「同一天同一份輸入」這個前提對全檔並不成立
  （TWSE 端點各自回自己最新的一天，甚至同一天跑兩次也可能不同）。點對點的 byte 預測只在
  **區塊層**做得到；全檔一律只給區間。
- **日常區間（仍成立，且現在有兩次真實建置背書）**：宇宙 **2,730–2,830 檔**、全檔
  **1.70–1.72 MB**。`c44937b` 的 2,724 檔／1,707,249 B 與 `ec50d80` 的 **2,757 檔／1,706,347 B**
  體積都落在區間內（前者檔數低於下界 6 檔——那一版還沒納入 ETN，屬預期內）。ETN／DR／REIT
  每天有無成交不同，其餘區塊本來就有逐日變動。真實建置落在 2.7 MB 或 1.65 MB 附近都代表改動沒生效。

**⚠ 前端階段的必要條件（已寫進 `README.md`，這是本次的重點之一）**：**權證必須留在黑名單**
（4.5 萬檔，納入會讓檔案再爆到 2,719,486 bytes），所以**「本表不涵蓋這個代號」這個狀態必然存在**，
不是這次或下次能消滅的。因此前端消費 `market_daily` 時，**「代號不在 `rows` 裡」不可一律呈現成
「查無此代號（已下市／停牌／代號有誤）」**——那對持有權證的使用者是**說錯話**。
涵蓋／不涵蓋的完整清單與判別方式見 `README.md`「**前端消費 `market_daily` 的必要條件**」節。
（由來：入口站 shihpc.github.io「我的異動」明文要求三種狀態「必須分得開」，把「資料源不涵蓋」
混進「查無此代號」正是同型的錯誤。）

**`2887Y` 殘留錯誤敘述的更正**：全 repo 掃描（`README.md`／`CHANGELOG.md`／`build_postmkt.py`
註解與 docstring）**已無任何一處拿 `2887Y` 當實例**——`8dc1f0b` 已就地改成 `2887F`。僅剩的兩處
在 `CHANGELOG.md` 的兩段更正註記裡，且原文仍寫「`2887Y` 是**特別股**不是存託憑證」——這句
**本身也錯**（該代號在 `TaiwanStockInfo` 3,147 檔中零命中，本次以全表再次覆驗），故兩處一併改為
「`2887Y` 這個代號根本不存在，正確的單字母後綴特別股實例是 `2887F`」。

**測試**：
- 新增／改寫 `test_market_daily_universe_includes_etn_excludes_warrants`（取代原
  `..._excludes_warrants_and_etn`）：ETN 三種寫法必須**在**宇宙內、權證四例必須**不在**，
  並直接對 `bp.RE_MARKET_EXCLUDE` 釘住「`02` 開頭不得命中、`03`–`09`／`7` 開頭必須命中」。
- fixture 調整：新增 `_MD_ETN`（`020041`／`02001L`／`020019U`）並併入 `_md_universe()`；
  `030018`／`715001` 補進 `_md_nm()`（原本不在 `nm`，等於是被 `nm` 閘門擋掉的假陽性，
  現在擋它們的確定是黑名單）。`020019U` 保留為**形狀層守門**——FinMind 沒有這種寫法
  （全表零命中），它守的是「`\d{6}U` 那條分支確實已拿掉」。
- `..._no_false_reject_on_real_postmkt_corpus`（母體＝repo 內 `data/postmkt.json` 各區塊代號
  聯集 2,284 檔）同步改為「被擋的只能是 `03`–`09`／`7` 開頭的權證型態」，並新增反向斷言
  「自家資料裡若出現 `02` 開頭的 ETN 必須通過」。

**`lending` 一個 byte 都沒動**：`git diff 8dc1f0b -- build_postmkt.py` 的三個 hunk 全部落在
模組層 regex 註解／定義與 `build_market_daily()` 內（`build_lending`／`stock_names`／`_agg_*`
一行未動）。另以同一份 fixture 跑 `8dc1f0b` 與本次，`PYTHONHASHSEED` 取 0／1／2 各一次，兩種輸入
都逐位相同：離線輸入（`date=""`）**672 bytes**、真實輸入（`date="2026-09-08"`，會實打 TWSE
SLB/NLB 全市場借券餘額）**1,227,628 bytes**。

**突變測試（自測，六種全紅）**：①`market_daily` 移到 `out` 第一個 key → 2 紅；
②`rows_out[:TOP_N]` → 7 紅；③拿掉宇宙過濾 → 5 紅；④拿掉基準日過濾 → 1 紅；
⑤`RE_MARKET_CODE` 退回舊白名單 → 7 紅；⑥**`RE_MARKET_EXCLUDE` 退回擋 ETN**
（`0[2-9]`＋`\d{6}U`）→ 5 紅（本次新增的守門確實守得住回退）。

## 2026-09-09（同日修正之二）`market_daily` 宇宙：代號型態由白名單改成**黑名單**，`nm` 升為主閘門

**症狀（獨立驗收抓到，屬相對 `e96c5d8`（全收）的覆蓋率退步）**：上一節把代號型態當白名單
（`^(?:[1-9]\d{3}[A-Z]?|00\d{2,4}[A-Z]?)$`），會把**真的可以被持有的證券**擋在底表之外。
被擋掉的代號在前端會被呈現成「**查無此代號（已下市/停牌/代號有誤）**」，而不是「資料源不涵蓋」
——正是這個區塊當初要消滅的坑。

**證據（刻意不用 taiwan-flows 的 2,650 檔當測試集）**：那份母體是用幾乎同一把尺
（`build_meta.py` 的 `RE_STOCK`／`RE_ETF`）篩出來的，拿它驗本 regex 是**循環論證**，必然回報
0 誤擋。改用 **postmkt 自己 `data/postmkt.json` 各區塊（`lending.rows`／`oddlot`／`daytrading`／
`blocktrade`／`margin`／`short_balance`）代號的聯集共 2,284 檔**當回歸母體，舊規則誤擋 **7 檔**：

| 代號 | 名稱 | 類別 | 佐證 |
|---|---|---|---|
| `910322`／`910861`／`911868`／`912000` | 康師傅-DR／神州-DR／同方友友-DR／晨訊科-DR | 存託憑證 | 都在 `lending.rows` 且 `n` 非空（`n` ＝ `nm.get(c,"")`，非空即證明在 `nm` 內）、`px` 來自餵給 `build_market_daily` 的同一份 `price_rows` |
| `01002T`／`01004T` | 土銀國泰R1／土銀富邦R2 | REIT 受益證券 | 在 `oddlot`；另 2026-09-09 直打 FinMind `TaiwanStockPrice&data_id=` 2026-09-08 確認**有價**（13.02／10.04），且在 `TaiwanStockInfo` 內（`industry_category` ＝「受益證券」） |
| `2887Z1` | 台新新光己特 | 雙字元後綴特別股 | 在 `oddlot`；同上實打有價（22.2）、在 `TaiwanStockInfo` 內。同一檔金控的 `2887F` 卻通過白名單——**規則本身的破口** |

**修法**：`nm`（`TaiwanStockInfo`）升為**主閘門**，代號型態只當**黑名單**。

- **體積本來就是 `nm` 解決的**：45,675 → ≤3,147 這一刀是它砍的，代號型態不需要、也不應該
  當白名單。
- **黑名單仍然必要（`nm` 單獨當閘門不夠）**：2026-09-09 拉 `TaiwanStockInfo` 全表實測，
  3,147 檔裡混了 `industry_category` 為「所有證券」的**權證 36 檔**、**ETN 48 檔**
  （`industry_category` ＝「ETN」**28**＋「指數投資證券(ETN)」**20**；**2026-09-09 就地更正：
  原文寫成「20＋28」，兩個數字對調了，總數 48 無誤——本次重新匿名拉 `TaiwanStockInfo` 全表
  逐項計數覆驗，且同檔「同日修正之三」那段本來就是對的**）、以及 `Index`／`大盤` 的
  **產業別／指數偽代號 32 筆**
  （`TAIEX`／`TPEx`／`Semiconductor`…）。其中權證 `710553` 實打 2026-09-08 在
  `TaiwanStockPrice` **有價**（0.46）→ 真的會漏進來。
- **新規則**（`build_postmkt.py`，grep `RE_MARKET_EXCLUDE`）：
  - `RE_MARKET_CODE = ^\d[0-9A-Z]{2,7}$`（數字開頭的英數＝擋掉 `TAIEX` 那類偽代號）
  - `RE_MARKET_EXCLUDE = ^(?:0[2-9]\d{3}[0-9A-Z]|7\d{4}[0-9A-Z]|\d{6}U)$`
    （6 碼且首兩碼 `02`–`09` ＝ ETN 與上市權證；`7` 開頭 6 碼 ＝ 上櫃權證，含 `73107P`；
    `\d{6}U` ＝ 帶 U 的 ETN 寫法。**刻意不含 `00`（ETF：`0050`／`006201`／`00637L`）與
    `01`（REIT：`01002T`）**）
  - 條件順序改成 `c not in nm or not RE_MARKET_CODE.match(c) or RE_MARKET_EXCLUDE.match(c)`
- **取捨方向固定**：寧可多放幾檔（多幾十列、不到 1KB），不可少放一檔（少放＝使用者的持股
  從底表消失，並被誤述為「查無此代號」）。
- **新舊規則對 `TaiwanStockInfo` 全表逐檔對跑**：新規則多放行 **34 檔**＝存託憑證 25＋
  受益證券 8＋`2887Z1` 1，**沒有任何一檔由通過變成被擋**（零回歸）。

**⚠ 已知代價，需前端配合（管線端不打算解決）**：**ETN 是可以被持有的證券**（`nm` 內 48 檔，
FinMind 實際代號是 `020041`／`02001L` 這種**不帶 U** 的寫法——2026-09-09 逐檔實打
`TaiwanStockPrice` 確認，上一節寫的「ETN ＝ 6 碼＋U」只對其中一種來源的寫法）。本次依既有
決策把 ETN 排除，於是持有 ETN 的使用者在前端會看到「查無此代號」，而該文案語意是
「已下市／停牌／代號有誤」——**與事實不符**。管線端無法區分「不在底表」與「不存在」，
**前端必須另備「資料源不涵蓋」的說法**（前端階段處理；本次未動 `index.html`）。
若日後裁定 ETN 應納入底表，只要把 `RE_MARKET_EXCLUDE` 的 `0[2-9]` 改成 `0[3-9]`、拿掉
`\d{6}U` 即可（權證仍擋），代價約 +48 列／+1.3KB。

**體積與宇宙重新估算（取代上一節的 2,600–2,950 檔／1.70–1.76MB）**：以 CI run
`34317606227`（`c44937b`，build 步驟 success）的**真實建置**為基準——宇宙 2,724 檔、
全檔 **1,707,249 bytes**。新規則多放行的 34 檔中，逐檔實打 `TaiwanStockPrice`
（2026-09-08）確認**有 12 檔當日有列**（`01001T`／`01002T`／`01004T`／`01007T`／`01009T`／
`2887Z1`／`910322`／`910861`／`911608`／`911622`／`911868`／`912000`），其餘 22 檔當日無成交。
故**同一天同一份輸入下的預測**：宇宙 **2,736 檔**、全檔約 **1,707,600 bytes**
（12 列 × 約 25–30 B，`json.dumps(separators=(",",":"))`）。日常區間：宇宙 **2,700–2,800 檔**、
全檔 **1.70–1.72 MB**（10^6 進位；DR／REIT 有無成交每天不同，其餘區塊本來就有逐日變動）。

**必修 2：文件與程式不符（本次一併修）**：`README.md` 與 `CHANGELOG.md` 上一節原寫
「唯一放寬處是……單一字母後綴（特別股／**存託憑證**，例如 `2887Y`）」——**`2887Y` 這個代號
根本不存在**（2026-09-09 實查 `TaiwanStockInfo` 3,147 檔零命中，同一檔金控現存的是
`2887F`／`2887Z1`；2026-09-09「同日修正之三」再次以全表覆驗，結論相同）——它既不是特別股的例子、
更不是存託憑證的例子，正確的單字母後綴特別股實例是 `2887F`；
真正的存託憑證 `91xxxx` 在該版規則下**全部被擋**；`README.md` 的「個股＋ETF 全保留」也不成立
（DR／REIT／雙字元後綴特別股當時全被擋）。兩處已改寫，錯誤敘述在上一節留有就地註記。

**測試**：
- `test_market_daily_universe_keeps_dr_reit_and_preferred_shares`：7 檔誤擋案例＋`2887F` 對照組
  逐檔釘住必須在宇宙內。
- `test_market_daily_universe_excludes_warrants_and_etn`：`030018`／`715001`／`710553`／`73107P`
  （權證）、`020019U`／`020041`／`02001L`（ETN 兩種寫法）、`TAIEX`（偽代號）必須被擋——
  **fixture 把它們全部放進 `nm`**（因為真實 `TaiwanStockInfo` 就是這樣），所以擋下它們的
  必然是黑名單而不是 `nm` 閘門。
- `test_market_daily_universe_gate_is_stock_info_then_blacklist`：證明 `nm` 是主閘門
  （`7654` 加進 `nm` 就會收），以及「不在黑名單的新型態一律放行」（`1234X9`）。
- `test_market_daily_universe_no_false_reject_on_real_postmkt_corpus`：以 repo 內
  `data/postmkt.json` 各區塊代號聯集（2,284 檔）當回歸母體，斷言**形狀閘門一檔都不擋**，
  被擋的只能是黑名單命中的商品類。

**`lending` 逐位未受影響**：`git diff` 顯示本次改動全部落在模組層 regex 定義與
`build_market_daily()` 內（`build_lending()`／`stock_names()` 一行未動）；另以同一份 fixture 跑
改前（`c44937b`）／改後，`PYTHONHASHSEED` 取 0／1／2 各一次，`lending` 輸出（列序以代號排序後）
**逐位相同（751 bytes）**。

**突變測試（自測，五種都會紅）**：①`market_daily` 移到 `out` 第一個 key → 2 紅；
②`rows_out[:TOP_N]` → 7 紅；③拿掉宇宙過濾 → 5 紅；④拿掉基準日過濾 → 1 紅；
⑤`RE_MARKET_CODE` 退回舊白名單 → 6 紅（新增的宇宙守門確實守得住回退）。

## 2026-09-09（同日修正）`market_daily` 宇宙收斂：`TaiwanStockPrice` 單日就含 4.5 萬列權證

**症狀**：帶真實 `FINMIND_TOKEN` 的第一次真實建置（CI run `34315933248`，ref 為本分支，
build 步驟 success）輸出 `data/postmkt.json` **2,719,486 bytes**，而 main 上同期檔案約
1,652,000 bytes ——實際增量 **+1,067,000 bytes（+65%）**，與下一節估算的 +56KB／+3.4% 差 19 倍。

**成因（已判定：非重複列，而是宇宙本身就含非個股商品）**：

- 同一份 log 印出 `TaiwanStockPrice -> 45675 筆`（`fetch_daytrading()` 的 print）。台股權證／ETN
  數以萬計，**FinMind `TaiwanStockPrice` 單日全市場切片本來就包含它們**；同 log 的
  `TaiwanStockInfo: 3147 檔對照` 則只有 3,147 檔 —— 兩者差的 4 萬多列就是權證等非個股商品。
- **不是「抓了多天」造成的重複**：`r_price_lend` 只會是 `fetch_daytrading()` 內
  `api_get("TaiwanStockPrice", start_date=d, end_date=d)` 的結果，或 `main()` 內同樣
  `start_date=end_date=lend_date` 的單日查詢（`build_postmkt.py` 該兩處），而 `src/fmclient.py`
  的 `api_get()` 是單次請求、沒有分頁也沒有日期迴圈。算術也對不上：`45675 / 2650 ≈ 17.2`，
  而回退上限只有 5 天。**每列約 23.4 bytes ×45,675 ≒ 1.07MB**，與實測增量相符 →
  45,675 列**全部**進了 `market_daily.rows`。
- 上一節的體積估算方法本身沒錯（拿 taiwan-flows 2,650 檔重建同形狀區塊），**錯在程式的宇宙
  從來就不是那個母體**——估算與實作用了不同的宇宙，才會差 19 倍。

**修法（沿用家族既有機制，不自創）**：`build_market_daily()` 的宇宙改成
**當日 `TaiwanStockPrice` ∩ `TaiwanStockInfo`（本管線既有的 `nm`，3,147 檔對照）
∩ `RE_MARKET_CODE`**。`RE_MARKET_CODE` 沿用 taiwan-flows `src/build_meta.py` 的母體定義
（`RE_STOCK`／`RE_ETF`）＋`pipeline.build_rows()` 的「只收母體，排除權證等」，唯一放寬處是
一般股 4 位數後允許單一字母後綴（特別股，例如 `2887F`）。另加「只留基準日那列＋依代號去重」
（列有 `date` 才比對），防日後改成多日切片時把不同天的同一檔重複寫進來。

> **⚠ 本節這段修法在同日被下一節推翻（見「同日修正之二」）**：把代號型態當**白名單**會誤擋
> 存託憑證／REIT／雙字元後綴特別股。上面原文寫的「單一字母後綴（特別股／**存託憑證**，例如
> `2887Y`）」有兩個錯：①**`2887Y` 這個代號根本不存在**（2026-09-09 實查 `TaiwanStockInfo`
> 3,147 檔零命中，同一檔金控現存的是 `2887F`／`2887Z1`）——所以它既不是特別股的例子、
> 更不是存託憑證的例子，正確的單字母後綴特別股實例是 `2887F`；②真正的存託憑證是
> `91xxxx` 六碼，在該版規則下**全部被擋**。原文已就地改為 `2887F`，錯誤敘述保留在此註記中。

- **ETF 完整保留**（這個區塊存在的唯一理由就是全市場覆蓋，不是為了縮小體積）：`00` 開頭含字母
  後綴（`00637L`／`00981A`）全在母體內，測試逐檔釘住。權證／ETN 排除。
- **健全性觀測**：建置時印 `market_daily：宇宙 N 檔（TaiwanStockPrice M 列、TaiwanStockInfo K 檔對照）`，
  低於 `MARKET_DAILY_MIN_ROWS`（2000）另印警告但不中斷（有資料比沒資料好，但要看得見）。
- **體積重估（估算，非真實建置產出）**：以 taiwan-flows `data/daily/20260907.json` 的 2,650 檔
  重建同形狀區塊 → 區塊 raw **53,511 B**（每列 20.19 B）／gzip 16,891 B；併進現行
  `data/postmkt.json`（1,652,453 B）後 raw **1,705,980 B（+3.24%）**、gzip 269,942 → 287,509 B。
  宇宙若到 2,950 檔則區塊約 59.6KB。**對真實建置的預測**：`market_daily` 約 **2,600–2,950 檔**、
  區塊 **53–62KB**，全檔約 **1.70–1.76MB**（其餘區塊本來就有逐日變動，故給區間）。
  真實建置落在 2.7MB 或 1.65MB 附近都代表修法沒生效。

**同批補上獨立驗收指出的 5 項必修**：

1. **檔頭契約守門測試**（原本 104 支測試對「把 `market_daily` 移到 `out` 第一個 key」**全數通過**）：
   新增 `test_output_head_contract_date_and_generated_at_first`，以離線 fixture 跑真正的 `main()`，
   斷言 `list(out)[:2] == ["date","generated_at"]`，並對 `json.dumps` 後的**前 2048 bytes** 跑與兩個
   消費端**逐字相同**的 regex（taiwan-flow-live-v2 `worker/src/index.js` 的 `extractHeadFields`＋
   `fetchStatusHead(bytes = 2048)`、claude-harness `tools/freshness_watchdog.py` 的
   `HEAD_BYTES = 2048`），比對結果須等於 `out["date"]`／`out["generated_at"]`。
2. **「不截斷、全市場」守門測試**（原本 fixture 只有 6 檔，遠低於 `TOP_N = 50`，
   「改成 `rows_out[:TOP_N]`」的突變**全數通過**）：fixture 補到 **67 檔（> TOP_N）**，
   `test_market_daily_is_not_a_ranking_no_truncation` 斷言 `len(rows) == 宇宙檔數`（不是 `> 0`），
   並另有一支跑完整 `main()` 的版本。
3. **`docs/date-semantics.md` 補 `market_daily.date`**（該檔是跨五站唯一對照表）：其值＝
   `lending.date`（`lend_date`），**與最上層 `date`（各段取 max）語意不同、值可能不同**，
   消費端一律讀區塊自己的 `date`。
4. **`README.md` 的「（見「外部消費者」）」指向不存在的章節**：改成明寫該契約本身（兩個消費端、
   Range 檔頭 2048 bytes、regex 撈第一個 `date`／`generated_at`、守門測試名稱），並指出它與
   `CLAUDE.md`「不可破壞的約定」第 7 條屬同一組跨 repo 依賴——**第 7 條只寫了 Worker 輪詢
   raw main 鏈式觸發下游，沒有涵蓋這條檔頭契約**。
5. **`lending.foreign_vol` 與 `market_daily.f` 的刻意不一致（本節即為書面紀錄）**：
   `build_lending()` 對法人資料**沒有**日期守門（無條件用 `inst_by_c`），`build_market_daily()`
   有（法人資料日 ≠ 基準日 → `f`／`t` 整欄 `null`）。**所以法人資料落後的那一天，融借券 tab 會
   顯示某檔外資 +N 張，持股異動同一檔顯示「—」。這是刻意的（新區塊較嚴、寧缺勿混），不是 bug。**
   `build_lending` 的舊行為不改：它的欄位受「三處一致」約定與 parity 測試綁死，改它是另一件事。
   程式端 `build_market_daily()` docstring 亦有原地註解。

**`lending` 逐位未受影響**（本次未動它一行）：以同一份 fixture 跑改前（`e96c5d8`）／改後，
`PYTHONHASHSEED` 取 0／1／2 各跑一次，輸出（列序以代號排序後）逐位相同（2,447 bytes）。

**突變測試（自測，四種都會紅）**：①`market_daily` 移到 `out` 第一個 key → 2 紅；
②`rows_out[:TOP_N]` → 6 紅；③拿掉宇宙過濾（權證全收）→ 5 紅；④拿掉基準日過濾 → 1 紅。

## 2026-09-09 `postmkt.json` 新增 `market_daily` 全市場逐檔精簡區塊（管線階段）

入口站 `shihpc.github.io` 的「我的異動」要搬進本站成為新 tab，它需要**任一持股**的三個數字：
漲跌%／外資買賣超(張)／投信買賣超(張)。站內既有資料不夠：`diag.json` 只有 1200 檔（45.3%）
且無單日法人張數（只有 5 日合計 `f5`／`t5` 與連買天數）；`postmkt.json` 的 `lending.rows`
雖有 2232 檔法人張數，但**完全沒有漲跌%**，且宇宙是「有借券／融資融券活動」的聯集
（`codes = set(sys_bal) | set(otc_bal) | ...`），純現股會缺席。

**做法：讓 `postmkt.json` 自給自足，不新增對 taiwan-flows 的跨 repo 依賴。**

- **不擴大 `lending.rows`**：那是依借券餘額排序的排行，擴大宇宙會污染「融借券」tab，
  也會動到 `augmentLending()`／`_augment_lending()` 三處一致的約定與既有 parity 測試。
  改為新增**獨立區塊** `market_daily`（`build_postmkt.build_market_daily`）。
- **區塊名 `market_daily` 的理由**：它不是排行（其餘區塊都是），而是「全市場×單日」的
  逐檔底表；形狀與命名比照 taiwan-flows `data/daily/<d>.json` 的 `{date, cols, rows}`
  欄式二維陣列，跨站對應一眼看得出來。`cols` ＝ `["c","chg","f","t"]`。
- **零額外 API 呼叫**：漲跌%取自建置時已在手的全市場 `TaiwanStockPrice`
  （`r_price_lend`，與 lending 同基準日 `lend_date`），法人張數取自已抓的 `r_inst`。
  漲跌%算式與當沖 tab **共用同一個 `_chg_pct()`**（由 `build_daytrading` 原地抽出，
  行為不變），不各寫一份。
- **缺資料寫 `null`、不寫 0**（刻意與 `build_lending` 不同）：`build_lending` 的
  `inst_by_c.get(c, {"foreign": 0, ...})` 把「查不到這檔的法人資料」與「法人真的沒買賣」
  寫成同一個 0。這個 tab 要判讀的正是「有沒有異動」，**缺資料被呈現成無異動**就是入口站
  舊版踩過的坑（舊版只讀 `latest.json` 各榜前 30，911 檔達門檻者有 687 檔被寫成「無顯著異動」），
  故一律 `null`。法人資料日 ≠ 基準日時 `f`／`t` 全留 `null`（寧缺勿混，同 `dt_*` 的處理）。
- **`market_daily` 放在 `out` 的最後**：taiwan-flow-live-v2 的 Worker `/status` 對本檔走
  Range 只取檔頭（`fetchStatusHead`，預設 2048 bytes）再 regex 撈**第一個** `"date"` 與
  `"generated_at"`，新區塊插到那兩個 key 之前會讓它撈到錯的日期。程式該處有原地註解。
- **體積**（以 taiwan-flows 2026-09-07 全市場 2650 檔重建同形狀區塊估算，非真實建置產出）：
  區塊 raw 56,315 B／gzip 17,263 B；全檔 raw 1,651,880 → 1,708,211（+3.41%）、
  gzip 270,522 → 288,384（+6.60%）。
- **`lending` 逐位未受影響**：同一份 fixture 跑改前／改後（固定 `PYTHONHASHSEED`）逐位相同。
  順帶記下一個**既有、非本次造成**的觀察：`build_lending` 的 `codes` 是 `set`，
  借券餘額同值（例如都為 0）時列序會隨 `PYTHONHASHSEED` 變動——舊版自己跑兩次不同 seed
  也會不同。不在本次範圍，未動。

**本階段只做 Python 管線＋離線測試，未碰 `index.html`**；「持股異動」tab 另案。
新增測試 5 支於 `tests/test_postmkt_build.py`（形狀／漲跌%與當沖同算式／缺法人為 null 不為 0／
資料日不一致留空／不影響 lending）。

## 2026-09-07 個股摘要側欄 v1（批次三 #15 後半）

批次三 #15 的完成判準是「URL 狀態（hash 路由）→ 個股摘要側欄 v1（摘要＋跨站深連結，**不重抓**）」，
hash 路由那半已於同日先行（commit 9812437），本次補上側欄。

**入口**：個股列表的代號旁多一個 `▤` 小鈕（`stkBtn`，掛在共用 `nameCell` 與選股／分點／持股診斷三處），
**不奪走任何既有互動**——融借券點列本體照樣展開明細、選股 tab 的 Yahoo 連結照樣可點、持股診斷卡標題照樣開合
（兩個外層 `.clk` 處理器加了「點到 `[data-stk]` 就讓路」的守衛）。分點「單點」結果的鈕掛在名稱欄而非代號欄，
因為代號欄是 `.mtable-s2` 的 62px 凍結欄（`nowrap`+`overflow:hidden`），塞進去會被裁掉。

**內容**：只讀**已在記憶體**的資料集，**開側欄不發任何網路請求**（Playwright 監看 `page.on('request')`
實測新增請求數＝0）。段落＝報價／診斷素材庫（價量・籌碼・基本面）／融借券整合／當沖排行／融資排行／
短部位排行／鉅額／零股盤中盤後／主動ETF 加減碼與持有／分析師預估，**每段自帶自己的資料日**
（各 dataset 的 date 本來就會不同，見 `date_mismatch`）。未載入的資料集整段不出現、不為此補抓；
`stkOpen()` 刻意只重繪側欄而非呼叫 `render()`（`render()` 會替當前 tab 觸發 `ensure*()`）。

**跨站深連結**（純導覽 `<a target="_blank" rel="noopener">`，不 fetch，**故不需新增 CSP `connect-src`**）：
只用 2026-09-07 curl 線上 index.html 實查確認支援的格式——taiwan-stock-news 有 hash 路由，
`#tab=track&code=`／`#tab=news&q=` 可用；**taiwan-flows 與 taiwan-flow-live-v2 全檔 grep
`location.hash` 零命中＝沒有 hash 路由**，故只連首頁並在說明列註明「需自行搜尋該檔」，
不編造不存在的深連結格式。另附 Yahoo 技術分析與三條本站 hash 深連結（融借券／持股診斷／分點）。

**URL 狀態**：新 hash key `stock=`，**刻意與既有 `code=` 分家**——`code=` 的語意已被 lending（展開列）／
broker（查詢 id）／diag（聚焦持股卡）三個 tab 各自佔用，而側欄跨 tab 都能開，混用會讓同一把 key 有兩種意思；
兩者可並存（例 `#tab=lending&code=2330&stock=2454`）。讀入同樣白名單＋型別檢查（4–6 位大寫英數），
寫出走 `history.replaceState`（實測開關側欄 `history.length` 不變）。ESC 與點遮罩可關閉；
本站深連結不帶 `stock=`，`applyHash` 因此順帶關閉側欄。持股清單絕不進 hash 或任何請求（約定 6 不變）。

驗收（Playwright 本機 `http.server`）：13 tab 逐一點擊 console error 0／pageerror 0；開側欄新增請求 0；
375px 六個 tab `scrollWidth <= innerWidth`；股名／產業名注入 `<img src=x onerror>` 後 `window.__xss`
未定義、側欄 `<img>` 數 0、以字面文字顯示。

## 2026-09-07 持股清單匯出／匯入／清除（批次三 #2）

持股診斷 tab「我的持股」區塊新增三個按鈕（`index.html` 的 `diagInputHtml`），**全部在本機瀏覽器完成、
不送往任何網路端點**（CLAUDE.md 約定 6；Playwright 監看全部 request 的 URL／body 無持股代號）：

| 按鈕 | 做法 | 程式 |
|------|------|------|
| ⬇ 匯出 | `Blob`→`<a download>`，檔名 `pm_holdings_YYYYMMDD.json`，內容 `{schema:"pm_holdings/1", exported_at:ISO, holdings:[{c,sh,cost}]}` | `holdExportPayload`／`holdExport` |
| ⬆ 匯入 | `<input type=file>` 讀本機檔 → `holdParseImport` 純函式嚴格驗證（頂層物件、`schema` 必等於 `pm_holdings/1`、`holdings` 為陣列、每筆 `c` 4–6 位英數、`sh`／`cost` 為 null 或 ≥0 有限數、代號不重複）；任一不合即整檔拒絕、顯示原因、**既有清單不覆蓋**；成功則取代清單並立即重繪 | `holdParseImport`／`holdImportFile` |
| ✕ 清除 | `confirm()` 後清空 `pm_holdings`（取消不動） | click handler `[data-hold-clear]` |

順手修：持股表 5 欄在 375px 超寬（既有問題，拿掉新按鈕列仍溢出），包一層 `overflow-x:auto`。
Playwright 驗過：假持股→匯出（攔 download 讀內容）→清除→匯入同檔恢復且 diag 卡片重繪；六種壞檔
（schema 錯／代號含 `<`／非 JSON／股數型別錯／頂層陣列／代號重複）皆顯示錯誤且原持股不變；pageerror 零。

## 2026-09-07 URL 狀態（hash 路由，批次三 #1）

原本無任何 hash／pushState 路由，重新整理一律回「摘要分析」。現在 `location.hash`＝
`#tab=<13 tab 之一>&code=<代號>&sub=<子分頁>`，只放非預設值（預設 insight 時 hash 為空）。
程式在 `index.html` 的 `// ---------- URL 狀態（hash 路由` 區塊：`parseHash`（白名單／型別檢查：
tab 必在 `TABS`、sub 必在該 tab 允許值、code 為 4–6 位大寫英數，非法值靜默退回預設）→
`applyHash`（載入與 `hashchange` 時套進 state）→ `currentHash`／`syncHash`（每次 `render()` 末尾
以 `history.replaceState` 寫回，不塞歷史堆疊、不觸發 hashchange）。

| tab | 子狀態 | 行為 |
|-----|--------|------|
| oddlot | `sub=intraday\|after` | 盤中／盤後子分頁 |
| broker | `sub=branch\|stock\|list`＋`code=` | 有 code 無 sub 視為股票走「個股」；查詢框預填 `state.bkPending`，`state.pm` 就緒且有 FinMind token 才自動送出一次（無 token 只預填、不 alert） |
| lending | `code=` | 展開該檔明細（`state.openLend`） |
| diag | `code=` | 在持股→展開該卡並捲到位（入口站「我的異動」連 `#tab=diag&code=<代號>`）；不在持股→提示＋預填新增欄，不炸。持股清單本身絕不進 hash |

與批次二懶載相容（切到需要資料的 tab 仍由 `render()` 觸發 `ensurePm()` 等）。Playwright 驗過：
`#tab=lending` 直落借券且表格有資料、`#tab=broker&code=2330` 帶入並送出（FinMind mock）、
`#tab=diag&code=2330` 聚焦／不在持股提示、切 tab 與子分頁 hash 更新且 reload 保留、`hashchange`＋
goBack、非法值退回預設、13 tab pageerror 零、375px 不溢出。

## 2026-08-30 自動彙總場補寫 `synthesis.model`（費用估算最後一塊缺口）

上一則記錄的「未補的一項」——`data/summary/*.json` 的 `synthesis` 只有 `{text, usage, via}`、
缺 `model`，導致前端 `sumResultHtml` 在自動場刻意不顯示彙總本身的費用估算——本次補齊。
**只動 `build_summary.py`，`index.html` 零改動**（前端本來就讀 `sy.model`，缺席才回空字串）。

**做法是把「這次實際呼叫用的 model」沿著兩條路徑帶回來，而不是在落地時寫 `SYNTH_MODEL`
字面量**——彙總有 batch 主路徑與同步回退兩條路，硬套常數等於再一次「從程式碼推論」：

| 位置 | 改動 |
|------|------|
| `call_claude_retry` | 成功與 `ok:false` 佔位一律回傳 `model`＝這次送出的模型 |
| `call_claude_batch` | 每筆成功結果附 `model`＝`reqs[cid]` 該筆送出時用的模型（逐筆各自記） |
| `main()` 彙總段 | `write_output` 的 payload 加 `"model": synth.get("model")`，取自 synth 本身 |

`six[]` 原本就有 `model`（前端 `s.model` 早已可用），本次兩路回傳的 `model` 展開後為
**同值覆蓋**（`reqs[f"s{i}"]` 與 `jobs[i]` 是同一個 `model` 變數），既有欄位值不變。
`synthesis` 也只新增 `model`，`text`／`usage`／`via` 原樣。

寫進去的字串是**送出請求時用的模型別名**（`claude-opus-4-8`／`claude-sonnet-5`），
不是 API 回應裡可能被解析成帶日期版本的 `message.model`——因為前端 `INSIGHT_PRICES`
以別名為鍵，寫回帶日期的 id 會讓 `insightCostText` 靜靜回空字串。新增測試
`tests/test_summary_model_field.py` 有一條就在守這件事（比對 `SYNTH_MODEL`／
`SUMMARY_MODELS` 是否都在 `index.html` 的 `INSIGHT_PRICES` 鍵集合內）。

未觸及 `gather_*`（index.html gather 的 Python 移植副本）與 `SYS_*`（唯一事實來源＝
index.html），三站同步約定不受影響。

## 2026-08-30 「本次 API 費用估算」補到摘要分析其餘場次（三站）

2026-08-27 首次上線的費用估算只掛在**單發**摘要分析（postmkt `691226a`／
taiwan-flow-live-v2 `737d9b2`／taiwan-stock-news `04c4d78`，當時明記「其餘場次未加」）。
本次補齊，**全部重用既有的三站同步函式 `insightCostText`，未產生任何變體**：

| 場次 | 位置 | 本次 |
|------|------|------|
| 單發摘要分析 | 三站 `insightHtml`／`renderInsight` | 08-27 已有 |
| 雲端歷史（單發存檔） | 三站 `cloudHistSectionHtml` | **補上**（`entry.model`＋`entry.usage` 皆在） |
| 彙總場 3 份原始分析 | postmkt `sumResultHtml` 的 `six[]` | **補上**（`s.model` 在 JSON 內） |
| 彙總場的彙總本身 | postmkt `sumResultHtml` 的 `synthesis` | **手動場補上**；自動場見下 |
| 持股診斷 AI 解讀 | postmkt `diagCardHtml` | **補上**（`ai.model`＋`ai.usage` 皆在） |

**未補的一項，照實記錄**：`data/summary/*.json`（GitHub Actions 自動彙總場）的
`synthesis` 只有 `{text, usage, via}`、**沒有 model 欄**。彙總模型雖在程式碼裡固定是
Opus 4.8，但那是「從程式碼推論」而非資料本身，硬套等於顯示一個猜的數字，故
`sumResultHtml` 在 `synthesis.model` 缺席時讓 `insightCostText` 回空字串、**寧可不顯示**。
要補齊需 `build_summary.py` 的 `write_output` 一併寫入彙總模型（本次未動 Python）。
手動彙總場已改成落地時寫入 `synthesis.model`（新增常數 `SUM_SYNTH_MODEL`，同時是
`runSummary` 呼叫點的事實來源，取代原本寫死的字面量），故手動場即刻可見。

**`insightCostText` 本體唯一的改動＝batch 半價**：自動彙總場走 Message Batches，其 `usage`
帶 `service_tier:"batch"`，而 Batch API 是標準價的 50%（claude-api skill 定價表）。不處理的話
自動場的每一份原始分析都會**高估一倍**。故加 `const disc = usage.service_tier === "batch" ? 0.5 : 1`
一行；瀏覽器單發的 `service_tier` 是 `"standard"`，走 `disc=1`，**既有單發場數字逐位元不變**
（實測 Sonnet 5／輸入 10,000／輸出 2,000＝`US$0.0400（≈ NT$1.3）`，改動前後相同）。
三站該區塊改後 sha256 仍全等（`5139f23e…`），新增的雲端歷史片段
`${insightCostText(u, cur.entry.model)}` 三站亦逐字相同。

`INSIGHT_PRICES`／`USD_TWD` 本次未動（08-30 剛對齊）。經清點，各場次用到的 model id 只有
`claude-sonnet-5`（`SUM_MODELS`、單發下拉）與 `claude-opus-4-8`（彙總、單發下拉），
**都在價目表內**，無「表中沒有的 model」情形；表外 model 的現行行為（回空字串、靜默）未改。

## 2026-08-30 輪動雷達日頻 RRG 錨點標名碰撞避讓

`rrgdSvg` 的錨點與加選鏈標名原本一律固定偏移（x+7、y−6），零碰撞偵測——點密集日會互相重疊，
只能靠 hover 兜底（README 原「未解／待觀察」條）。本次改為候選位搜尋：每個頭點一圈 8 個候選位
（第一個候選位在 gap=3 時恰為舊版的 (x+7, y−6)，故不擁擠時外觀不變），撞光再跑 gap 12/22/32
外三圈共 32 個，取第一個零重疊處；全撞則放在**加權重疊面積最小**處（`ovlp()` 算的是重疊面積
而非布林，就是為了讓 fallback 能挑最小者），全出界才夾回畫布內。**不省略任何標籤**——錨點與
加選鏈都是使用者主動要看的，靜默消失比疊放更糟。佔位權重＝當日成交額（`j.chains[nm].amt[t]`，
正規化 0~100），擁擠時優先蓋掉小鏈而非龍頭；優先序＝**加選鏈 → 錨點（成交額遞減）**，
加選是使用者主動點的故優先保障。標籤改為統一畫在所有頭點之上並加 `pointer-events="none"`，
不再遮住頭點的 hover `<title>`。

演算法移植自 taiwan-flow-live-v2 `index.html` 的 `ovRrgHtml` 標籤段。移植時重新對應三處語意：
①本頁頭點固定 r=5（盤中版是可變泡泡半徑）②權重改用成交額（盤中版用成交佔比）③強制標名族群＝
加選＋錨點（盤中版是錨點／改善象限／位移異常）。差異夠大，**兩邊刻意不登記為「改一邊要同步
另一邊」的跨站同步函式**，只在各自程式碼加互相引用的註解。

**量測**（臨時 Node 腳本抽 `index.html` 的 `rrgd*` 視覺層離線跑，未入 repo；序列取
taiwan-flow-live-v2 `data/chain_daily/series.json`，264 個可顯示交易日 × 15 個標籤＝3,960 個，
加選情境固定取當日成交額第 11~15 名）：

| 指標 | 改動前 | 改動後 |
|------|-------|-------|
| 標籤矩形兩兩重疊配對數 | 719 | **0** |
| 有重疊的標籤佔比 | 28.2%（1,117／3,960） | **0%** |
| 跑出畫布的標籤數 | 31 | **0** |

位置擾動：83.6% 的標籤與改動前逐位元相同，99.6% 落在第一圈（離頭點 ≤18px），只有 17 個
（0.4%）走到外圈，最遠一次位移 38px；加權疊放 fallback 全期間未觸發。優先序不變式亦逐日
驗過：314 組「舊版會相撞的 加選×錨點」配對中，沒有任何一組是錨點佔住位置而把加選擠開
（5 組表面例外經逐筆歸因，均為加選被**更前序的加選**擋住，非錨點所致）。

改動全部落在 `rrgdSvg` 的標籤輸出段，`RRGD-PURE-BEGIN … RRGD-PURE-END` 區塊逐位元未動
（raw 與去註解後 sha256 前後相同），故不觸發與 `taiwan-flow-live-v2/backtest/
run_rrg_daily_axes.py` 的前後端座標對拍不變式，無須重跑對拍。

## 2026-08-30 輪動雷達「動能領先」更名為「相對強度領先」＋三站 INSIGHT_PRICES 對齊

**UI 更名**：承接同日排序鍵改動（見下一則），領先象限候補清單的排序已由 RS-Momentum 改為
RS-Ratio，「動能領先」四個字與排序不符（momentum vs level），故標籤改為
**「相對強度領先（領先象限）」**。改動點只有 `renderRrgd` 的 `sec(...)` 一處（`index.html:1762`）
＋同段程式碼註解；「資金剛輪入（改善象限）」的名稱與排序（RS-Momentum）維持不變。
README 輪動雷達段的口徑敘述同步更新。

**INSIGHT_PRICES 三站對齊**：`claude-sonnet-5` 的價目在 postmkt 已由 `[3,15]` 更正為
`[2,10]`，但 taiwan-stock-news 與 taiwan-flow-live-v2 仍是 `[3,15]`（費用估算高估約 50%），
本次補齊。三站該常數逐字一致（sha256 比對），`insightCostText` 本體未動。同批把該區塊註解
「Sonnet 5 於 2026-08-31 前有 intro 價 $2/$10，此處採標準價 $3/$15」除鏽——該敘述與現值
`[2,10]` 自相矛盾且次日到期，改為敘明 claude-api skill 定價表（快取日 2026-06-24）所列現行價
Opus 4.8 $5/$25、Sonnet 5 $2/$10。`claude-opus-4-8`（`[5,25]`）與 `USD_TWD`（31.5）
三站原本即一致，無其他欄位差異。

## 2026-08-30 輪動雷達「動能領先」排序改用 RS-Ratio

「動能領先（領先象限）」候補清單原依 RS-Momentum 遞減排序，改為依 RS-Ratio 遞減。
理由有二：(1) 語意——該清單要表達的是相對強度的**水準**，RS-Momentum 是水準的變化率；
(2) 回測旁證——taiwan-flow-live-v2 `backtest/report_chain_overlap.md` **§2.5**（§5.3 複述）記載，
同一套橫斷面排序下 RS-Momentum 水準六種切法 6/6 為負（平均 -0.238%）、RS-Ratio 水準 6/6 為正
（平均 +0.156%）；純動能（過去 L 日超額報酬）18/18 點估計為正、4/18 分塊 CI 顯著則是 **§2.4**
（§5.3 一併複述）。**該報告自陳 CI 全跨 0（§2.5 表下方「分塊 CI 不跨 0 的格子數：0 / 12」）、
只是方向線索不是可上線結論**；且 §2.5 量的是「全 47 條鏈橫斷面排序、取前後 20%」的 T+3 多空
價差，與本清單「先過 N=3 持續性、只留領先象限的鏈，再排序」不是同一個構造，該節數字不能直接
推到象限內排序——故主要依據是 (1) 的語意，(2) 僅為方向旁證。本次只調整排序鍵，不改軸定義、
不改象限判定、不加任何買賣建議語氣。

實作：`rrgdPersistList` 新增 `sortKey` 參數（`RRGD_SORT_RATIO`／`RRGD_SORT_MOM`），
「資金剛輪入（改善象限）」維持 RS-Momentum；清單說明列的排序文字改為逐清單標示。
postmkt 無 RRG 後端實作（座標公式正本在 taiwan-flow-live-v2 `backtest/run_rrg_daily_axes.py`，
該處無此清單排序），故本次為單邊改動。UI 標籤「動能領先」暫未更名。

## 2026-08-29 彙總分析 6→3 份＋自動場改走 Message Batches（＋三項小改）

commit `3617f69`／`ef9c2d4`／`09ac097`（摘要與彙總）、`9f49344`（no_wait）、
`9a161ee`（頁尾版本）、`f2a7d65`（主動ETF）。

| 改動 | 內容 |
|------|------|
| 摘要 6→3 份 | 每頁由 2 次獨立分析（Sonnet5-A/B）減為 1 次，共 3 份；`MIN_OK_FOR_SYNTH` 3→2；彙總 SYS 的共振強度口徑 N/6→**N/3**（`index.html` `SUM_SYS_SYNTH` 與 `build_summary.py SYS_SYNTH` 同步）。手動場執行鈕文案一併由「6+1 次呼叫」改「3+1 次」 |
| 自動場改 Message Batches | `build_summary.py` 新增 `call_claude_batch`：摘要與彙總都以 batch 送出（**半價**），am 期限 25 分／pm 180 分；逾時或單筆失敗**逐筆同步回退**至 `call_claude_retry`。另加全場時間預算折算，避免撞上 `summary.yml` 的 240 分 timeout |
| `summary.yml` 加 `no_wait` | `workflow_dispatch` 新增布林輸入 `no_wait`（→ `--no-wait`），跳過資料齊全輪詢閘門，供測試與補跑；**週末假日也會照跑**，正常排程不受影響 |
| 頁尾顯示站台版本 | footer 加 `#siteVer`＋`loadSiteVer()`：打 `api.github.com/repos/shihpc/postmkt/commits/main` 取 main 最新 commit 短碼與時間，存 sessionStorage `pm_site_ver`；任何失敗一律靜默隱藏。四站（本站／live-v2／flows／news）同步但**非逐字**，差異見 CLAUDE.md 約定第 2 條 |
| 主動ETF比較 4→6 | 同時勾選上限由 4 檔放寬為 6 檔 |

同批曾試「產出檔加 `code_version` 版本戳」（`5be7561`）後**整條 revert**（`bd88a1f`），
`data/summary/*.json` 無該欄——費用估算缺的 `synthesis.model` 改由 08-30 那則補齊。

## 2026-08-27 摘要分析顯示本次 API 費用估算（三站）

commit `691226a`（本站）／live-v2 `737d9b2`／news `04c4d78`。依回應 `usage` 與 model
估算單次費用，新增三站逐字同步的 `insightCostText`／`INSIGHT_PRICES`／`USD_TWD`
（**第五組三站同步函式**，見 CLAUDE.md 約定第 2 條）。當時只掛在單發摘要分析，
其餘場次由 08-30 那則補齊。

## 2026-08-12 新增第 13 個 tab「選股」（分析師預估 EPS 篩選）

動機＝富邦投顧「明年 EPS>50 找萬元股」報告的自動化重現。新管線 `src/build_screen.py` →
`data/screen/screen.json`：TradingView scanner 批次初篩（`earnings_per_share_forecast_next_fy>=20`，
server 端 filter，實篩 91 檔）→ 鉅亨網 `marketinfo.api.cnyes.com` 逐檔補 FactSet 共識
（多年度預估 EPS 高/低/均/中位＋分析師家數、目標價、券商評等；上市上櫃一律 `TWS:` 前綴，
節流 1.2s/檔，連續 10 檔全失敗才 abort 且 abort 不覆蓋舊檔）→ 合併 diag.json 的
pe/yoy/mom/rvs 欄。掛在 diag workflow 的 build_diag 之後（`continue-on-error: true`，
失敗不擋 diag 主產物；commit composite 加 `add_all` 容錯不存在路徑）。

前端 tab：`tbl()` 全欄排序、門檻鈕（明年 EPS ≥30/50/100，預設 50）、forward PER＝現價÷預估
EPS 自算、目標價中位與潛在漲幅。**年度欄錨定日曆年**（基準年＝資料日年份，今年/明年欄
分別取 est[Y]/est[Y+1]，缺該年度顯「—」）——初版曾用「逐列取最小年度＋欄頭取眾數」，
同一欄會混到不同年度（欄頭 FY25、2330 那格卻是 2026 值），驗收抓到後改錨定制。
門檻過濾口徑＝est[Y+1].mean 缺值 fallback TradingView feps。固定標注「FactSet（經鉅亨網）／
TradingView，預估值為券商共識非保證」。資料源皆非官方端點、無 SLA（Yahoo 2023 加 crumb
為前例），管線失敗時前端顯示舊檔或空狀態降級。離線測試 `tests/test_screen.py` 14 支
（fixture 免網路）；13 tab Playwright 零 console error、門檻筆數/PER/漲幅與 JSON 獨立重算零差異。

## 2026-08-11 新增第 12 個 tab「輪動雷達」（盤後日頻 RRG）

規格＝taiwan-flow-live-v2 `docs/rrg-daily-spec-20260811.md` §4 第三階段。軸與參數為該專案
第二階段定案：**B-ew**（價格版 RRG × 等權報酬）、z-score 窗 n=12、動能回看 k=10、候補清單
持續性 N=3；公式正本＝該站 `backtest/run_rrg_daily_axes.py` 的 `axis_systems`，前端
`RRGD-PURE` 區塊逐式重現並以 Node 對拍（抽 2026-08-11／2025-11-28／2026-04-13 三日 ×
47 鏈，最大絕對誤差 5.7e-14 < 1e-6）。資料源 `data/chain_daily/series.json`（594KB）走
`ensureChainDaily()` 懶載不進首屏。畫布純 SVG：47 鏈散點、成交額 Top10 錨點標名＋軌跡尾巴、
其餘淡化 hover 可見；日期可回看；候補清單「資金剛輪入」（改善）／「動能領先」（領先）
完整列出。文案全程描述語氣（該專案回測：前瞻超額六種切法 0/12 顯著，資料不支持任何
買賣建議），頁尾附回測依據、成員重疊揭露（一塊錢平均被算進 2.24 條鏈）與「盤中版 →」互連。
新鮮度：最後資料日落後今日 >3 平日顯示「資料未更新」；fetch 失敗／格式異常皆降級不壞整頁。

## 2026-07-28 彙總分析：`max_tokens` 8000 → 16000

前一批的空回應守門只讓「thinking 吃光額度」變成明確失敗＋retry，不降低發生率。實測 5 個時段
共 30 份子分析：**盤後分析 10 份裡有 6 份撞到 8000 上限**（4 份 text 全空、2 份文字被截短），
新聞晨報 1/10，即時類股動態 0/10（最多只用到 2,247 thinking token）——集中在 context 最大的
盤後分析（實測 `input_tokens` 7,774–7,923，新聞晨報 4,344–4,487、即時類股 1,803–3,267）。

Sonnet 5 已移除 `budget_tokens`（送出即 400），**無法單獨限制 thinking**，thinking 與回覆文字
共用同一份 `max_tokens`，所以只剩「拉高上限」或「降 effort」兩條路。選前者：`max_tokens` 是
上限而非預留額度、只按實際生成計費，而一份空白目前是燒 8000 token 換 0 字、加上 retry 等於
16000 換 0 字——**拉高上限比維持現狀更省**。降 effort 則是反方向（官方指引：推理不足應調高
而非調低），且會犧牲最複雜那頁的品質。16000 也是非串流請求的建議上限，不必改成串流架構。

三頁同調（即時類股動態用不到，調高對它零成本）；`effort` 維持 `medium`。三站 `callClaude`
逐字同步。`tests/test_summary_call.py` 新增斷言釘住 16000 與 `thinking.type=adaptive`。
`stop_reason` 已落進 `six[]`，之後若仍見 `max_tokens` 代表 16000 也不夠，屆時再考慮縮 context。

## 2026-07-27 彙總分析：空回應攔截 + 三條 SYS 規則放寬

- **修 bug：AI 空回應未攔截**。adaptive thinking 吃滿 `max_tokens:8000` 時回應只有 thinking block、
  沒有 text block，`callClaude`／`call_claude` 都把它當成功回傳空字串，以 `ok:true` 進彙總
  （2026-07-27 pm 場：6 份中 3 份 `output_tokens=8000`／`thinking≈8000`、`text` 為空，
  `ok_n=6` 通過 `MIN_OK_FOR_SYNTH=3` 檢查，彙總層只好自行宣告「本日 6 份中…為空白」）。
  現在空白（含全空白字元）視為失敗丟出：自動場交給既有 retry，仍空則落 `ok:false` 佔位；
  前端無重試故直接落 `ok:false`。回傳值一併保留 `stop_reason` 並寫進 `six[]` 供事後判讀。
  三站 `callClaude` 逐字同步（postmkt／taiwan-flow-live-v2／taiwan-stock-news）。
- **SYS 規則放寬三條**（原本模型在缺料時自行放寬、與 prompt 明文相牴觸，改為寫成明確規則）：
  `SYS_LIVE (7)` 個股成交量只出現在「個股盤中資金集中 前15」段的「量X張」、該段無資料時整段略過，
  故不硬性套用 1,000 張門檻，查不到量能者可入選但須標注「量能未知」；
  `SYS_NEWS (7)` 美股／晨報資料日與主資料日不同時，由「嚴禁跨日串連」改為可串連但須標注資料日
  （**USER prompt 需一併改**：原 `sumUserNews = sumUserPostmkt` 別名共用同一條「僅可單獨解讀，勿跨日
  比較」，會與放寬後的 SYS 打架；已拆成獨立模板，三份副本措辭一致）；
  `SYS_SYNTH (5)(6)` 彙總層同步鬆綁量能門檻與跨日禁令（新聞晨報資料日不受跨日限制）。
  `SYS_POSTMKT (7)(9)` **不動**——盤後分析頁本身有成交量資料，門檻與日期對齊維持原樣。
- 新增 `tests/test_summary_call.py`（10 支）：空回應／retry 行為，外加 SYS prompt 在
  `index.html` ↔ `build_summary.py` 兩份副本的逐字一致性守門（此路徑原本零測試覆蓋）。

## 2026-07-24 專案優化批次（三輪）

- cache.json（~3MB 增量快取）移出 git 改走 actions/cache；diag/mktbal 資料改懶載（首屏傳輸減半）；
  四 workflow 補 timeout＋失敗告警（開 issue）；日期 tab 落後計算改交易日（排除週末）；`.gitignore` 補齊。
- 抽共用 `src/fmclient.py`（FinMind api_get 統一重試，postmkt 從零重試變有重試）；
  SYS prompt 953 字三份複本去重（唯一事實來源＝`SUM_SYS_POSTMKT`）；requirements 鎖版本。
- postmkt.json 瘦身 2.42MB→1.57MB（lending 衍生欄改由消費端以 px 重建、當沖 by_ratio 停產）；
  抽共用 `src/twseclient.py`（全域節流，postmkt 的 TWSE 端點也納入）；pytest 測試上線（60+ 離線測試）；
  TWT72U 欄位改 fields metadata 動態定位；diag 回補窗常數集中（full/--sample 共用）；
  分點推估 3 併發；`_next_exdiv` 同日現金+股票合併改寫為順序無關；CSP meta 上線；
  commit/push 與失敗告警抽 composite action；日期 tab 快取可刷新；多項顯示小修
  （+0 不上色、stat 列各 tab 用自身資料日、新聞連結 scheme 過濾、診斷 AI 可中斷）。

## 2026-07-21 盤後批次改進四項（依 b-group-investigation 調查結果）

- **項5 ETF 持股加市值欄**：`renderAETF` 持股組合表新增「市值(億)」欄＝`stocks[code][3]/1e8`，
  section 註記「市值依 FinMind 揭露日、非即時」；缺值顯「—」。資料源 build_aetf.py 已補逐股 mv
  （v2 `src/build_aetf.py` `grab_holding()`），但 postmkt 讀 v2 raw latest.json，故要等 v2 排程
  重跑 build_aetf push 後該欄才有實值（在此之前一律「—」，屬預期）。
- **項8 大盤餘額只留金額**：`MKTBAL_PILLS` 由 4 pill（融資/融券/借券賣出/不限用途）縮為 2 pill：
  融資餘額（只 `margin_money` 金額(億)、拿掉張數）＋借券賣出餘額（只 `sbl_short_value` 金額(元)＋
  `mktNum` 千位點、拿掉股數）。融券/不限用途 TWSE/FinMind 官方無金額欄故不顯示；資料檔
  `market_balance_history.json` 欄位不動、僅前端不消費那兩項。
- **項9 融借券整合排行拆 TSE/券商兩區塊**：`index.html` 整合排行表把單一「借券餘額」欄組拆成
  「TSE餘額」「券商餘額」兩區塊各 餘額(張)/異動(張)/市值(億)/市值異動(億)，刪掉合計三欄
  （`plat_total*` 資料保留、摘要仍用不動）。後端 `build_postmkt.py build_lending()` 新增
  `sys_mv_chg`/`otc_mv_chg`（=異動張數×收盤價，同 sbl_short_mv_chg 近似法）寫入 row。
  （註：2026-07-24 瘦身後這批 `*_mv_chg`/`plat_total*` 改由前端 `augmentLending()` 重建，不再落地。）
- **項10 日期 tab 移最右＋文案**：TABS 陣列 `["dates","日期"]` 移到 `["diag","持股診斷"]` 之後；
  「自動產出」section 文案由「早場08:00／晚場22:00」更正為實際 cron「早場06:23／晚場22:47 台北」。
- **驗證**：本機跑 build_postmkt（3481 群創 sys_mv_chg=-376891/otc_mv_chg=109469 千元）＋瀏覽器 11 tab
  零 console error；大盤2pill、融借券兩區塊八欄無合計、ETF市值欄、借券賣出金額帶千位點、日期 tab 在最右皆實測。

## 2026-07-20 主動ETF tab 三項UI改進（純前端，`renderAETF` 內）

- **修「部分ETF點不進去」的bug**：根因是舊版 ETF 總覽表只在 `diff.etfs[code]` 有
  buy/sell（`n_buy`/`n_sell` 非0）時才把 ETF 名稱掛可點（`data-etf`），00981A 等
  當日無主動加減碼的 ETF（`n_buy=n_sell=0`）因此點不進去。改法：`ov` 每列一律
  可點，不再看 `hasDiff`；`state.openEtf` 展開區塊改成先看 `latest.etfs[code]`
  是否存在（持股一定有，只要 latest 載入成功），不再依賴 `diff.etfs[code]` 是否有值。
- **展開區塊重排**：「最新持股組合」（讀 `latest.json etfs[code].stocks`，dict
  `code→[股數,名稱,權重%]`，實測結構）移到「加減碼明細」**上方**，各自標資料日
  （持股＝`src_date`；加減碼＝`de.d0→d1`，該 ETF 若無 diff 條目則退回
  `diff.primary_date`）。無加減碼時顯示「今日無主動加減碼」而非空白兩欄。
- **次產業流向明細補 ETF 名稱**：`so.detail[].etf` 原本只有代號，改用
  `latest.etfs[code].name`（備援 `diff.etfs[code].name`）補上，呈現同
  `code`+`nm` span 樣式（跟個股欄一致）。
- 三項均已本機起 `python -m http.server` 跑 `index.html` 實測（00981A/00403A 兩種
  case＋次產業展開），全 11 個 tab 逐一點擊 console 零 error；未動
  `callClaude`/`mdToHtml`/`linkifyStocks` 等三站同步函式本體。
