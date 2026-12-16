// tests/test_tech_frontend.mjs —— 技術分析 tab 前端純函式（2026-11-30，規格正本 docs/tech-levels.md）
// 從 index.html 抽出 `tech-pure:begin`～`tech-pure:end` 在 node vm 沙箱跑，以手算得出的小樣本驗各算法，
// 並以原始碼靜態檢查：標示句、lazy（切 tab 零請求）、token 不落地、不讀持股、CSS 前綴、tab 註冊。
// 用法：node tests/test_tech_frontend.mjs（pytest 由 tests/test_tech_frontend.py 代跑）
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import assert from "node:assert/strict";

const ROOT = path.resolve(import.meta.dirname, "..");
const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");
const B = "// ---- tech-pure:begin", E = "// ---- tech-pure:end ----";
assert.equal(html.split(B).length, 2, "tech-pure:begin 須唯一");
assert.equal(html.split(E).length, 2, "tech-pure:end 須唯一");
const pure = html.slice(html.indexOf(B), html.indexOf(E));
const sb = { console };
vm.createContext(sb);
new vm.Script(pure + `
Object.assign(this, { TECH_CODE_RE, TECH_MAS, TECH_SPANS, TECH_FIB, TECH_KIND, TECH_FUT, TECH_INDEX, techNum, techFmt, techSigned, techPct, techYi, techBarsStock, techAdjust, techBarsFut, techAgg, techW,
  techSmaSeries, techSma, techAtr, techSwings, techFib, techGaps, techProfile, techProfileShare, techBig, techAvwap, techRound, techPivot, techOptExpiry, techOptOi, TECH_OPT_RANGE, TECH_OPT_TOP, techProvBar, techLiveBar, TECH_SNAP_ID, TECH_SNAP_FUT, techForeign, techForeignStats, techMerge, techAnalyze, techZoneText });`).runInContext(sb);
const S = sb;
let n = 0;
const ok = (name, f) => { f(); n++; console.log("ok  ", name); };
const R = x => JSON.parse(JSON.stringify(x));
const close = (a, b, eps = 1e-9) => assert.ok(Math.abs(a - b) < eps, `${a} ≉ ${b}`);
// 交易日產生器（跳過週末）
function days(nn, start = "2024-01-01"){ const out = []; const t = new Date(start + "T00:00:00Z"); while (out.length < nn){ const wd = t.getUTCDay(); if (wd !== 0 && wd !== 6) out.push(t.toISOString().slice(0, 10)); t.setUTCDate(t.getUTCDate() + 1); } return out; }
const bar = (d, o, h, l, c, a = 1e8, v = 1e6) => ({ d, o, h, l, c, a, v });

ok("常數：十年線＝2400 日、黃金分割三檔、代號白名單", () => {
  assert.deepEqual(R(S.TECH_MAS.map(m => m[0])), [5, 10, 20, 60, 120, 240, 2400]);
  assert.equal(S.TECH_MAS[6][1], "十年線");
  assert.deepEqual(R(S.TECH_FIB), [0.382, 0.5, 0.618]);
  for (const c of ["2330", "0050", "00631L", "00400A"]) assert.ok(S.TECH_CODE_RE.test(c), c);
  for (const c of ["233", "2330<", "TAIEX", "abcd", "2330 ", "23301234"]) assert.ok(!S.TECH_CODE_RE.test(c), c);
  assert.deepEqual(R(S.TECH_FUT), { TX: { name: "臺股期貨（大台）", mult: 200 }, MTX: { name: "小型臺指期貨", mult: 50 } });
});

ok("techNum／techFmt／techPct：非數值回 null／「—」，不產生 NaN 字樣", () => {
  for (const v of [null, undefined, "", "abc", NaN, Infinity, true, {}]) { assert.equal(S.techNum(v), null); assert.equal(S.techFmt(v), "—"); assert.equal(S.techPct(v), "—"); }
  assert.equal(S.techFmt(45557.31), "45,557"); assert.equal(S.techFmt(227.5), "227.5"); assert.equal(S.techFmt(32.156), "32.16");
  assert.equal(S.techPct(1.234), "+1.23%"); assert.equal(S.techPct(-0.5), "−0.50%"); assert.equal(S.techSigned(-3200, 0), "−3,200");
  assert.equal(S.techYi(3.5e11), "3,500 億"); assert.equal(S.techYi(1.25e9), "12.5 億");
});

ok("techBarsStock：排序、同日去重、零價列丟棄、金額缺記 null、日期白名單", () => {
  const rows = [
    { date: "2026-01-03", open: 10, max: 11, min: 9, close: 10.5, Trading_money: 5e6, Trading_Volume: 5e5 },
    { date: "2026-01-02", open: 10, max: 10, min: 10, close: 10, Trading_money: 0, Trading_Volume: 0 },
    { date: "2026-01-04", open: 0, max: 0, min: 0, close: 0 },
    { date: "<img>", open: 1, max: 1, min: 1, close: 1 }, null,
    { date: "2026-01-03", open: 10, max: 12, min: 9, close: 11, Trading_money: 6e6, Trading_Volume: 6e5 },
  ];
  const b = R(S.techBarsStock(rows));
  assert.deepEqual(b.map(x => x.d), ["2026-01-02", "2026-01-03"]);
  assert.equal(b[0].a, null); assert.equal(b[1].h, 12); assert.equal(b[1].a, 6e6);
  assert.deepEqual(R(S.techBarsStock(null)), []);
});

ok("techAdjust：最新一根＝原始價、歷史依係數回溯；對不上時原樣回傳", () => {
  const bars = [bar("2026-01-02", 100, 100, 100, 100), bar("2026-01-05", 90, 90, 90, 90)];   // 01-05 除息 10
  const adj = [{ date: "2026-01-02", close: 90 }, { date: "2026-01-05", close: 90 }];
  const a = S.techAdjust(bars, adj);
  assert.equal(a.n, 2); assert.equal(a.changed, 1);
  close(a.bars[0].c, 90); close(a.bars[1].c, 90); assert.equal(a.bars[0].rc, 100);
  // 還原序列整體縮放（最新日係數不是 1）也要正規化回最新＝原始
  const a2 = S.techAdjust(bars, [{ date: "2026-01-02", close: 180 }, { date: "2026-01-05", close: 180 }]);
  close(a2.bars[1].c, 90); close(a2.bars[0].c, 90);
  const a3 = S.techAdjust(bars, []); assert.equal(a3.n, 0); assert.equal(a3.bars[0].c, 100);
});

ok("techBarsFut：只收月契約、每日取量最大者、換月標 roll、OI 加總月契約、夜盤取同契約", () => {
  const r = (date, ct, sess, o, h, l, c, v, oi) => ({ date, futures_id: "TX", contract_date: ct, trading_session: sess, open: o, max: h, min: l, close: c, volume: v, open_interest: oi });
  const rows = [
    r("2026-01-02", "202601", "position", 100, 110, 90, 105, 1000, 500), r("2026-01-02", "202602", "position", 101, 111, 91, 106, 100, 50),
    r("2026-01-02", "202601W1", "position", 1, 2, 1, 2, 99999, 9), r("2026-01-02", "202601/202602", "position", 1, 1, 1, 1, 99999, 0),
    r("2026-01-02", "202601", "after_market", 104, 120, 95, 110, 300, 0),
    r("2026-01-05", "202601", "position", 105, 108, 100, 101, 10, 5), r("2026-01-05", "202602", "position", 106, 112, 102, 110, 900, 600),
  ];
  const b = R(S.techBarsFut(rows, 200));
  assert.equal(b.length, 2);
  assert.deepEqual([b[0].ct, b[0].c, b[0].v, b[0].oi, b[0].roll, b[0].nh, b[0].nl], ["202601", 105, 1000, 550, false, 120, 95]);
  assert.equal(b[0].a, 1000 * 105 * 200);
  assert.deepEqual([b[1].ct, b[1].roll, b[1].oi], ["202602", true, 605]); assert.equal(b[1].nh, undefined);
});

ok("techAgg：週以週一為界、月以年月為界；高低量額正確合成", () => {
  const ds = days(10, "2026-01-05");   // 兩整週（一～五）
  const bars = ds.map((d, i) => bar(d, 10 + i, 12 + i, 9 + i, 11 + i, 100, 10));
  const w = R(S.techAgg(bars, "W"));
  assert.equal(w.length, 2);
  assert.deepEqual([w[0].d, w[0].o, w[0].h, w[0].l, w[0].c, w[0].a, w[0].v], [ds[4], 10, 16, 9, 15, 500, 50]);
  const m = R(S.techAgg(bars, "M")); assert.equal(m.length, 1); assert.equal(m[0].h, 21);
  assert.equal(S.techAgg(bars, "D"), bars);
});

ok("techSma／techSmaSeries／techAtr：手算值；不足根數回 null", () => {
  const bars = [1, 2, 3, 4, 5].map((c, i) => bar("2026-01-0" + (i + 1), c, c + 1, c - 1, c));
  assert.equal(S.techSma(bars, 5), 3); assert.equal(S.techSma(bars, 6), null);
  assert.deepEqual(R(S.techSmaSeries(bars, 2)), [null, 1.5, 2.5, 3.5, 4.5]);
  close(S.techAtr(bars, 14), 2);   // 每根 TR＝max(2, |h−pc|=2, |l−pc|=0)＝2
});

ok("techSwings：左右各 k 根；平手取最早一根", () => {
  const hs = [1, 2, 5, 2, 1, 2, 5, 2, 1];
  const bars = hs.map((h, i) => bar("2026-01-" + String(i + 1).padStart(2, "0"), h, h, h - 0.5, h));
  const s = R(S.techSwings(bars, 2));
  assert.deepEqual(s.filter(x => x.t === "H").map(x => x.i), [2, 6]);    // 兩個同高但相距超過 k，各自成立
  assert.deepEqual(s.filter(x => x.t === "L").map(x => x.i), [4]);
  const flat = [1, 5, 5, 1].map((h, i) => bar("2026-02-0" + (i + 1), h, h, h - 0.5, h));
  assert.deepEqual(R(S.techSwings(flat, 1)).filter(x => x.t === "H").map(x => x.i), [1]);   // 相鄰同高只取最早一根
});

ok("techFib：低點在前＝回撤自高點往下；高點在前＝反彈自低點往上", () => {
  const up = [bar("a", 100, 100, 100, 100), bar("b", 150, 200, 150, 190), bar("c", 180, 185, 170, 175)];
  const f = R(S.techFib(up)); assert.equal(f.up, true);
  close(f.levels[0].p, 200 - 100 * 0.382); close(f.levels[1].p, 150); close(f.levels[2].p, 200 - 61.8);
  const dn = [bar("a", 200, 200, 190, 195), bar("b", 150, 150, 100, 110), bar("c", 115, 125, 112, 120)];
  const g = R(S.techFib(dn)); assert.equal(g.up, false); close(g.levels[0].p, 138.2); close(g.levels[2].p, 161.8);
  assert.equal(S.techFib([bar("a", 1, 1, 1, 1)]), null);
});

ok("techGaps：未回補才列、部分回補取剩餘區間、換月日跳過、門檻以下不列", () => {
  const bars = [bar("a", 100, 101, 99, 100), bar("b", 105, 108, 104, 107), bar("c", 107, 109, 102.5, 108), bar("d", 108, 110, 107, 109)];
  let g = R(S.techGaps(bars, 0)); assert.equal(g.length, 1);
  assert.deepEqual([g[0].dir, g[0].lo, g[0].hi, g[0].d], ["up", 101, 102.5, "b"]);
  assert.equal(S.techGaps([...bars, bar("e", 107, 108, 100, 101)], 0).length, 0);          // 完全回補
  assert.equal(S.techGaps(bars, 2).length, 0);                                               // 剩餘 1.5 < 門檻 2
  const rolled = bars.map((b, i) => i === 1 ? { ...b, roll: true } : b); assert.equal(S.techGaps(rolled, 0).length, 0);
  const dn = [bar("a", 100, 101, 99, 100), bar("b", 95, 96, 94, 95), bar("c", 95, 97.5, 94, 96)];
  g = R(S.techGaps(dn, 0)); assert.deepEqual([g[0].dir, g[0].lo, g[0].hi], ["down", 97.5, 99]);
});

ok("techProfile：權重攤在高低區間、總量守恆、POC 與價值區、techProfileShare", () => {
  const bars = [bar("a", 10, 20, 10, 15, 100), bar("b", 14, 16, 14, 15, 300)];
  const p = S.techProfile(bars, 10);     // 每格寬 1；a 每格 10；b 攤在 14–16 兩格各 150
  close(p.total, 400); close(p.bins.reduce((s, x) => s + x, 0), 400);
  close(p.bins[0], 10); close(p.bins[4], 160); close(p.bins[5], 160);
  assert.ok(p.poc === 14.5 || p.poc === 15.5); assert.ok(p.val <= 14 && p.vah >= 16);
  close(S.techProfileShare(p, 14, 16), 0.8); close(S.techProfileShare(p, 10, 20), 1);
  assert.equal(S.techProfile([], 10), null);
  // 沒有金額時退成交量×均價；都沒有回 null
  assert.equal(S.techW({ h: 3, l: 1, c: 2, v: 10, a: null }), 20);
  assert.equal(S.techProfile([{ d: "a", o: 1, h: 2, l: 1, c: 2, a: null, v: null }], 4), null);
});

ok("techBig：≥2 倍前 20 根均值且實體過半；長紅取低、長黑取高", () => {
  const ds = days(23); const bars = ds.map(d => bar(d, 10, 11, 9, 10, 100));
  bars[20] = bar(ds[20], 10, 13, 9.8, 12.8, 250); bars[21] = bar(ds[21], 12.8, 13, 10, 10.2, 400); bars[22] = bar(ds[22], 10, 13, 9, 10.2, 900);
  const g = R(S.techBig(bars, 2));
  assert.deepEqual(g.map(x => [x.d, x.up, x.p]), [[ds[20], true, 9.8], [ds[21], false, 13]]);    // 第三根實體不足全距一半 → 不列
  close(g[0].x, 2.5);
});

ok("techAvwap／techRound／techPivot：手算值", () => {
  const bars = [bar("a", 10, 12, 9, 12, 100), bar("b", 20, 22, 19, 22, 300)];   // 均價 11、21
  close(S.techAvwap(bars, 0), (11 * 100 + 21 * 300) / 400); close(S.techAvwap(bars, 1), 21);
  assert.deepEqual(R(S.techRound(45557)), { step: 1000, below: 45000, above: 46000 });
  assert.deepEqual(R(S.techRound(2180)), { step: 50, below: 2150, above: 2200 });
  assert.deepEqual(R(S.techRound(227.5)), { step: 5, below: 225, above: 230 });
  assert.deepEqual(R(S.techRound(200)), { step: 5, below: 195, above: 205 });
  assert.equal(S.techRound(0), null);
  const p = R(S.techPivot({ d: "x", h: 110, l: 90, c: 100 }));
  assert.deepEqual([p.p, p.r1, p.s1, p.r2, p.s2], [100, 110, 90, 120, 80]);
});

ok("techOptExpiry：月契約第 3 個週三、Wn 第 n 個週三、Fn 第 n 個週五；其他形狀回 null", () => {
  assert.equal(S.techOptExpiry("202612"), "2026-12-16"); assert.equal(S.techOptExpiry("202612W1"), "2026-12-02");
  assert.equal(S.techOptExpiry("202611F4"), "2026-11-27"); assert.equal(S.techOptExpiry("202612F1"), "2026-12-04"); assert.equal(S.techOptExpiry("202701"), "2027-01-20");
  for (const x of ["202612/202701", "2026", "202613", "202612W9", "202602W5", null, "<b>"]) assert.equal(S.techOptExpiry(x), null, String(x));
});

ok("techOptOi：只取最近到期契約＋最近月契約、現價上下 15% 內，兩側各列前 3 大；資料日到期者與遠月不計", () => {
  const r = (ct, cp, k, oi, sess = "position") => ({ contract_date: ct, call_put: cp, strike_price: k, open_interest: oi, trading_session: sess });
  const rows = [
    r("202612W1", "call", 42000, 600), r("202612", "call", 42000, 500), r("202612", "call", 43000, 900), r("202612W1", "call", 41000, 700), r("202612", "call", 44000, 300),
    r("202612", "call", 38000, 99999),                       // 價內：不計
    r("202612", "call", 46000, 99999),                       // 超過現價 +15%（45204）：不計
    r("202612W1", "put", 36000, 800), r("202612", "put", 36000, 100), r("202612", "put", 35000, 850), r("202612", "put", 38000, 200), r("202612", "put", 34000, 50),
    r("202612", "put", 25200, 99999),                        // 低於現價 −15%（33412）：不計
    r("202701", "call", 42000, 99999), r("202612F1", "put", 36000, 99999),   // 既非最近到期、也非最近月契約：不計
    r("202611F4", "call", 40000, 99999), r("202611F4", "put", 39000, 99999), // 資料日到期：不計
    r("202612", "call", 41500, 99999, "after_market"), r("202612", "x", 41000, 9), r("202612/202701", "call", 41000, 99999)];
  const o = R(S.techOptOi(rows, "2026-11-27", 39308));
  assert.deepEqual(o.cts, [{ ct: "202612W1", ex: "2026-12-02" }, { ct: "202612", ex: "2026-12-16" }]); assert.equal(o.range, 0.15);
  assert.deepEqual(o.call, [{ k: 42000, oi: 1100 }, { k: 43000, oi: 900 }, { k: 41000, oi: 700 }]);
  assert.deepEqual(o.put, [{ k: 36000, oi: 900 }, { k: 35000, oi: 850 }, { k: 38000, oi: 200 }]);
  // 最近到期者就是月契約 → 只有一個契約；平手取離現價近者；一側沒有就回空陣列
  const o2 = R(S.techOptOi([r("202612", "call", 41000, 5), r("202612", "call", 40000, 5), r("202701", "call", 40000, 9)], "2026-12-03", 39308));
  assert.deepEqual(o2, { cts: [{ ct: "202612", ex: "2026-12-16" }], range: 0.15, call: [{ k: 40000, oi: 5 }, { k: 41000, oi: 5 }], put: [] });
  for (const [rw, d, p] of [[rows, "2027-06-30", 39308], [[], "2026-11-27", 1], [rows, "2026-11-27", null], [rows, "2026-11-27", NaN], [rows, null, 39308], [null, "2026-11-27", 39308]]) assert.equal(S.techOptOi(rw, d, p), null);
  assert.equal(S.techOptOi([r("202612", "call", 60000, 9)], "2026-11-27", 39308), null);   // 有未到期契約但範圍內無部位
});

ok("techForeign／techForeignStats：只收外資、淨額＝多−空、變化與百分位", () => {
  const ds = days(25);
  const rows = ds.flatMap((d, i) => [
    { date: d, futures_id: "TX", institutional_investors: "外資", long_open_interest_balance_volume: 1000 + i * 10, short_open_interest_balance_volume: 3000 },
    { date: d, futures_id: "TX", institutional_investors: "投信", long_open_interest_balance_volume: 9, short_open_interest_balance_volume: 1 },
    { date: d, futures_id: "MTX", institutional_investors: "外資", long_open_interest_balance_volume: 5, short_open_interest_balance_volume: 1 }]);
  const s = S.techForeign(rows, "TX"); assert.equal(s.length, 25); assert.equal(s[0].net, -2000); assert.equal(s[24].net, -1760);
  const st = R(S.techForeignStats(s, 240));
  assert.deepEqual([st.net, st.d1, st.d5, st.d20, st.pct, st.n], [-1760, 10, 50, 200, 100, 25]);
  assert.equal(S.techForeignStats([], 240), null); assert.equal(S.techForeignStats([s[0]], 240).d1, null);
});

ok("techMerge：相近併檔、種類數、支撐由近到遠、壓力由近到遠、現價落在區間內另列", () => {
  const lv = [{ p: 90, kind: "ma", label: "a" }, { p: 90.5, kind: "fib", label: "b" }, { p: 80, kind: "ma", label: "c" }, { p: 110, kind: "swing", label: "d" },
    { p: 120, kind: "swing", label: "e" }, { lo: 99, hi: 101, kind: "gap", label: "g" }, { p: 0, kind: "ma", label: "bad" }];
  const z = S.techMerge(lv, 100, 1);
  assert.deepEqual(R(z.sup.map(q => [q.lo, q.hi, q.kinds])), [[90, 90.5, 2], [80, 80, 1]]);
  assert.deepEqual(R(z.res.map(q => q.lo)), [110, 120]);
  assert.equal(z.at.length, 1); close(z.sup[0].dist, -9.5); close(z.res[0].dist, 10);
  assert.equal(S.techZoneText({ lo: 90, hi: 90.5 }), "90.00–90.50"); assert.equal(S.techZoneText({ lo: 45000, hi: 45000.2 }), "45,000");
});

ok("techAnalyze：合成序列跑完整流程——十年線需 2400 日、各方法都有產出、支撐都低於現價而壓力都高於現價", () => {
  const mk = nn => { const ds = days(nn, "2015-01-01"); let c = 100; return ds.map((d, i) => { const o = c; c = Math.max(20, c + Math.sin(i / 17) * 2 + Math.sin(i / 3) * 0.8 + 0.03); const h = Math.max(o, c) + 0.6, l = Math.min(o, c) - 0.6; return bar(d, o, h, l, c, 1e8 * (1 + (i % 23 === 0 ? 3 : 0)), 1e6); }); };
  const A = S.techAnalyze(mk(2500), { per: "D", span: 240, opt: { cts: [], range: 0.15, call: [{ k: 400, oi: 9 }, { k: 410, oi: 5 }], put: [{ k: 50, oi: 8 }] }, foreign: [] });
  assert.ok(A && A.price > 0);
  assert.ok(A.mas.find(m => m.n === 2400).v > 0, "2500 根應算得出十年線");
  for (const q of A.zones.sup) assert.ok(q.hi < A.price); for (const q of A.zones.res) assert.ok(q.lo > A.price);
  for (let i = 1; i < A.zones.sup.length; i++) assert.ok(A.zones.sup[i].hi < A.zones.sup[i - 1].hi);
  const kinds = new Set([...A.zones.sup, ...A.zones.res, ...A.zones.at].flatMap(q => q.items.map(i => i.kind)));
  assert.ok(A.tol <= Math.max(A.atr * 0.25, A.price * 0.003) + 1e-9);
  for (const q of [...A.zones.sup, ...A.zones.res, ...A.zones.at]) assert.ok(q.hi - q.lo <= 2 * A.tol + 1e-9, "缺口改以上下緣列入後，每檔寬度不得超過 2×tol");
  for (const k of ["ma", "swing", "fib", "vp", "vwap", "round", "pp", "opt"]) assert.ok(kinds.has(k), "缺方法 " + k);
  for (const q of [...A.zones.sup, ...A.zones.res]) assert.ok(q.share >= 0 && q.share <= 1.0000001);
  const B2 = S.techAnalyze(mk(300), { per: "W", span: 240 });
  assert.equal(B2.mas.find(m => m.n === 2400).v, null, "不足 2400 日不得算出十年線"); assert.ok(B2.pbars.length < 60);
  assert.equal(S.techAnalyze(mk(10), {}), null);
});

ok("techRound 浮點（驗收 B2）：台股各升降單位的價位，上下檔都嚴格在現價兩側且為 step 的整數倍", () => {
  assert.deepEqual(R(S.techRound(12.6)), { step: 0.2, below: 12.4, above: 12.8 });
  assert.deepEqual(R(S.techRound(15.2)), { step: 0.2, below: 15, above: 15.4 });
  const ticks = []; for (let p = 1; p < 10; p += 0.01) ticks.push(+p.toFixed(2)); for (let p = 10; p < 50; p += 0.05) ticks.push(+p.toFixed(2));
  for (let p = 50; p < 100; p += 0.1) ticks.push(+p.toFixed(1)); for (let p = 100; p < 500; p += 0.5) ticks.push(+p.toFixed(1)); for (let p = 500; p <= 3000; p += 1) ticks.push(p);
  for (const p of ticks){ const r = S.techRound(p); assert.ok(r.below < p && r.above > p, `${p} → ${JSON.stringify(r)}`);
    for (const v of [r.below, r.above]) assert.ok(Math.abs(v / r.step - Math.round(v / r.step)) < 1e-6, `${p} ${v}`); assert.ok(r.above - r.below <= r.step * 2 + 1e-9); }
});

ok("techMerge 寬區間（驗收 B3）：區間涵蓋全部成員、各檔互不重疊、區內單點併入缺口", () => {
  const z = S.techMerge([{ p: 93.584, kind: "fib", label: "a" }, { p: 95, kind: "ma", label: "b" }, { lo: 91, hi: 99, kind: "gap", label: "g" }, { p: 96.416, kind: "fib", label: "c" }, { p: 97, kind: "ma", label: "d" }, { p: 91.5, kind: "pp", label: "e" }, { p: 120, kind: "swing", label: "f" }], 90, 1);
  assert.deepEqual(R(z.res.map(q => [q.lo, q.hi, q.items.length])), [[91, 99, 6], [120, 120, 1]]);
  close(z.res[0].dist, 91 / 90 * 100 - 100);
  const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  for (let t = 0; t < 200; t++){
    const lv = Array.from({ length: 25 }, () => { const p = 50 + rnd() * 100; return rnd() < 0.2 ? { lo: p, hi: p + rnd() * 12, kind: "gap", label: "" } : { p, kind: "ma", label: "" }; });
    const zz = S.techMerge(lv, 100, 1.5), all = [...zz.sup, ...zz.res, ...zz.at].sort((a, b) => a.lo - b.lo);
    assert.equal(all.reduce((s, q) => s + q.items.length, 0), 25);
    for (const q of all) for (const i of q.items) assert.ok(i.lo >= q.lo - 1e-9 && i.hi <= q.hi + 1e-9);
    for (let i = 1; i < all.length; i++) assert.ok(all[i].lo > all[i - 1].hi, "區間重疊");
  }
});

ok("techAdjust：還原價比原始價晚開始時，前段沿用第一個已知係數（不得前段原始、後段還原）", () => {
  const bars = [100, 100, 100, 100].map((c, i) => bar("2026-03-0" + (i + 1), c, c, c, c));
  const a = S.techAdjust(bars, [{ date: "2026-03-03", close: 50 }, { date: "2026-03-04", close: 100 }]);
  assert.deepEqual(R(a.bars.map(b => b.c)), [50, 50, 50, 100]);
});

ok("techProvBar：只在定格檔日期晚於最後一根且數值自洽時補；開盤取 09:05 前第一筆分鐘值並夾在高低之間，否則以收盤代替並標 noOpen", () => {
  const ds = { date: "2026-11-30", index: { tse: { val: 41119.55, hi: 41181.35, lo: 40124.1, amt_yi: 9781.9 } } };
  const ser = [{ t: "09:00", idx: 40220.68 }, { t: "09:01", idx: 40294.61 }];
  assert.deepEqual(R(S.techProvBar(ds, ser, "2026-11-27")), { d: "2026-11-30", o: 40220.68, h: 41181.35, l: 40124.1, c: 41119.55, v: null, a: 978190000000, prov: true, noOpen: false });
  const b = R(S.techProvBar(ds, null, "2026-11-27")); assert.equal(b.o, 41119.55); assert.equal(b.noOpen, true);
  assert.equal(S.techProvBar(ds, [{ t: "09:30", idx: 40500 }], "2026-11-27").noOpen, true);            // 第一筆太晚 → 不當開盤
  assert.equal(S.techProvBar(ds, [{ t: "09:00", idx: 39000 }], "2026-11-27").o, 40124.1);               // 夾進高低
  assert.equal(S.techProvBar(ds, [{ t: "<x>", idx: 1 }, { t: "09:01", idx: 40300 }], "2026-11-27").o, 40300);
  assert.equal(S.techProvBar(ds, ser, "2026-11-30"), null); assert.equal(S.techProvBar(ds, ser, "2026-12-01"), null);   // 不晚於最後一根
  for (const bad of [null, {}, { date: "2026/11/30", index: ds.index }, { date: "2026-11-30" }, { date: "2026-11-30", index: { tse: { val: 41119, hi: null, lo: 40124 } } },
    { date: "2026-11-30", index: { tse: { val: 41200, hi: 41181, lo: 40124 } } }, { date: "2026-11-30", index: { tse: { val: 0, hi: 1, lo: 0 } } }]) assert.equal(S.techProvBar(bad, ser, "2026-11-27"), null);
  assert.equal(S.techProvBar({ date: "2026-11-30", index: { tse: { val: 100, hi: 101, lo: 99 } } }, null, "2026-11-27").a, null);
});

ok("techLiveBar（2026-12-16）：盤中快照→當天一根；只收晚於最後一根、日盤時段、四價有效；期貨金額＝口數×收盤×乘數、取量最大列", () => {
  assert.deepEqual(R(S.TECH_SNAP_ID), { TAIEX: "001", TPEx: "101" });
  assert.deepEqual(R(S.TECH_SNAP_FUT), { TX: "TXF", MTX: "MXF" });
  const idx = { stock_id: "001", date: "2026-12-16 10:31:05.123000", open: 28000, high: 28150, low: 27950, close: 28100, total_amount: 2.5e11, total_volume: 5e6 };
  assert.deepEqual(R(S.techLiveBar([idx], "001", "2026-12-15")), { d: "2026-12-16", t: "10:31", o: 28000, h: 28150, l: 27950, c: 28100, v: null, a: 2.5e11, live: true });
  assert.equal(S.techLiveBar([idx], "101", "2026-12-15"), null);                         // 代號不符
  assert.equal(S.techLiveBar([idx], "001", "2026-12-16"), null);                         // 不晚於最後一根
  assert.equal(S.techLiveBar([{ ...idx, date: "2026-12-16 08:59:30" }], "001", "2026-12-15"), null);   // 開盤前試撮
  assert.equal(S.techLiveBar([{ ...idx, date: "2026-12-16" }], "001", "2026-12-15"), null);            // 缺時間
  assert.equal(S.techLiveBar([{ ...idx, close: 0 }], "001", "2026-12-15"), null);
  assert.equal(S.techLiveBar([idx], "001", "bad"), null); assert.equal(S.techLiveBar(null, "001", "2026-12-15"), null);
  const fix = R(S.techLiveBar([{ ...idx, high: 28050, low: 28020, total_amount: 0 }], "001", "2026-12-15"));   // 高低以開收修正、金額缺記 null
  assert.equal(fix.h, 28100); assert.equal(fix.l, 28000); assert.equal(fix.a, null);
  const f = { futures_id: "TXFF3", date: "2026-12-16 10:30:00", open: 28050, high: 28200, low: 28000, close: 28150, total_volume: 40000 };
  const fb = R(S.techLiveBar([{ ...f, total_volume: 900 }, f], "TXF", "2026-12-15", 200));
  assert.equal(fb.v, 40000); assert.equal(fb.a, 40000 * 28150 * 200);
  assert.equal(S.techLiveBar([{ ...f, date: "2026-12-16 15:10:00" }], "TXF", "2026-12-15", 200), null);   // 夜盤不收
  assert.equal(S.techLiveBar([{ ...f, date: "2026-12-16 08:44:00" }], "TXF", "2026-12-15", 200), null);
  assert.equal(R(S.techLiveBar([{ ...f, futures_id: "TXFR1" }], "TXF", "2026-12-15", 200)).c, 28150);   // 近月連續代號
  for (const bad of ["TXFF3/G3", "TXFX3", "TXFF", "MXFF3", "TX"]) assert.equal(S.techLiveBar([{ ...f, futures_id: bad }], "TXF", "2026-12-15", 200), null, bad);
  assert.equal(R(S.techLiveBar([{ ...f, futures_id: "TXFC4", total_volume: 2 }, f], "TXF", "2026-12-15", 200)).v, 40000);   // 遠月量小、取近月
  assert.equal(S.techLiveBar([f], "TXF", "2026-12-15"), null);                           // 無 mult＝現貨路徑，比 stock_id → 查無
});

// ---------- 靜態守門 ----------
const s0 = html.indexOf("// ================= 技術分析 tab"), s1 = html.indexOf("// ================= 選股二 tab");
assert.ok(s0 > 0 && s1 > s0, "找不到技術分析 tab 區段");
const sec = html.slice(s0, s1);

ok("tab 註冊：tech 排在 revenue 之後、dates 之前；render() 有自己的分支；頂列 stats 清空", () => {
  assert.ok(html.includes('["revenue","月營收"],["tech","技術分析"],["dates","日期"]'));
  const sub = html.match(/^\s*tech:"([^"]*)",/m); assert.ok(sub && sub[1].includes("支撐與壓力價位"));
  assert.ok(html.includes('else if (state.tab === "tech") techRender();'));
  assert.ok(/state\.tab === "tech"\)\{\n[^\n]*\n\s*el\.innerHTML = "";/.test(html));
});

ok("不標示（使用者 2026-11-30 裁定）：技術分析區段、SUBS.tech 與 CSS 不含「未經回測」標示句", () => {
  assert.ok(!sec.includes("未經回測") || sec.split("未經回測").length === 2, "區段內只允許頂端註解提到一次");
  assert.ok(!sec.includes("TECH_LABEL") && !html.includes("tech-label"));
  const sub2 = html.match(/^\s*tech:"([^"]*)",/m); assert.ok(sub2 && !sub2[1].includes("未經回測"));
});

ok("網路：只有 techFetch 一處 fetch、只打 TECH_API；techRender 不呼叫 techQuery（切 tab 零請求）；load() 不碰", () => {
  assert.equal(sec.split(/(?<![A-Za-z])fetch\(/).length - 1, 1);
  // 盤後暫補只讀兩支同源相對路徑、只在 techQuery 的加權指數分支內、且須為下一個交易日
  assert.ok(sec.includes('const TECH_PROV_DS = "../taiwan-flow-live-v2/data/daysummary/latest.json", TECH_PROV_INTRA = "../taiwan-flow-live-v2/data/intraday/";'));
  assert.equal(sec.split("techProvFetch(").length - 1, 2); assert.ok(sec.includes('if (TECH.code === "TAIEX" && bars.length){'));
  assert.ok(sec.includes("prevTradingDay(ds.date) !== lastD"));
  assert.ok(sec.includes('const TECH_API = "https://api.finmindtrade.com/api/v4/data";'));
  assert.equal((sec.match(/https?:\/\//g) || []).length, 1, "區段內只允許 TECH_API 一個網址");
  const rf = sec.slice(sec.indexOf("function techRender(){"), sec.indexOf("// 事件：document 級委派"));
  assert.ok(!rf.includes("techQuery(") && !rf.includes("techFetch("));
  const csp = html.match(/Content-Security-Policy" content="([^"]+)"/)[1];
  assert.ok(csp.includes("https://api.finmindtrade.com"));
});

ok("機密與隱私：token 只經 fmToken() 進 query；區段內不碰 localStorage／sessionStorage／持股清單／location／console", () => {
  assert.equal(sec.split("fmToken()").length - 1, 4);    // techFetch 組 query＋遮罩、techQuery 守門、techRender 守門
  for (const bad of ["localStorage", "sessionStorage", "HOLD_KEY", "pm_holdings", "location.", "console.", "history."]) assert.ok(!sec.includes(bad), bad);
  assert.ok(!/Error\([^)]*(p\.toString|TECH_API)/.test(sec), "錯誤訊息不得帶網址");
});

ok("安全：區段內 ${…} 直接引用資料欄位者必須包在 esc／tech* 格式函式內；控制項值過白名單", () => {
  const bad = [...sec.matchAll(/\$\{\s*((?:d|q|i|b|m|st|A)\.[A-Za-z0-9_.]+)\s*\}/g)].map(m => m[1])
    .filter(x => !/^(q\.kinds|q\.items\.length|st\.pct|st\.n|m\.n|d\.bars\.length|A\.zones\.at\.length|m\.nm|d\.futId|d\.name|d\.opt\.range)$/.test(x));
  // m.nm／d.futId／d.name 只用來組中間字串（label、title），輸出時才過 esc：
  assert.ok(sec.includes("esc(i.label)") && sec.includes("esc(title)"));
  assert.deepEqual(bad, []);
  assert.ok(sec.includes("TECH_CODE_RE.test(v)") && sec.includes("TECH_INDEX[ds.techidx]") && sec.includes("TECH_FUT[ds.techfut]"));
});

ok("櫃買不套臺指選擇權與外資台指期（驗收 B1）：只有加權指數設 futId；錯誤訊息先遮 token", () => {
  assert.ok(sec.includes('if (TECH.code === "TAIEX") futId = "TX";') && !sec.includes("if (isIdx) futId"));
  assert.ok(sec.includes('j.msg.split(tk).join("***")'));
});

ok("CSS：一律 .tech-* 前綴；支撐／壓力帶不用漲跌的紅綠色票", () => {
  const c0 = html.indexOf("/* 技術分析 tab"), c1 = html.indexOf("</style>");
  assert.ok(c0 > 0 && c1 > c0);
  const css = html.slice(c0, c1);
  for (const m of css.matchAll(/(^|[},])\s*(\.[a-zA-Z][\w-]*)/gm)) assert.ok(m[2].startsWith(".tech-"), m[2]);
  for (const line of css.split("\n").filter(l => /\.tech-z[srat]/.test(l))) assert.ok(!/#ef5b5b|#2fbf71/i.test(line), line);
});

ok("盤中即時 K 棒只在按查詢時讀、只畫不算（2026-12-16 裁定）", () => {
  assert.ok(sec.includes('TECH_SNAP_EPS = ["taiwan_stock_tick_snapshot", "taiwan_futures_snapshot"]') && sec.includes("TECH_API.replace(/data$/, \"\")"));
  assert.equal(sec.split("techLiveFetch(").length - 1, 2, "techLiveFetch 只在 techQuery 內呼叫");
  const q = sec.slice(sec.indexOf("async function techQuery(){"), sec.indexOf("// K 線圖（SVG）"));
  assert.ok(q.includes("techLiveFetch(") && q.includes("d.live = lv.bar"));
  assert.ok(!q.includes("bars.push(lv") && !q.includes("setInterval") && !sec.includes("setInterval") && !sec.includes("setTimeout"), "不輪詢、不進 d.bars");
  const rf = sec.slice(sec.indexOf("function techRender(){"), sec.indexOf("// 事件：document 級委派"));
  assert.ok(rf.includes("techAnalyze(d.bars,") && !rf.includes("d.live]") && rf.includes("不計入價位計算"));
  assert.ok(sec.includes("const bars = d.live ? techAgg([...A.win, d.live], A.per) : A.pbars"));
  assert.ok(sec.includes('class="tech-lvtag">盤中</text>') && !html.includes("tech-klv"), "盤中那一根用一般顏色、頂端標盤中（2026-12-16 改裁定不用淡色）");
});

ok("index.html 內嵌 script 整段可編譯", () => {
  const m = html.match(/<script>([\s\S]*?)<\/script>/); assert.ok(m); new vm.Script(m[1], { filename: "index.html<script>" });
});
console.log(`\n${n} 項全部通過`);
