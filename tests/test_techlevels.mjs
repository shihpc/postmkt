// tests/test_techlevels.mjs —— src/build_techlevels.mjs（加權指數支撐／壓力帶產物，規格 docs/tech-levels.md §7）
// 離線、免 token：以合成日 K 直接呼叫 build()，並以 --fixtures 跑一次 CLI。pytest 由 tests/test_techlevels.py 代跑。
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { loadPure, build, prevTradingDay, SCHEMA } from "../src/build_techlevels.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const S = loadPure();
let n = 0;
const ok = (name, f) => { f(); n++; console.log("ok  ", name); };
function days(nn, start = "2025-01-01"){ const out = []; const t = new Date(start + "T00:00:00Z"); while (out.length < nn){ const wd = t.getUTCDay(); if (wd !== 0 && wd !== 6) out.push(t.toISOString().slice(0, 10)); t.setUTCDate(t.getUTCDate() + 1); } return out; }
// 合成加權指數列（FinMind TaiwanStockPrice 形狀）：帶趨勢與擺盪，足以產生轉折、缺口與多檔帶
const D = days(300);
const price = D.map((d, i) => { const c = 30000 + i * 25 + Math.round(900 * Math.sin(i / 9)); return { date: d, stock_id: "TAIEX", open: c - 40, max: c + 120, min: c - 150, close: c, Trading_money: 4e11 + (i % 7) * 3e10, Trading_Volume: 0 }; });
const lastD = D[D.length - 1], lastC = price[price.length - 1].close;
const GA = "2026-01-01T00:00:00Z";

ok("build：欄位契約與排序", () => {
  const doc = build(S, { price, foreign: null, option: null, daysummary: null, intraday: null, holidays: null }, GA);
  assert.deepEqual(Object.keys(doc), ["schema", "generated_at", "symbol", "date", "prov", "close", "tol", "span", "per", "opt", "foreign", "zones"]);
  assert.equal(doc.schema, SCHEMA); assert.equal(doc.schema, 1); assert.equal(doc.symbol, "TAIEX");
  assert.equal(doc.date, lastD); assert.equal(doc.close, lastC); assert.equal(doc.prov, false); assert.equal(doc.opt, false); assert.equal(doc.foreign, false);
  assert.equal(doc.span, 240); assert.equal(doc.per, "D"); assert.ok(doc.tol > 0);
  assert.ok(doc.zones.length >= 4, "應有多檔帶");
  for (let i = 0; i < doc.zones.length; i++){
    const z = doc.zones[i];
    assert.deepEqual(Object.keys(z), ["side", "lo", "hi", "kinds", "kind_names", "items"]);
    assert.ok(z.lo > 0 && z.hi >= z.lo); assert.ok(["S", "A", "R"].includes(z.side));
    assert.equal(z.kinds, z.kind_names.length); assert.ok(z.items.length >= z.kinds);
    for (const it of z.items){ assert.ok(it.p >= z.lo - 0.011 && it.p <= z.hi + 0.011); assert.equal(typeof it.label, "string"); }
    if (i) assert.ok(z.lo > doc.zones[i - 1].hi, "各檔互不重疊且由低到高");
    // side 與收盤的關係
    assert.equal(z.side, z.hi < doc.close ? "S" : z.lo > doc.close ? "R" : "A");
  }
  assert.ok(doc.zones.some(z => z.side === "S") && doc.zones.some(z => z.side === "R"));
});

ok("build：與頁面同一支 techAnalyze（預設日 K、1 年）逐檔相同", () => {
  const doc = build(S, { price, foreign: null, option: null, daysummary: null, intraday: null, holidays: null }, GA);
  const A = S.techAnalyze(S.techBarsStock(price), { per: "D", span: 240, opt: null, foreign: [] });
  const ref = [...A.zones.sup, ...A.zones.at, ...A.zones.res].sort((a, b) => a.lo - b.lo);
  assert.equal(doc.zones.length, ref.length);
  ref.forEach((q, i) => { assert.equal(doc.zones[i].lo, Math.round(q.lo * 100) / 100); assert.equal(doc.zones[i].hi, Math.round(q.hi * 100) / 100); assert.equal(doc.zones[i].kinds, q.kinds); assert.equal(doc.zones[i].side, q.side); });
});

ok("build：盤後暫補（daysummary 為下一交易日且自洽才補）", () => {
  const next = days(301)[300];
  const ds = { date: next, index: { tse: { val: lastC + 100, hi: lastC + 180, lo: lastC - 60, amt_yi: 5200 } } };
  const intr = { date: next, series: [{ t: "09:01", idx: lastC + 20 }] };
  const doc = build(S, { price, foreign: null, option: null, daysummary: ds, intraday: intr, holidays: null }, GA);
  assert.equal(doc.prov, true); assert.equal(doc.date, next); assert.equal(doc.close, lastC + 100);
  // 隔了一個交易日（不是下一交易日）→ 不補
  const far = days(302)[301];
  const d2 = build(S, { price, foreign: null, option: null, daysummary: { ...ds, date: far }, intraday: null, holidays: null }, GA);
  assert.equal(d2.prov, false); assert.equal(d2.date, lastD);
  // 中間那天是行事曆休市日 → 視為下一交易日，可補
  const d3 = build(S, { price, foreign: null, option: null, daysummary: { ...ds, date: far }, intraday: null, holidays: { schema: 1, years: [2026], closed: [next] } }, GA);
  assert.equal(d3.prov, true); assert.equal(d3.date, far);
  // 數值不自洽（收盤高於最高）→ 不補
  const d4 = build(S, { price, foreign: null, option: null, daysummary: { date: next, index: { tse: { val: 9, hi: 8, lo: 7 } } }, intraday: null, holidays: null }, GA);
  assert.equal(d4.prov, false);
});

ok("build：選擇權與外資有資料時旗標為 true，且選擇權履約價進入帶", () => {
  const ex = "202712";   // 遠月契約，到期日必晚於資料日
  const k = Math.round(lastC * 1.05 / 100) * 100;
  const option = [{ date: lastD, trading_session: "position", contract_date: ex, call_put: "call", strike_price: k, open_interest: 9999 }];
  const foreign = [{ date: lastD, institutional_investors: "外資", futures_id: "TX", long_open_interest_balance_volume: 100, short_open_interest_balance_volume: 300 }];
  const doc = build(S, { price, foreign, option, daysummary: null, intraday: null, holidays: null }, GA);
  assert.equal(doc.opt, true); assert.equal(doc.foreign, true);
  assert.ok(doc.zones.some(z => z.kind_names.includes("選擇權未平倉") && z.lo <= k && k <= z.hi));
});

ok("build：資料不足即拋錯（不產出半套檔）", () => {
  assert.throws(() => build(S, { price: price.slice(0, 10) }, GA), /不足 30/);
  assert.throws(() => build(S, { price: [] }, GA), /不足 30/);
});

ok("prevTradingDay：跳過週末與休市日；行事曆壞檔只排週末", () => {
  assert.equal(prevTradingDay("2026-12-07", null), "2026-12-04");
  assert.equal(prevTradingDay("2026-12-07", { schema: 1, closed: ["2026-12-04"] }), "2026-12-03");
  assert.equal(prevTradingDay("2026-12-07", { schema: 2, closed: ["2026-12-04"] }), "2026-12-04");
});

ok("CLI --fixtures：寫檔、內容未變不重寫、不以舊資料日覆蓋新檔、資料不足 exit 1", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "techlv-"));
  const fx = path.join(tmp, "fx"); fs.mkdirSync(fx);
  fs.writeFileSync(path.join(fx, "price.json"), JSON.stringify(price));
  const out = path.join(tmp, "o", "taiex.json");
  const run = (...a) => execFileSync(process.execPath, [path.join(ROOT, "src/build_techlevels.mjs"), "--fixtures", fx, "--out", out, ...a], { encoding: "utf8" });
  assert.match(run("--generated-at", GA), /寫出/);
  const a = fs.readFileSync(out, "utf8"); assert.equal(JSON.parse(a).date, lastD); assert.ok(a.endsWith("\n"));
  assert.match(run("--generated-at", "2026-02-02T00:00:00Z"), /內容未變/);
  assert.equal(fs.readFileSync(out, "utf8"), a, "內容未變時連 generated_at 都不動");
  fs.writeFileSync(path.join(fx, "price.json"), JSON.stringify(price.slice(0, 250)));
  assert.match(run(), /較新/); assert.equal(fs.readFileSync(out, "utf8"), a);
  fs.writeFileSync(path.join(fx, "price.json"), JSON.stringify(price.slice(0, 5)));
  let code = 0, text = ""; try { run(); } catch (e){ code = e.status; text = String(e.stdout); }
  assert.equal(code, 1); assert.match(text, /::error::build_techlevels 失敗/); assert.equal(fs.readFileSync(out, "utf8"), a);
  fs.rmSync(tmp, { recursive: true, force: true });
});

ok("靜態守門：token 只走標頭、不進網址；無 token 即失敗且不印環境值", () => {
  const src = fs.readFileSync(path.join(ROOT, "src/build_techlevels.mjs"), "utf8");
  assert.ok(src.includes("Authorization: `Bearer ${token}`"));
  assert.ok(/try \{ j = await r\.json\(\); \} catch \{ throw new Error\(`FinMind \$\{dataset\} 回應非 JSON`\)/.test(src), "回應非 JSON 時不得轉述解析錯誤訊息");
  assert.ok(!/[?&]token=/.test(src) && !/token\s*:\s*token/.test(src), "token 不得放進 query");
  let code = 0, text = ""; try { execFileSync(process.execPath, [path.join(ROOT, "src/build_techlevels.mjs"), "--out", path.join(os.tmpdir(), "nope-techlv.json")], { encoding: "utf8", env: { PATH: process.env.PATH } }); } catch (e){ code = e.status; text = String(e.stdout); }
  assert.equal(code, 1); assert.match(text, /缺少 FINMIND_TOKEN/);
});

console.log(`\n${n} passed`);
