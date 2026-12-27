# 未經回測而上線的功能：事後驗證到期日登錄

依鐵律第 8 條：沒有回測依據、經使用者裁定先上線的功能，須訂事後驗證到期日；到期未驗須提請使用者裁定延期或下架。
本表是到期日的唯一登錄處；裁定內容與驗證方法以各規格文件為準。

**各列以表內到期日為準。** 2026-11-28 以前上線的功能一律 2027-01-23（2026-11-28 補訂，自當日起算預設 8 週；
這些功能上線時鐵律尚無到期日規定）；之後新增的功能自裁定日起算 8 週。

**到期時先看成績**：各份名單的即時成績在 taiwan-stock-news 的 `score.html`（每週六重算，算法與限制見該 repo `docs/scorecard.md`）。
「看不出差別」「還看不出」是樣本還分不出來，不能單憑這句下架；各列登錄的驗證方法仍以下表文件為準。

| 功能（tab） | 裁定日 | 裁定與驗證方法登錄處 | 驗證用資料 | 狀態 | 到期日 |
|---|---|---|---|---|---|
| 選股二多空總分（`pick2`） | 2026-10-18 | `docs/pick2-score.md` §5 | `data/pick2/daily/` 每日快照 | 未驗 | 2027-01-23 |
| 選股二追蹤名單（`pick2`） | 2026-10-19 | `docs/pick2-score.md` §7.4 | `data/pick2/daily/`、`track.json` | 未驗 | 2027-01-23 |
| 市場總覽交集排序，流入側（`overview`） | 2026-11-12 | `docs/market-overview.md` | `data/overview/daily/` 每日快照 | 未驗 | 2027-01-23 |
| 市場總覽資金流出側與我的持股對照（`overview`） | 2026-11-13 | `docs/market-overview.md` §6、§7 | 同上（`out`） | 未驗 | 2027-01-23 |
| 社群聲量紅綠、排行、雙確認建議、參考價位（`social`） | 2026-09-28 | `taiwan-stock-news/docs/social-display.md` §1b | `taiwan-stock-news/data/social/` 每日檔 | **已撤下**（2026-12-27 使用者裁決）：只留篇數與推噓，純描述，不需驗證 | 不適用 |
| 月營收 Beat／Miss 分類（`revenue`） | 2026-11-12 | `docs/revenue-beatmiss.md` §7、`docs/revenue-backtest.md` | `data/revenue/backtest/` | **已回測**（2026-11-13）：只有 20 日的 Beat 類合計對 Miss 類合計達顯著；使用者同日裁定標示維持不動 | 不適用 |
| 每日午報（2026-12-09 由「每日晚報」改名）的事件前多空傾向、進場價位與部位建議（畫面在 taiwan-stock-news「每日午報」tab） | 2026-12-07 | `taiwan-stock-news/docs/noon-report.md` §2（含預先登錄的標籤對應） | `taiwan-stock-news` 的 `daily-noon.html` git 歷史（改名前為 `daily-evening.html`；每期一個 commit） | 未驗 | 2027-02-01 |
| 每日晚報（籌碼版）的整體傾向、相對午報的策略調整，以及個股名單（資金流入側／流出側）與參考價位（畫面在 taiwan-stock-news「每日晚報」tab） | 2026-12-09（可加個股價位；與午報分開登錄為「暫時同意」） | `taiwan-stock-news/docs/evening-report.md` §2（預先登錄驗證法）、§5（價位規則 `evening-levels-v1`） | `taiwan-stock-news` 的 `daily-evening.html` git 歷史與頁內歷史存檔（個股逐檔一行） | 未驗 | 2027-02-03 |
| 短線波動雷達（完整 20 檔，以及上決策卡的能當沖個股、最多 3 檔，畫面在 taiwan-stock-news「每日晚報」tab 與入口站決策卡） | 2026-12-26 | `taiwan-stock-news/docs/radar.md` §1（規則 `radar-v2`；完整 20 檔的規則兩版相同，上卡名單只驗 v2 起的）、§3（事前寫定的判準） | `taiwan-stock-news` 的 `data/radar/`，成績在 `score.html` | 未驗 | 2027-02-20 |

到期前要做的事：對「未驗」各列提出驗證結果，或提請使用者裁定延期／下架。
