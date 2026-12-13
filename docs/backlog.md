# 待辦與已知事項（backlog）

依鐵律第 5 條：範圍外問題記在這裡，不只寫在 PR 說明。每筆寫明來源與登錄日；處理完就刪掉該筆（歷史看 git）。
「現況未查證」表示該筆抄自既有文件，登錄時沒有重新確認。

## AI 彙總自動場停用的後續（2026-12-11 登錄；2026-12-13 移除摘要／彙總分析 tab 後更新）
- Actions secret `ANTHROPIC_API_KEY` 已無用途，需使用者在 repo Settings 刪除（Claude 無權限）。
- `shihpc/claude-harness` 的 freshness-watchdog 是否也檢查 `data/summary` 未查證（該 repo 本次未讀）。
- 留在 repo 未動的舊檔：`data/summary/`（最後一筆 20261208-pm）、`data/analyses/`（三站手動摘要／彙總存檔）。本站已無程式讀寫；
  taiwan-flow-live-v2／taiwan-stock-news 的摘要分析 tab 移除前仍可能寫入 `data/analyses/`。要不要刪由使用者決定。
- `claude-harness/tools/check_sync.py` 的三站逐字比對清單仍含本站已刪的 `ghSaveAnalysis`／`saveAnalysisCloud`／`sumCtx*`
  等（未讀該 repo，推測會報本站缺件），待另兩站移除後一併更新。`insightCostText` 內仍有一句指向 `build_summary.py` 的註解，
  屬逐字同步碼，本次未改。
- 使用者瀏覽器裡的 localStorage `insight_model`／`summary_manual` 不再讀寫、也沒有主動清除（無害）。
- GitHub PAT 的「點此清除」原本只在兩個已移除的 tab；選股二追蹤名單只有載入、沒有清除鈕（關閉分頁即清；勾「只在本分頁記住」者
  重新整理仍在）。要不要在選股二補清除鈕待裁定。

## 技術分析 tab 的後續（2026-11-30 登錄；`docs/tech-levels.md`）
- 點位檔驗收非阻擋項（commit `61352da`）：`test.yml` 的 paths 未涵蓋 `src/**/*.mjs`（只改產生器不會觸發 CI）；`prevTradingDay` 未檢查行事曆 `years`；`CLAUDE.md` 在該 PR 之前即超過 3 萬位元組上限（粗估），需另案瘦身。
- 點位檔首跑核對（2026-12-09 登錄；`docs/tech-levels.md` §7）：合併後第一個交易日 `diag.yml` 跑完（約台北 21:10）核對 `data/tech/taiex.json` 的 `date`／`opt`／`foreign`，並與頁面的帶逐檔對照；FinMind 加權指數與 TXO 當日資料若屆時未發布，評估加一班晨間重算。
- 上線後第一次實機使用：確認瀏覽器端直接查 FinMind 可行（`docs/tech-levels.md` §6「仍未驗證」）。
- 選擇權前三大驗收的非阻擋項（commit `0135cc5`）：+15% 上緣以浮點乘法計算，履約價恰落在上緣時可能被排除（指數現價多帶小數，實務上少見）；同日到期的週選與月契約並存時只取月契約（理論情況）；`index.html` 一處註解仍寫「選擇權最大未平倉」。
- 盤後暫補驗收的非阻擋項（commit `ee2f2fe`）：①暫補成立後選擇權改查暫補日，若 FinMind 當日選擇權尚未發布，卡片會顯示「無資料」且無說明（2026-11-30 15:21 實測當日已有；更早時段未測）——修法＝空回時退查前一根的日期；②定格檔 `date` 若為格式合法但不存在的日期（如 `2026-13-45`），`prevTradingDay` 拋例外使整次加權指數查詢失敗——修法＝該行包進 try；③警示句的「當日」在隔日早上查時用詞不精確；④「20 日均的幾倍」用的是偏低約 6% 的暫補金額。修後需重驗。
- 盤後暫補的後續：①taiwan-flow-live-v2 的 `CLAUDE.md`「資料是姊妹站上游」尚未把 `data/intraday/<date>.json` 的 `series` 與 `daysummary` 的 `index.tse` 列為本站 tech 的上游（跨 repo 文件，待使用者同意後另開 PR）；②暫補的開盤、高低、成交金額非官方值，若要精確需由 Worker `/live` 帶出指數列的官方開高低並寫進 `daysummary`（跨站資料變更）；③FinMind 加權指數日資料的實際發布時間尚未量測；④櫃買指數當日列的成交金額在盤後一段時間為 0，頁面顯示「—」。
- 未做：全市場掃描清單（需每晚管線）、電子期／金融期／個股期貨、趨勢線與型態辨識、hash 深連結、從個股側欄帶入代號。
- 驗收第二輪非阻擋項（commit `2124462`）：樞軸點軸心在（高＋低＋收）÷3 恰等於收盤時有浮點尾差，會被列成距離約 0% 的壓力或支撐（擬真 1600 次出現 4 次）；修法＝`techMerge` 判邊加容差或樞軸點四捨五入，修後需重驗。
- 驗收第三輪非阻擋項（commit `f20b6cc`）：`docs/tech-levels.md` §3 與 `techMerge` 註解仍提「含缺口的檔可能更寬」（缺口已改列上下緣，實際上限 2×tol）；（選擇權相關三點已隨 2026-11-30 改列前三大履約價一併消除。）
- 驗收第一輪非阻擋項：頁首說明句在櫃買與個股頁仍提到選擇權與外資期貨；代號不合法時輸入欄回填上一個合法代號；375 寬字級放大 130% 時最近支撐／壓力卡掉出首屏；token 走 query（比照既有分點查詢 `fetchTDR`），與約定 6「token 不得進 URL」的適用範圍待使用者確認。
- `CLAUDE.md` 非 CANON 部分已略超過 3 萬位元組上限（本批前即 30,087），需另案瘦身。

## 交集表改版第二批的後續（2026-11-29 登錄；實作定案見 `docs/market-overview.md` §9.3）
- 待使用者確認：流出側 b′（主動 ETF 減碼共識）在「各來源清單」由大到小顯示（原文為流出側一律由小到大；b 的第一項是同向 ETF 檔數）。
- 待使用者確認：來源 C 的條目短名改為「主動 ETF 次產業」（規格外；為了手機放大字級不多折一行）。
- C 的去重後合計範圍是「入選次產業的聯集」而非整個產業（§8.1 記載值只在此口徑下相符）；若要另列整個產業的主動淨額需另行裁定。
- RS「100 為分界」與「強度」的口徑提示放在 `title` 與收合說明，手機上不展開看不到。
- 連續上榜天數的交易日判斷依賴 `series.json`／`sector_ranges_lite.json` 的日期清單；兩者都讀不到的那一班，國定假日會被當成缺口（天數偏少）。未接家族休市行事曆。
- 390 寬、字級 130%、流入側的收合首屏可見列數由 4 變 3（其餘組合不變）。
- 上游現象（未查因）：2026-11-27 `aetf/diff.json` 中 00406A 的 8046、3037 兩筆 `zh`／`val` 為 `null`，去重後合計未計入這兩筆（`net_skipped`）。
- 驗收（對 f7e1f07）非阻擋項，未修：
  - `net_skipped`（合計未計入的筆數）只在收合說明揭露，列上看不到。
  - `streak` 達到快照起點（`streak_from`）時實為「至少 N 日」，畫面仍寫「連續 N 日」。
  - 交易日清單有洞時 `streak` 可能偏多（2026-07-10 不在清單也不在休市行事曆，原因未查）。
  - 流出側 a′ 的短名「外資投信同步賣超 Top30」與名次短語「同步賣超第 N／26」重複，且「Top30」與母數 26 並列。
  - 前端測試：`esc(e.dnote)`／`esc(from)` 拿掉不會紅（兩者都先過日期格式檢查，但沒有突變守門）。
  - 後端測試 `test_s9_C_dedup_net_counts_each_etf_stock_once_per_industry` 裡 `assert net != bad` 的迴圈沒有鑑別力（前面已斷言等於 9.2）。

## CI 不跑 e2e 測試（2026-12-07 登錄）
- `test.yml` 沒有安裝 Playwright，`tests/test_pm_retry.py` 等需要 Chromium 的 e2e 測試在 CI 上一律 skip，
  只有本機／雲端 session 有瀏覽器時才會跑。加技術分析 tab 後 `test_e2e_d_all_tabs_normal` 的 tab 數斷言
  因此過期而沒有亮紅（2026-12-07 補正為 20）。是否讓 CI 也跑 e2e，待使用者裁定。

## 上線後尚未回查
（2026-11-30 已回查並結案：交集表兩批的新欄位——11/30 晚間 diag 班產出資料日 2026-11-30，帶 `metrics`／`m`／`px`／`streak`／`rank_label`／C 的 `m.net`，連續天數隨日遞增；流出側 `out` 與早場 `us_gate` 亦已見於排程產出。）
- 交集列的次產業名稱可能很長（例「網路設備(如數據機、網路卡、閘道器、路由器、網路電話)」），在手機上一個條目佔數行；可考慮截到括號前。2026-11-30 線上觀察。

## 文件缺口
- `CLAUDE.md` 只有 8 個 tab 有錨點段，其餘（screen、diag、dates、rrgd、lending、broker 等）只指向 README（2026-11-28 瘦身時發現）。
- `CLAUDE.md` 跨 repo 依賴未列：讀 taiwan-flow-live-v2 `data/aetf/latest.json`；入口站深連結 `#tab=mychg` 依賴 tab id；另兩站把分析寫入 `data/analyses/`（記載在別的 repo 文件，本站未載）。
- `CLAUDE.md` 扣除 CANON 區塊後 29,976 位元組，餘裕 24 位元組（2026-11-29）；新增內容前要先精簡。

## 未經回測功能
- 見各規格文件的「事後驗證到期日」；到期未驗須提請使用者裁定延期或下架。
