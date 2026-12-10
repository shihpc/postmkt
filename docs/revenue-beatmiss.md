# 月營收 Beat／Miss（規格與驗收條件）

建立：2026-11-12。目標專案：`shihpc/postmkt`（`/home/claude/postmkt`，雲端 session）。
使用者需求：每月 11 日產出「上月營收 vs 預期」的比較，重點是 beat 與 miss 的公司，參考陸行之的月營收分析框架。

分三階段，**一次只做一階段**（鐵律 5）：

| 階段 | 範圍 | 狀態 |
|---|---|---|
| 一 | 資料管線：`src/build_revenue.py`＋輸入檔＋`revenue.yml`＋離線測試 | **完成（2026-11-12）**，結果見 §4 末 |
| 二 | 前端第 19 個 tab「月營收」 | **已上線（2026-11-12，commit `8d09c7e`）**；驗收條件 §5、結果見 §5 末；**使用者 2026-11-12 確認線上頁面看得到**；之後的調整見 §6 |
| 三 | 回測（beat／miss 公布後報酬）＋門檻校準 | **已實跑（2026-11-13）：判定「有回測支持」（僅 20 日粗分類）**；報告 `docs/revenue-backtest.md`；**使用者 2026-11-13 裁定標示維持原句、門檻不動** |

## 1. 鐵律 8 狀態（重要）

本分類（Beat／Miss／高預期仍 Beat／低預期仍 Miss）**沒有回測依據**。門檻只用 2026 年 7–10 月四個月試作校準
（對照陸行之公開點名的個案），樣本極小。

- 階段一只產生資料檔、**不在任何畫面顯示**；資料檔自帶 `label: "AI 研判，未經回測，非保證"`。
- **使用者裁定（2026-11-12）：無回測依據、同意標示「未經回測」先上線。** 階段二畫面須逐字標「AI 研判，未經回測，非保證」，
  並列入事後驗證（階段三回測）。
- 階段三回測結論出來前，不得拿掉「未經回測」標示。
- **使用者裁定（2026-11-13，看過回測報告後）：選項 A——畫面標示維持「AI 研判，未經回測，非保證」不動。**門檻維持 15／25（使用者未裁示更動，報告亦無更動依據）。回測結果（依預先登錄判準為「有回測支持」，僅限 20 日粗分類）見 `docs/revenue-backtest.md`；標示不因此更動，要改須使用者另行裁定。
- **使用者裁定（2026-12-10）：每月台北 1–11 日每天產出（未達五成也寫初版，`preliminary:true`），11 日後停止。** 月初提早時點無回測依據
  （回測進場點在 10 日期限之後），標示句不變。設計與限制見 §8。

## 2. 資料與口徑

- 營收：FinMind `TaiwanStockMonthRevenue`，逐檔查詢（`data_id`＋`start_date`），單位換算為**億元**。
  月份用回傳的 `revenue_year`／`revenue_month`（`date` 欄是公布月、晚一個月，不用）。
  全市場單次查詢（不帶 `data_id`）在 Sponsor 方案是否可行**未實測**，故不依賴。
- 股票池：`data/revenue/universe.json`（人工維護的科技／半導體次產業分類，一檔只屬一個次產業，避免加總重複）。
- 預期基準（優先序 A＝B > C；同檔同季以 `expect.json` 為準）：
  - **A** 公司法說財測（換算季營收中位數）、**B** 媒體引用且出處明確的外資預估（不收來源不明的「市場共識」）→ `data/revenue/expect.json`，人工維護、每筆附來源與日期。
  - **C** 模型：`(去年同季 × 上季年增率)` 與 `(上季 × 過去 4 年同季季增中位數)` 的幾何平均，再限制在上季的 0.75～1.30 倍。
    季增中位數**至少要 2 年有值**才採用；不足時只用趨勢項一項；兩項都算不出來＝無法建立預期，該檔列入 `missing`。
- **彭博共識不進本 repo**（repo 與 Pages 皆公開；使用者 2026-11-12 同意彭博層只走私下流程）。
  `expect.json` 不得填入彭博數值或由其推得的數值。
- 正常進度：過去 4 年同季「季內前 k 個月累計 ÷ 全季」的中位數（**至少 2 年有值，不足時用 `k/3`**），限制在 `k/3 ± 0.06`；季末月為 1。
- 驚喜% ＝ `季累計 ÷ (預期季營收 × 正常進度) − 1`。
  C 層在季內第 2、3 個月改算**當月增量**：修正後季預期＝`0.7 ×（前幾月累計 ÷ 前幾月正常進度）＋0.3 × 季初預期`，
  當月預期＝修正後季預期 ×（本月進度 − 上月進度）。A／B 層一律用季累計。
- 門檻：A／B 層 ±10%；C 層 ±15%；C 層且屬 `lumpy_sectors`（認列不穩）±25%。
- 預期高低：高＝預期年增 ≥50% 或預期季增 ≥15%；低＝預期年增 ≤−10% 或預期季增 ≤−10%；
  兩者同時成立時以預期年增 ≥50% 判高，否則判低。
- 次產業年增率：成分股當月營收加總 ÷ 去年同月加總 − 1；**只計入本月、去年同月、上月、去年上月四個月份都有值的成分股**
  （讓本月與上月的成分一致）；與上月年增率相差 ≥10 個百分點標「加速」、≤−10 標「減速」。
- 已知限制（階段二前端讀 `index.json` 前要處理）：目錄內沒有任何月檔時 `index.json` 會是 `{"months":[],"latest":null}`。
- 已知限制：C 層的「預期高低」是模型推估，不等於分析師實際預期；新產品放量、併購、認列時點不固定的公司容易失準。

## 3. 產出

- `data/revenue/<YYYY-MM>.json`（該營收月份一檔）與 `data/revenue/index.json`（`months` 升序＋`latest`）。
- `generated_at` 只在內容有變時更新（內容相同不重寫檔，避免只有時間戳的 commit）。
- 排程：~~每月 11–16 日 07:30 台北各跑一次（`30 23 10-15 * *` UTC）~~ **2026-12-10 起改為每月台北 1–11 日每天一次、11 日後停止（見 §8）**。
  申報期限是每月 10 日、遇假日順延；未公布的公司列在 `missing`。
- 防呆：~~可分析家數（`reported_n`＝已公布且能建立預期的檔數）未達股票池五成不寫該月檔~~ **2026-12-10 起改為可分析家數 ≥1 即寫檔（初版，見 §8）、0 家不寫**；抓取失敗超過一成立即中止、不寫檔；
  `missing[].why` 區分「抓取失敗」「當月營收未公布或無資料」「歷史不足，無法建立預期」。

## 4. 階段一驗收條件

1. `python -m pytest tests/ -q` 全綠（含新增 `tests/test_revenue.py`，離線、免 token）。
2. `ruff check .` 無新增違規。
3. 以同一份營收資料重跑 2026-08／09／10，`cls`／`sur`／`exp_q` 與試作腳本（session 內 `analyze.py`）逐檔一致；
   **已知且刻意的差異**僅限 `expect.json` 未收的四筆（2330、5269、6515 未查證；2308 來源不明，皆改走 C 層）。
4. `expect.json` 每筆都有可查證來源（附網址）；不含彭博數值，**也不收來源不明的「市場共識」數字**
   （2026-11-12 驗收後移除 2308 一筆：媒體轉引外資報告中的市場共識，無法確認是否出自資料商）。
5. 新 workflow 沿用 `commit-data`／`notify-failure`、`permissions` 含 `issues: write`、actions 版本與既有 workflow 相同。
6. 不動 `index.html`、不動既有四支管線與既有測試。
7. push 後 `revenue` workflow 實際跑成功，`data/revenue/2026-10.json` 出現在 main，
   且 GitHub Pages 上 `data/revenue/index.json` 讀得到（線上驗證，鐵律 6）。

### 階段一結果（2026-11-12）

- 獨立驗收兩輪（fresh-context）：`be4c146` 首驗、`17c6c0c` 重驗修正範圍，皆通過；之後 `515849f` 只改文件文字。
- push 後 `revenue` workflow 實跑成功（run 43124936325 產出 2026-10；run 43125189070 回補 2026-08／09），三個月皆 149/150、
  `fetch_failed` 為空、`missing` 只有 7769。CI 產出與本機以同一份快取重建的內容完全相同（builder 回報「內容相同未重寫」）。
- **線上讀取未由本 session 直接驗證**：雲端 session 的網路白名單連不到 `shihpc.github.io`；只確認 `pages build and deployment`
  對含資料的 commit `6eed01a` 成功。依鐵律 6，這不等於已在實際服務位置驗證。**使用者 2026-11-12 回報線上「看得到」（月營收 tab 讀得到資料即代表資料檔已被服務）。**

## 5. 階段二驗收條件（前端「月營收」tab）

目標：`/home/claude/postmkt/index.html` 新增第 19 個 tab `revenue`（標籤「月營收」），排在 `sentiment` 之後、`dates` 之前。

1. **只在切到本 tab 時才抓資料**，首屏請求清單不變：先抓 `data/revenue/index.json`，再抓選定月份的 `data/revenue/<YYYY-MM>.json`
   （同源相對路徑、CSP 不改）。in-flight 去重；失敗記錯不重試、畫面一句話說明、不拋錯。`months` 為空或 `latest` 為 null 顯示「尚無資料」。
2. **標示**：頁內顯眼處逐字顯示「AI 研判，未經回測，非保證」（取資料檔 `label`，缺值時用同一句常數）；另一行說明口徑（預期三層、門檻取資料檔 `thresholds`）。
3. **自帶資料日**：顯示營收月份、`generated_at`（先過格式檢查）、已分析 `reported_n`／`universe_n`；`missing` 逐檔列出代號、名稱與原因。
   頂列 stats 比照籌碼雷達清空。
4. **內容三區**：(a) 四類摘要，「高預期仍Beat」「低預期仍Miss」置前，各列檔數與個股（代號、名稱、驚喜%）；
   (b) 次產業表（年增%、上月年增%、變化、加速／減速），並列台積電當月年增 `tsmc_yoy` 作基準；
   (c) 個股表，沿用共用 `tbl()`，欄位（**欄序已被 §6.1 取代：代號、名稱、分類…**；以下為階段二當時的欄序）＝分類、代號、名稱、次產業、當月營收（億）、月增%、年增%、預期季營收、預期季增%、預期年增%、
   達成率%、正常進度%、驚喜%、基準層、來源；可依分類與次產業篩選，預設排序＝資料檔順序。
5. **月份切換**：下拉選單列 `index.months`（新到舊）；hash 新 key `rm`（`^\d{4}-\d{2}$` 且須在 `months` 內）只在 `tab=revenue` 讀寫，
   預設（最新月）不寫入 hash；非法值靜默退回最新月。
6. **顏色**：分類以文字標籤呈現、中性色，不新增紅綠燈號；漲跌著色只用在月增%／年增%／驚喜%（沿用 `sgn()`）。
7. **安全**：外來字串插值一律 `esc()`；數值先做 typeof number＋isFinite 檢查，否則顯示「—」；來源欄的網址**不轉成連結**。
8. **不動**三站／四站同步碼（`callClaude`／`mdToHtml`／`linkifyStocks`／`ghSaveAnalysis`／`sumCtx*`／費用估算／`loadSiteVer`）、不動 CSP、
   不動既有 tab 行為；CSS 一律 `.rev-*` 前綴；純函式集中在 `rev-pure:begin`～`end` 區段。
9. **測試**：新增 `tests/test_revenue_frontend.mjs`（由 `tests/test_revenue_frontend.py` 代跑）涵蓋純函式（月份白名單、篩選、數值格式、
   generated_at 檢查）與讀碼檢查（lazy 載入、標示句、`esc()`）；既有測試全綠（含會讀 `index.html` 的測試）；`ruff check .` 無違規。
10. **實測**：本機 http.server 以 Playwright 逐一點 19 個 tab，console 零 error；375／390／1280 三寬度下整頁
    `document.documentElement.scrollWidth == window.innerWidth`，個股表在 `.tblbox` 內橫捲、逐格無裁切（CLAUDE.md「手機驗收條件」）。
11. **文件**：README（tab 數與本 tab 說明）、CLAUDE.md 佈局（18→19、hash key `rm`）、CHANGELOG 同步；CANON 區塊不動。
12. **部署**：push 後 pages 部署成功；因本 session 連不到 `shihpc.github.io`，線上頁面由使用者開啟確認。

### 階段二結果（2026-11-12）

- 獨立驗收（fresh-context，綁 commit `8d09c7e`）：§5 第 1–11 條全數通過，無會導致錯誤行為的問題；同步碼（含 `mdToHtml`）、CSP、`tbl()` 與上一版位元組相同。
- push 後 `tests`、`canon`、`pages build and deployment` 對 `8d09c7e` 皆成功。
- **§5.12 線上頁面未由本 session 直接驗證**（雲端 session 連不到 `shihpc.github.io`）；**使用者 2026-11-12 回報線上「看得到」**（整體回報，未逐項記錄瀏覽器／裝置）。
- 驗收者的建議（階段二當時未處理；**2026-11-12 階段二之二已處理第 1、2 項，第 3、4 項裁定不處理**，見 §6）：
  1. 非當前選定月份的請求晚到時也會整頁重繪，可能重置表格橫捲位置（`revLoadMonth` 的 `.finally`）。——**已於階段二之二處理（§6.4）**。
  2. 分類與次產業篩選跨月保留；帶著篩選切月可能看到 0 檔而誤以為沒資料。——**已於階段二之二處理（§6.3，切月重設篩選）**。
  3. 畫面不顯示資料檔的 `fetch_failed`（目前三個月皆為空）。——**不處理**，理由見 §6.5（抓取失敗的檔已在 `missing` 內以「抓取失敗」為原因列出）。
  4. 月份檔 `month` 與檔名不符時與 404 顯示同一句，除錯時無法區分。——**不處理**（§6.5）。
- 實作取捨（使用者 2026-11-12 裁示「依建議」，**兩項皆已於階段二之二處理**）：手機橫捲時凍結欄是「分類」而非代號 → 改為代號（§6.1）；
  來源欄含完整網址時很寬 → 畫面去掉網址只留說明（§6.2）。

## 6. 階段二之二：月營收 tab 調整（驗收條件，2026-11-12 使用者裁示「依建議」）

目標：`/home/claude/postmkt/index.html` 月營收區段。只做以下四項，其餘行為不變。

1. **凍結欄改為代號**：個股表欄序改為「代號、名稱、分類、次產業、當月營收（億）、月增%、年增%、預期季營收、預期季增%、預期年增%、
   達成率%、正常進度%、驚喜%、基準層、來源」（只把分類移到名稱之後）；`tbl()` 凍結第一欄＝代號。**不得修改 `tbl()`**。
   取代 §5.4(c) 的欄序；預設列順序仍＝資料檔順序。
2. **來源欄只顯示簡短說明**：畫面上把來源字串中的網址（`https?://` 起至下一個空白或字串結尾）去掉並修剪前後空白；去掉後為空字串顯示「—」。
   資料檔不改（網址仍留在 `data/revenue/*.json` 與 `expect.json`）；仍為純文字、不產生連結；仍經 `esc()`。
3. **切換月份時篩選重設**：月份改變（下拉、hash `rm`、`hashchange`）時，分類與次產業篩選都退回「全部」；同一月份內重繪不重設。
4. **晚到的請求不亂重繪**：月份檔請求完成時，只有「目前在月營收 tab 且該月份＝目前選定月份」才重繪；資料仍進快取。
   `index.json` 的請求完成時，只有目前在月營收 tab 才重繪。
5. 不處理：畫面另列 `fetch_failed`（抓取失敗的檔已在 `missing` 內以「抓取失敗」為原因列出，`src/build_revenue.py` `build_month()`）；
   月份檔 `month` 不符的訊息區分。
6. 其餘 §5 條件全部仍須成立：標示句、懶載與去重、hash `rm` 白名單、顏色、XSS、不動同步碼／CSP／既有 tab、CSS `.rev-*`、
   375／390／1280 整頁無水平捲軸且逐格零裁切、19 個 tab 相對上一版無新增 console error、pytest 與 ruff 全綠。
7. 測試：`tests/test_revenue_frontend.mjs` 更新欄序斷言，並新增「來源去網址」純函式測試與第 3、4 項的讀碼或行為檢查。
8. 文件：CLAUDE.md 月營收節（凍結欄、來源欄、篩選重設）、README、CHANGELOG 同步；CANON 不動。

### 階段二之二結果（2026-11-12；實作者自測＋獨立驗收通過，已 push）

- §6 第 1–4 項已實作於 `index.html` 月營收區段（`revSrcText()`／`revSetMonth()`／`revLoadMonth()` 的 `.finally`／個股表欄序）；`applyHash` 未動。
- 自測：`tests/test_revenue_frontend.mjs` 21 項、`pytest` 262 項、`ruff` 全過；Playwright 對照 `8fbcc9a` 的量測摘要見 CHANGELOG「階段二之二」。
- 「修剪空白」只修剪前後；網址夾在文字中間時，去掉後中間可能留下連續空白（HTML 顯示時會合併成一個，未另外處理）。
- 緊貼在網址後、中間沒有空白的文字（例如全形右括號）會被當成網址的一部分一起去掉——規格定義就是「至下一個空白或字串結尾」；現有三個月資料的網址都在字串結尾，未受影響。

- **獨立驗收（fresh-context，綁 commit `422d11d`）**：§6 八條全數通過，無會導致錯誤行為的問題；`index.html` 月營收區段以外與上一版位元組相同；
  新測試對上一版的 `index.html` 跑會失敗（有鑑別力），六種變異全被抓到。
- **疑點結案**：實作者量到「月份檔請求在途時切到 `dates` tab，`#main` 變動一次」——驗收者判定為**既有行為、與月營收無關**：
  第一次進 `dates` 本來就會重繪 2 次（`ensurePm().finally` 的 `render()` 與 `fetchDates()` 結尾的 `render()`），有無月營收請求在途次數相同，
  線上版（`07aec87`）亦同。「請求在途時切到別的 tab 不重繪」的精確意思是「不**因月營收請求**而重繪」。
- 來源欄去網址的已知限制：緊貼網址、中間沒有空白的文字會一併被去掉；網址夾在文字中間會留下連續空白。人工填 `expect.json` 來源時請把網址放在字串結尾、前面留一個空白。

## 7. 階段三：回測與門檻校準（驗收條件，2026-11-13）

目標專案：`/home/claude/postmkt`。產物：`src/backtest_revenue.py`、`.github/workflows/revenue-backtest.yml`（只有 `workflow_dispatch`）、
`tests/test_revenue_backtest.py`、`data/revenue/backtest/`（`summary.json`＋`events.csv`）、報告 `docs/revenue-backtest.md`。
**不動 `index.html`、不動 `src/build_revenue.py` 的口徑常數與既有產出、不動畫面標示**（鐵律 8：回測結論出來後由使用者裁定標示與門檻，本階段不自行更改）。

### 7.1 回測設計（動手前定案，跑出結果後不得回頭改判準）

- **分類**：直接呼叫 `build_revenue.py` 的純函式（`parse_series`／`analyze`／`classify`），**只回測 C 層（模型）**——歷史上的財測與外資預估（A／B 層）
  沒有留存，`expect.json` 一律不套用。股票池＝現行 `universe.json`。
- **期間**：營收自 2018-01 起抓；評估月份＝自「模型能建立預期」的最早月份起，至「公布後已有 20 個交易日」的最近月份止，實際起訖寫進產出。
- **事件日**：FinMind 月營收沒有逐檔公布日，一律以**申報期限**為準：期限日＝當月 10 日起第一個交易日（10 日為交易日即當日）；
  **進場日 t0＝期限日的下一個交易日，以開盤價進場**；持有 N＝5／10／20 個交易日，於第 t0+N−1 個交易日收盤出場（N 個交易日含進場日）。
  交易日曆取 2330 的日線日期。**這是「最晚可得」口徑**：多數公司在 10 日前已公布，提早反映的漲跌不計入，結果偏保守。
- **價格**：優先 `TaiwanStockPriceAdj`（還原）；該資料集因權限或其他原因取不到時退回 `TaiwanStockPrice`（未還原），並在產出標 `price_adjusted: false`。
  **Sponsor 方案能否取用還原價未實測**，以實跑結果為準。
- **超額報酬**：個股報酬 −「同月、同持有期、股票池內所有可算個股的等權平均報酬」（主口徑，抵銷股票池整體偏多）；另列對加權報酬指數（`TaiwanStockTotalReturnIndex` 的 `TAIEX`，取不到則標示缺）的超額作參考。
- **統計**：每類 × 每持有期列事件數、平均／中位超額、勝率（超額>0）。**顯著性以「月群聚」為準**：先算每月該類的平均超額，再對各月取平均與 t 值
  （t＝月均值的平均 ÷（月均值標準差 ÷ √月數））；另列「Beat 類合計 − Miss 類合計」的每月價差序列及其平均與 t 值。事件層級的 t 值只作參考（同月事件高度相關）。
- **穩定性**：依時間對半切（前半／後半）與逐年各列一次主口徑。
- **門檻敏感度**：`TH_C` ∈ {10, 15, 20, 25, 30}（`TH_C_LUMPY`＝`TH_C`＋10）各重算一次 Beat−Miss 價差；**以前半期選出最佳門檻、在後半期驗證**，
  報告必須同時列出樣本內與樣本外數字，不得只報最佳值。
- **防偷看**：分類只能用到營收月份當月（含）以前的資料；測試須驗證「把序列截斷到該月」與「不截斷」的分類結果完全相同。

### 7.2 預先登錄的判準（結果出來前寫定）

- 「有回測支持」＝主口徑（對股票池等權、20 個交易日）的 Beat−Miss 每月價差：月群聚 t 值 ≥ 2 **且**前半、後半期平均同為正。
- 「部分支持」＝只有其中一項成立，或只有 5／10 日成立。其餘＝「無回測支持」。
- 「高預期仍 Beat」「低預期仍 Miss」兩個子類另外各自報告，但**不**納入上述判準（事件數少）。
- 無論結果為何都照實報告；畫面標示與門檻是否更改，由使用者依報告裁定後另案處理。
- **補充釐清（2026-11-13，實跑前登錄；實作者指出原文兩處未寫明）**：
  - 門檻格點的「最佳」＝前半期 20 個交易日 Beat−Miss 價差的**月群聚 t 值最大者**，同值取較小門檻（`grid_pick.by_t`）；以平均價差選的結果（`by_mean`）只並列參考。
  - 「部分支持」的第二種情形＝主口徑（20 日）兩項皆不成立，但 5 日或 10 日的**兩項條件（t ≥ 2 且前後半同正）皆成立**。
  - 評估起始月含「歷史淺、模型只剩趨勢項」的月份，照 §7.1 全收；報告須附逐年表供判讀，不因結果而事後剔除。

### 7.3 已知限制（須寫進報告）

- 存活者偏誤：股票池是 2026-11 人工選定的現存公司，各類報酬都偏高；以「對股票池等權的超額」緩解但無法消除。
- 事件日用期限日而非實際公布日；營收數字可能含事後更正值；未計交易成本、漲跌停與流動性；只回測 C 層。

### 7.4 驗收條件

1. `python -m pytest tests/ -q` 全綠（含新增 `tests/test_revenue_backtest.py`，離線、免 token）；`ruff check .` 無違規。
2. 測試涵蓋：事件日與進出場日計算（10 日為交易日／週末／連假）、N 日報酬、等權基準與超額、月群聚統計（手算小例）、對半切、門檻格點、**防偷看**。
3. 回測腳本只呼叫 `build_revenue` 的純函式做分類，不複製口徑；`expect.json` 不被套用；不改 `build_revenue.py` 的常數與行為。
4. workflow 只有 `workflow_dispatch`，沿用 `commit-data`（`paths: data/revenue/backtest`）與 `notify-failure`，權限與 actions 版本同 `revenue.yml`；
   不影響 `data/revenue/index.json` 與各月份檔（`write_index()` 的檔名比對不會掃到 `backtest/`）。
5. 實跑：push 後由 workflow 實際產出 `summary.json`／`events.csv`；`summary.json` 記錄評估起訖月、事件數、`price_adjusted`、抓取失敗清單、各口徑統計。
6. 獨立驗收者以 `events.csv` 自行重算主口徑的每月價差、平均與 t 值，與 `summary.json` 一致；並抽查至少 5 筆事件的進出場日與報酬（對原始價格）。
7. 報告 `docs/revenue-backtest.md`：設計、資料範圍、結果表、§7.2 判準的判定、門檻敏感度（樣本內＋樣本外）、§7.3 限制、給使用者的裁定選項；
   所有數字都能在 `summary.json` 找到出處。
8. 不動 `index.html` 與畫面標示；CLAUDE.md／README／CHANGELOG 同步新增的腳本、workflow 與資料檔；CANON 不動。

## 8. 2026-12-10 改版：每月 1–11 日每日初版、11 日後停止

### 8.1 使用者裁定（2026-12-10）

1. **每月台北 1 日到 11 日每天執行**（taiwan-flow-live-v2 Worker 主觸發與本 repo GitHub cron 兜底都是），**台北 12 日以後全部停止**。
   使用者已被告知代價：11 日後的晚報與數字更正永遠不會自動進當月檔（實例：10 月檔在 11/14 的兜底班仍有變動——7769 鴻勁 149→150、
   Miss 13→12），仍選擇停在 11 日；要補只能手動 `workflow_dispatch` 帶 `months`。
2. 已公布家數不到股票池一半也**寫初版**，畫面標已分析 N／M 檔（既有徽章）。
3. 提早時點**無回測依據**（§7 回測的進場點是 10 日申報期限之後），畫面「AI 研判，未經回測，非保證」不變。

### 8.2 設計

- **後端** `src/build_revenue.py`：拿掉 `MIN_REPORTED`（五成）門檻，改 `MIN_REPORTED_N = 1`——可分析家數 `reported_n ≥ 1` 才寫檔、0 家不寫。
  payload 新增布林欄位 **`preliminary`**＝產出當下台北日期 ≤ 該營收月份「下個月 10 日」（純函式 `filing_deadline(y, m)`／`is_preliminary(y, m, today)`；
  例：2026-11 營收，台北 2026-12-10（含）以前產出＝`true`、12-11 起＝`false`；12 月營收看隔年 1 月 10 日）。**不計假日順延**（期限遇假日順延的月份，
  順延那一兩天產出的檔會標 `false`）。`preliminary` 是內容、不是時戳：`write_if_changed` 只忽略 `generated_at`，所以營收資料沒變、只有 `preliminary`
  由 `true` 翻成 `false` 時仍會寫檔（11 日那班正常會把初版轉正式）。`preliminary` 只在 `main()` 寫入，`build_month()` 不變（回測腳本不受影響）。
  `default_month` 不變（1 日＝上個月）。log 在初版時於月份後加「（初版）」。手動帶 `--month` 補跑舊月份時 `preliminary` 依實際產出日判定（通常為 `false`）。
- **workflow** `.github/workflows/revenue.yml`：cron 改 `30 23 * * *`（每天 UTC 23:30＝台北隔日 07:30）；第一步 **`Taipei day gate`**（`id: gate`）以
  `TZ=Asia/Taipei date +%-d` 取台北日，**事件為 `schedule` 或 `push` 且台北日 >11** 時印說明並輸出 `run=false`，其後 checkout／setup／install／build／commit
  全部 `if: steps.gate.outputs.run == 'true'` 跳過，job 結論為 success（不用 `continue-on-error`）。**`workflow_dispatch`（Worker 觸發與手動補跑）不受守門**。
  Notify failure 維持 `failure() || cancelled()`。
- **前端**（月營收 tab）：`preliminary === true` 時在「已分析 N／M 檔」徽章旁加「初版：申報期內，每日更新至 M/11」（M＝營收月份的下個月，
  純函式 `revNextMonthNum()`／`revPrelimText()` 在 `rev-pure` 區段；沿用 `.rev-badge` 中性色、經 `esc()`），說明列另補一句
  「初版只含已公布公司，摘要與次產業表家數不完整。」（`REV_PRELIM_NOTE`，**只在初版時顯示**）。`preliminary` 不是布林 `true`（含 `false`、缺欄的舊檔、字串 `"true"`）一律不顯示。
- **Worker**（taiwan-flow-live-v2，規格該 repo `docs/revenue-trigger.md` §6）：`REV_DAY_WINDOW` 改 `{from:1,to:11}`、cron 改 `13 23 * * *`、新增新鮮度模式 `revDaily`
  （窗內每天都 dispatch，`bkfired` 保證一天一次）。

### 8.3 驗收條件

1. `python -m pytest tests/ -q` 全綠、`ruff check .` 乾淨；`node tests/test_revenue_frontend.mjs` 全過。
2. `tests/test_revenue.py`：0 家不寫檔、1/3（未達五成）照寫且 `preliminary=true`；`is_preliminary` 邊界（10 日 `true`／11 日 `false`／12 月營收→隔年 1 月 10 日）；
   資料不變只有 `preliminary` 翻轉時仍寫檔；workflow 守門結構（cron、第一步 gate、其後步驟的 `if:`、無 `continue-on-error`、條件不含 `workflow_dispatch`）。
3. `tests/test_revenue_frontend.mjs`：徽章文字（11 月→12/11、12 月→1/11）、`true` 才出現、`false`／缺欄／非布林不出現；實跑 `revRender` 驗徽章緊接在「已分析」徽章之後且說明句只在初版出現。
4. 上線後觀測（未做，需 push 後）：下個月 1 日起 revenue workflow 每天有一次 Worker dispatch 的 run、月檔帶 `preliminary:true`；11 日那班轉 `false`；12 日起 schedule run 只跑守門步驟、結論 success、無 commit。

### 8.4 已知限制

- **11 日後不更正**：台北 12 日以後公布的晚報與數字更正不會自動進當月檔（使用者已知悉並接受）；要補只能手動 `workflow_dispatch` 帶 `months`。
- **1 日初只有極少家**：月初多數公司尚未公布，初版的分類摘要與次產業年增率只代表已公布的少數公司（次產業表只計本月等四個月份都有值的成分股），家數不完整。
- **提早無回測**：§7 回測的事件日是 10 日申報期限，月初初版沒有任何回測依據；標示句不變。
- **期限順延不處理**：`preliminary` 只看「下個月 10 日」，期限遇假日順延時，順延日產出的檔會標正式（`false`），但當時仍可能有公司在期限內未公布。
- **workflow 守門在 checkout 之前**：守門步驟本身若失敗（極不可能），`Notify failure` 用的本地 composite action 因尚未 checkout 而無法載入、不會開 issue。

