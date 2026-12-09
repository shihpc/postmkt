#!/usr/bin/env node
// src/build_techlevels.mjs —— 加權指數支撐／壓力帶 → data/tech/taiex.json（2026-12-09）
// 規格與契約正本：docs/tech-levels.md §7。消費者：taiwan-flow-live-v2 Worker 的盤中「點位穿越」LINE 提醒。
// **算法不在本檔**：從 index.html 抽出 `tech-pure:begin`～`end`（技術分析 tab 的純函式）在 node vm 內執行，
// 參數固定為該 tab 的預設（加權指數、日 K、1 年＝240 根），所以產物與使用者在頁面上看到的帶相同。
// 用法：FINMIND_TOKEN=… node src/build_techlevels.mjs [--date YYYY-MM-DD] [--out data/tech/taiex.json]
//       測試／離線：--fixtures <dir>（讀 dir 內 price.json／foreign.json／option.json／daysummary.json／intraday.json／holidays.json，零網路）
// 機密：token 只放 Authorization 標頭；錯誤訊息只印資料集名稱與狀態碼，不印網址與回應內容。
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const FM = "https://api.finmindtrade.com/api/v4/data";
const LIVE_RAW = "https://raw.githubusercontent.com/shihpc/taiwan-flow-live-v2/main/data";
export const SCHEMA = 1, SPAN = 240, PER = "D";

export function loadPure(){
  const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");
  const B = "// ---- tech-pure:begin", E = "// ---- tech-pure:end ----";
  if (html.split(B).length !== 2 || html.split(E).length !== 2) throw new Error("index.html 的 tech-pure 區段標記須各恰一處");
  const sb = {};
  vm.createContext(sb);
  new vm.Script(html.slice(html.indexOf(B), html.indexOf(E)) +
    "\nObject.assign(this, { TECH_KIND, techBarsStock, techProvBar, techForeign, techOptOi, techAnalyze });").runInContext(sb);
  return sb;
}

const r2 = x => Math.round(x * 100) / 100;
const isoAdd = (d, n) => { const t = new Date(d + "T00:00:00Z"); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
// 前一交易日：跳過週末與行事曆休市日；行事曆讀不到（cal＝null）只排週末（fail-open，與前端 prevTradingDay 同規則）
export function prevTradingDay(d, cal){
  const closed = new Set(cal && cal.schema === 1 && Array.isArray(cal.closed) ? cal.closed : []);
  let x = d;
  for (let i = 0; i < 30; i++){
    x = isoAdd(x, -1);
    const wd = new Date(x + "T00:00:00Z").getUTCDay();
    if (wd !== 0 && wd !== 6 && !closed.has(x)) return x;
  }
  return null;
}

// 純組裝：src＝{price, foreign, option, daysummary, intraday, holidays}（任一選填項為 null＝該項降級）→ 產物物件
export function build(S, src, generatedAt){
  let bars = S.techBarsStock(src.price);
  if (bars.length < 30) throw new Error("加權指數日資料不足 30 個交易日");
  let prov = false;
  const lastD0 = bars[bars.length - 1].d, ds = src.daysummary;
  if (ds && S.techProvBar(ds, null, lastD0) && prevTradingDay(ds.date, src.holidays) === lastD0){
    const series = src.intraday && src.intraday.date === ds.date ? src.intraday.series : null;
    const pv = S.techProvBar(ds, series, lastD0);
    if (pv){ bars = bars.concat([pv]); prov = true; }
  }
  const last = bars[bars.length - 1];
  const foreign = src.foreign ? S.techForeign(src.foreign, "TX") : [];
  const opt = src.option ? S.techOptOi(src.option, last.d, last.c) : null;
  const optOk = !!(opt && ((opt.call || []).length || (opt.put || []).length));
  const A = S.techAnalyze(bars, { per: PER, span: SPAN, opt, foreign });
  if (!A) throw new Error("techAnalyze 無產出");
  const zones = [...A.zones.sup, ...A.zones.at, ...A.zones.res].sort((a, b) => a.lo - b.lo).map(q => ({
    side: q.side, lo: r2(q.lo), hi: r2(q.hi), kinds: q.kinds,
    kind_names: [...new Set(q.items.map(i => S.TECH_KIND[i.kind] || i.kind))],
    items: q.items.map(i => ({ p: r2(i.p), label: i.label })),
  }));
  return { schema: SCHEMA, generated_at: generatedAt, symbol: "TAIEX", date: last.d, prov, close: last.c,
    tol: r2(A.tol), span: SPAN, per: PER, opt: optOk, foreign: foreign.length > 0, zones };
}

async function fm(dataset, params, token){
  const q = new URLSearchParams({ dataset, ...params });
  let r;
  try { r = await fetch(`${FM}?${q}`, { headers: { Authorization: `Bearer ${token}` } }); }
  catch (e){ throw new Error(`FinMind ${dataset} 連線失敗（${e && e.name || "Error"}）`); }
  if (!r.ok) throw new Error(`FinMind ${dataset} HTTP ${r.status}`);
  let j = null;
  try { j = await r.json(); } catch { throw new Error(`FinMind ${dataset} 回應非 JSON`); }   // 不轉述解析錯誤（其訊息會帶出回應開頭）
  if (!j || !Array.isArray(j.data)) throw new Error(`FinMind ${dataset} 回應格式不符`);
  return j.data;
}
async function rawJson(p){ try { const r = await fetch(`${LIVE_RAW}/${p}`); return r.ok ? await r.json() : null; } catch { return null; } }
const soft = async (name, f) => { try { return await f(); } catch (e){ console.log(`::warning::${name} 取得失敗，該項降級（${e && e.message || "Error"}）`); return null; } };

async function gather(date, token){
  const price = await fm("TaiwanStockPrice", { data_id: "TAIEX", start_date: isoAdd(date, -365 * 11 - 40) }, token);
  const [daysummary, holidays] = await Promise.all([rawJson("daysummary/latest.json"), rawJson("twse_holidays.json")]);
  const intraday = daysummary && /^\d{4}-\d{2}-\d{2}$/.test(daysummary.date || "") ? await rawJson(`intraday/${daysummary.date}.json`) : null;
  // 選擇權要查「分析用的最後一根」那天：先以暫補後的日期為準（與前端 techQuery 相同）
  const S = loadPure(), b0 = S.techBarsStock(price);
  let lastD = b0.length ? b0[b0.length - 1].d : date;
  if (daysummary && S.techProvBar(daysummary, null, lastD) && prevTradingDay(daysummary.date, holidays) === lastD) lastD = daysummary.date;
  const [foreign, option] = await Promise.all([
    soft("外資期貨未平倉", () => fm("TaiwanFuturesInstitutionalInvestors", { data_id: "TX", start_date: isoAdd(date, -365 * 2 - 40) }, token)),
    soft("選擇權未平倉", () => fm("TaiwanOptionDaily", { data_id: "TXO", start_date: lastD, end_date: lastD }, token)),
  ]);
  return { price, foreign, option, daysummary, intraday, holidays };
}
function fixtures(dir){
  const rd = n => { const p = path.join(dir, n + ".json"); return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null; };
  return { price: rd("price") || [], foreign: rd("foreign"), option: rd("option"), daysummary: rd("daysummary"), intraday: rd("intraday"), holidays: rd("holidays") };
}

async function main(argv){
  const arg = k => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : null; };
  const date = arg("--date") || new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10);
  const out = path.resolve(ROOT, arg("--out") || "data/tech/taiex.json");
  const fx = arg("--fixtures");
  let src;
  if (fx) src = fixtures(fx);
  else {
    const token = process.env.FINMIND_TOKEN;
    if (!token) throw new Error("缺少 FINMIND_TOKEN");
    src = await gather(date, token);
  }
  const doc = build(loadPure(), src, arg("--generated-at") || new Date().toISOString().replace(/\.\d+Z$/, "Z"));
  // 不以較舊的資料日覆蓋既有檔；內容（generated_at 以外）沒變就不重寫
  if (fs.existsSync(out)){
    try {
      const old = JSON.parse(fs.readFileSync(out, "utf8"));
      if (old && old.schema === SCHEMA && typeof old.date === "string" && old.date > doc.date){ console.log(`既有檔資料日 ${old.date} 較新，本次（${doc.date}）不覆寫`); return; }
      if (JSON.stringify({ ...old, generated_at: "" }) === JSON.stringify({ ...doc, generated_at: "" })){ console.log(`內容未變（資料日 ${doc.date}），不重寫`); return; }
    } catch { /* 壞檔 → 直接覆寫 */ }
  }
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, JSON.stringify(doc) + "\n");
  console.log(`寫出 ${path.relative(ROOT, out)}：資料日 ${doc.date}${doc.prov ? "（盤後暫補）" : ""}、收盤 ${doc.close}、${doc.zones.length} 檔、選擇權 ${doc.opt ? "有" : "無"}`);
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url))
  main(process.argv.slice(2)).catch(e => { console.log(`::error::build_techlevels 失敗：${e && e.message || "Error"}`); process.exit(1); });
