# src/build_overview.py — 「市場總覽」tab 的兩張交集表（2026-11-12 使用者裁定：標示後先上線）
#
# 規格與驗收條件正本：docs/market-overview.md（§3 為本檔的定案內容）。
# 寫：data/overview/latest.json ＋ data/overview/daily/<date>.json（每日快照，事後驗證用）。
# 前端（index.html「市場總覽」tab）只渲染、不重算——交集口徑只有這一份實作。
#
# 鐵律 8：交集表依「出現在幾個來源清單」排序，屬新的候選排序、**無回測依據**；使用者 2026-11-12 裁定
# 標示「AI 研判，未經回測，非保證」後上線，列入事後驗證。
# 兩側：資金流入側（頂層 side／sectors／stocks，2026-11-12）＋資金流出側（頂層 out，2026-11-13 追加，規格 §6）。
# 流出側＝同一批來源函式與同一套計票邏輯換方向參數（SIDES），沒有第二份實作；定案見本檔 SIDES 上方與規格 §6.1。
#
# 來源（各自獨立 try；讀不到／形狀不合＝status "fail"、不計入，其餘照算）：
#   類股（主鍵＝產業鏈「產業」，47 條；flows chain／classify.c／chain_daily 三者同一套命名，2026-11-12 實查）
#     A 產業鏈資金流：taiwan-flows sector_ranges_lite.json windows.r5 chain/total 淨買金額 >0 前 10（基準日＝r5.end）
#     B 籌碼雷達：同檔 r5 對 r20，index.html radarPoints(…,"chain","total") 的 acc_in（加速流入）象限
#       ※ A、B 同檔同窗、不獨立 → 同一個計票群組「法人資金流」，兩者皆中也只算 1 票（見 GROUP_NAMES 上方說明）
#     C 主動 ETF 次產業加碼前 10：taiwan-flow-live-v2 aetf/diff.json subs（val>0），經 classify.json 的
#       (產業, 次產業) 配對上卷；一個次產業名對到多個產業時不上卷（列入 unmapped）
#     D 連湧／新湧次產業：taiwan-flow-live-v2 morning.json signals.cont_subs＋new_subs，同法上卷；
#       資料日＝recap.baseline_date（前一交易日的資料）→ 晚間建置時 stale、不計入；隔天早上 morning.json 更新後再建置則計入
#     E 日級輪動雷達：chain_daily/series.json，index.html rrgdPersistList 的「改善」「領先」（連續 3 日）
#   個股（主鍵＝代號）
#     a 外資投信同步買超 Top30：taiwan-flows latest.json pages.sync.sync_buy（基準日＝latest.date）
#     b 主動 ETF 跨 ETF 加碼共識：aetf/diff.json stocks，by 中 >0 的 ETF 數 ≥2（同 index.html aetfInsight 的 nBuyers）
#     c 選股二追蹤名單：data/pick2/track.json tracking
#     d 月營收 Beat／高預期仍Beat：data/revenue/<latest>.json（月頻，容許窗見 revenue_valid）
#     e 千張大戶週增前 20：data/diag/diag.json，index.html radarHolders(diag,"all").up（週頻，容許窗 HOLDER_MAX_AGE_DAYS）
#     f 彙總分析精華標的：**不納入**（標題格式逐場不同，方向無法可靠解析；見 docs/market-overview.md §3.2）
#
# §8（2026-11-28，只增欄位、不改任何判定）：每個來源帶 metrics（數值欄的 label／單位／小數位／是否帶正負），
# 項目帶 m（該來源用來入選的實際數值）、rank、tag、viam（C：各入選次產業自己的金額，不帶上卷合計——會重複計算）；個股層的項目與交集列帶 px（diag 的收盤與漲跌）。
# 各欄取自哪個實檔欄位、單位與取不到者，見 docs/market-overview.md §8.1 定案表。
#
# §9（2026-11-30，只增欄位、不改任何判定）：交集列 streak（連續上榜的每日快照天數）＋層級 streak_from；C 項目 m.net（去重後合計，
# 見 c_dedup_net）；來源 rank_label（名次的方向詞）、short（條目短名）、list_desc（各來源清單的顯示方向）、net_skipped；metrics 的 tip（口徑短提示）。
# 定案見 docs/market-overview.md §9.3。
#
# B／E／e／b 為前端口徑的 Python 移植，tests/test_overview_build.py 以 node 抽 index.html 對跑、逐位比對。
#
# 冪等：generated_at 以外內容相同時不重寫檔（不產生 commit 噪音）。
# 失敗處理：類股與個股兩層的基準來源（A、a）都讀不到 → 不寫檔、exit 2。
#
# 用法：
#   python src/build_overview.py                       # 正式：跨 repo 檔走 raw main，本 repo 檔讀磁碟
#   python src/build_overview.py --src-root /home/user # 跨 repo 檔改讀本機 checkout（或環境變數 OVERVIEW_SRC_ROOT）
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/shihpc/{repo}/main/{path}"
TAIPEI = dt.timezone(dt.timedelta(hours=8))
LABEL = "AI 研判，未經回測，非保證"
SCHEMA = 1
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
CODE_RE = re.compile(r"^\d{4}[0-9A-Z]{0,2}$")

TOP_A = 10                 # A：淨買（流出側：淨賣）金額前 10
TOP_C = 10                 # C：次產業加碼（流出側：減碼）前 10
VIA_NOTE_C = "各次產業金額；同一持股可能同屬多個次產業，不可相加"    # 沒有去重後合計時（diff.etfs 或 classify 不可用）
VIA_NOTE_C_NET = "次產業金額不可相加；合計已去重，只含入選次產業"                    # §9.1-2
STREAK_MAX = 400           # 連續上榜天數往回數的上限（防呆；每日快照自 2026-11-12 起）
RADAR_MIN_N = 8            # ＝index.html RADAR_MIN_N
RRGD_N, RRGD_K, RRGD_PERSIST = 12, 10, 3   # ＝index.html RRGD_N／RRGD_K／RRGD_PERSIST
HOLDER_TOP = 20            # ＝index.html radarHolders 的 slice(0,20)
HOLDER_MAX_AGE_DAYS = 10   # e（週頻）：集保資料日距基準日 0–10 個日曆日內才計入
REV_CLS = ("高預期仍Beat", "Beat")
REV_CLS_OUT = ("低預期仍Miss", "Miss")
REV_VALID_UNTIL_DAY = 15   # d（月頻）：營收月份 M 自 M+1 月 1 日起、至 M+2 月 15 日止計入（2026-12-10 起月初即有初版月檔，總覽照用，見 docs/revenue-beatmiss.md §8.1）
MIN_VALID = 2              # 有效來源少於 2 個時該表不輸出列
FETCH_TIMEOUT = 30

SRC_FILES = {
    "sr": ("taiwan-flows", "data/sector_ranges_lite.json"),
    "tf": ("taiwan-flows", "data/latest.json"),
    "diff": ("taiwan-flow-live-v2", "data/aetf/diff.json"),
    "morning": ("taiwan-flow-live-v2", "data/morning.json"),
    "series": ("taiwan-flow-live-v2", "data/chain_daily/series.json"),
    "classify": ("taiwan-flow-live-v2", "data/classify.json"),
}


# ---------- JS 語意輔助 ----------

def fin(v) -> bool:
    """JS `typeof v === "number" && isFinite(v)`"""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def norm_date(v):
    """'2026/11/12'／'2026-11-12…' → '2026-11-12'；不合回 None"""
    if not isinstance(v, str):
        return None
    s = v[:10].replace("/", "-")
    return s if DATE_RE.match(s) else None


def _s(v) -> str:
    return v if isinstance(v, str) else ""


def js_round(x: float) -> float:
    """JS Math.round：最接近的整數，.5 往 +∞（half-up）。與 src/build_pick2.py 的 js_round 同一定義。"""
    f = math.floor(x)
    return float(f + 1) if x - f >= 0.5 else float(f)


def rnd(v, dp: int):
    """有限數 → JS `Math.round(v * 10**dp) / 10**dp`；其餘（None／字串／bool／NaN／inf）一律 None。輸出因此必為合法 JSON。"""
    if not fin(v):
        return None
    k = 10 ** dp
    r = js_round(v * k) / k
    return r if math.isfinite(r) else None


def _mt(k, label, unit, digits, signed=False, tip=None):
    """來源的數值中繼資料一欄：前端依此通用渲染（label／unit／tip 視為外來字串、一律 esc）。tip（§9.1-6）＝口徑短提示，沒有就不寫。"""
    m = {"k": k, "label": label, "unit": unit, "digits": digits, "signed": signed}
    if tip:
        m["tip"] = tip
    return m


# ---------- 口徑移植：籌碼雷達（index.html radarQuad／radarPoints） ----------

def radar_quad(x: float, y: float) -> str:
    if x >= 0:
        return "acc_in" if y >= 0 else "slow_in"
    return "acc_out" if y < 0 else "slow_out"


def radar_points(r5, r20, classify: str, inv: str) -> list[dict]:
    def pick(w):
        try:
            v = w["classifications"][classify]["investors"][inv]
        except (KeyError, TypeError):
            return []
        return v if isinstance(v, list) else []

    def td(w):
        if not isinstance(w, dict):
            return 0
        return w.get("trading_days") or (len(w["dates"]) if isinstance(w.get("dates"), list) else 0) or 0

    d5, d20 = td(r5), td(r20)
    if not d5 or not d20:
        return []
    m5 = {r["sector"]: r for r in pick(r5) if isinstance(r, dict) and isinstance(r.get("sector"), str)}
    out = []
    for b in pick(r20):
        if not isinstance(b, dict) or not isinstance(b.get("sector"), str):
            continue
        a = m5.get(b["sector"])
        if a is None or not (fin(b.get("n")) and b["n"] >= RADAR_MIN_N):
            continue
        if not fin(b.get("net_amt_k")) or not fin(a.get("net_amt_k")):
            continue   # 前端此時會得到 NaN；後端直接不列（實檔無此情形）
        v20, v5 = b["net_amt_k"] / 1e5, a["net_amt_k"] / 1e5
        x = v20 / d20
        y = v5 / d5 - x
        out.append({"sector": b["sector"], "n": b["n"], "v20": v20, "v5": v5, "x": x, "y": y, "q": radar_quad(x, y),
                    "a5": v5 / d5})   # a5＝近 5 日日均（億／日；§8 顯示用，前端 radarPoints 沒有這一欄，等於 y + x 的未相減版）
    out.sort(key=lambda p: (-p["v20"], p["sector"]))
    return out


# ---------- 口徑移植：千張大戶（index.html radarHolders，ind="all" 的 up 清單） ----------

def radar_holders(diag) -> dict:
    """回 {up, down, cover, hdd}：up＝hdw>0 依 hdw 遞減前 20；down＝hdw<0 依 hdw 遞增前 20；同值依代號"""
    st = diag.get("stocks") if isinstance(diag, dict) else None
    st = st if isinstance(st, dict) else {}
    al = []
    for code, s in st.items():
        if not isinstance(s, dict) or not fin(s.get("hdw")):
            continue
        n = s.get("n")
        al.append({"code": code, "name": "" if n is None else str(n), "hdw": s["hdw"],
                   "hdd": s["hdd"] if isinstance(s.get("hdd"), str) else None})
    hdd = None
    for r in al:
        if r["hdd"] and (hdd is None or r["hdd"] > hdd):
            hdd = r["hdd"]
    up = sorted((r for r in al if r["hdw"] > 0), key=lambda r: (-r["hdw"], r["code"]))[:HOLDER_TOP]
    down = sorted((r for r in al if r["hdw"] < 0), key=lambda r: (r["hdw"], r["code"]))[:HOLDER_TOP]
    return {"up": up, "down": down, "cover": len(al), "hdd": hdd}


radar_holders_up = radar_holders   # 舊名（流入側測試沿用）


# ---------- 口徑移植：日級輪動雷達（index.html RRGD-PURE 區段） ----------

def rrgd_cum_index(rets, base=100):
    out, v, broken, started = [], base, False, False
    for r in rets:
        if broken:
            out.append(None)
            continue
        out.append(v)
        if r is None:
            if started:
                broken = True
            continue
        started = True
        v *= (1 + r)
    return out


def rrgd_roll_mean_sd(xs, n):
    mu, sd = [None] * len(xs), [None] * len(xs)
    for t in range(n - 1, len(xs)):
        w = xs[t - n + 1:t + 1]
        if any(v is None for v in w):
            continue
        m = 0.0
        for v in w:
            m += v
        m /= n
        mu[t] = m
        s = 0.0
        for v in w:
            s += (v - m) * (v - m)
        sd[t] = math.sqrt(s / (n - 1)) if n > 1 else 0
    return mu, sd


def rrgd_zscore100(xs, n):
    mu, sd = rrgd_roll_mean_sd(xs, n)
    out = [None] * len(xs)
    for t in range(len(xs)):
        if xs[t] is None or mu[t] is None or not sd[t]:
            continue
        out[t] = 100 + (xs[t] - mu[t]) / sd[t]
    return out


def rrgd_price_coords(chain_rets: dict, bench_ret, n, k) -> dict:
    bi = rrgd_cum_index(bench_ret)
    out = {}
    for name, rets in chain_rets.items():
        ci = rrgd_cum_index(rets)
        rs = [None if (v is None or not bi[t]) else 100 * v / bi[t] for t, v in enumerate(ci)]
        rat = rrgd_zscore100(rs, n)
        roc = [None if (t < k or v is None or not rat[t - k]) else 100 * (v / rat[t - k] - 1) for t, v in enumerate(rat)]
        mom = rrgd_zscore100(roc, n)
        out[name] = [None if (v is None or mom[t] is None) else (v, mom[t]) for t, v in enumerate(rat)]
    return out


def rrgd_quad(r, m) -> str:
    if r >= 100:
        return "領先" if m >= 100 else "轉弱"
    return "改善" if m >= 100 else "落後"


def rrgd_persist_list(coords: dict, t: int, q: str, n: int, sort_key: int = 1) -> list[str]:
    out = []
    for name, arr in coords.items():
        ok = True
        for j in range(n):
            i = t - j
            if i < 0 or not arr[i] or rrgd_quad(arr[i][0], arr[i][1]) != q:
                ok = False
                break
        if ok:
            out.append(name)
    out.sort(key=lambda nm: (-coords[nm][t][sort_key], nm))
    return out


def rrgd_prep(j) -> dict:
    """＝index.html rrgdPrep；格式異常 raise ValueError"""
    if (not isinstance(j, dict) or not isinstance(j.get("dates"), list) or not j["dates"]
            or not isinstance(j.get("chains"), dict) or not isinstance(j.get("market"), dict)
            or not isinstance(j["market"].get("ret_ew"), list)):
        raise ValueError("series.json 格式異常")
    T, rets = len(j["dates"]), {}
    for name, c in j["chains"].items():
        if not isinstance(c, dict) or not isinstance(c.get("ret_ew"), list) or len(c["ret_ew"]) != T:
            raise ValueError(f"series.json 格式異常（{name}）")
        rets[name] = c["ret_ew"]
    coords = rrgd_price_coords(rets, j["market"]["ret_ew"], RRGD_N, RRGD_K)
    names = list(coords.keys())
    need = max(2, len(names) // 2)
    valid = [t for t in range(T) if sum(1 for nm in names if coords[nm][t]) >= need]
    if not valid:
        raise ValueError("series.json 資料不足")
    return {"coords": coords, "valid": valid, "names": names}


# ---------- 口徑移植：主動 ETF 跨 ETF 共識（index.html aetfInsight 的 nBuyers(s)>=2／nSellers(s)>=2） ----------

def aetf_n_buyers(s, sign: int = 1) -> int:
    """sign=1＝nBuyers（by 為正的 ETF 數）；sign=-1＝nSellers（by 為負的 ETF 數）"""
    by = s.get("by") if isinstance(s, dict) else None
    if not isinstance(by, dict):
        return 0
    return sum(1 for v in by.values() if fin(v) and sign * v > 0)


def aetf_co_buy(diff, sign: int = 1) -> list[dict]:
    st = diff.get("stocks") if isinstance(diff, dict) else None
    return [s for s in (st if isinstance(st, list) else []) if aetf_n_buyers(s, sign) >= 2]


# ---------- 次產業 → 產業 上卷 ----------

def sub_parents(classify) -> dict[str, list[str]] | None:
    """classify.json map[code].p＝[[產業, 次產業], …] → {次產業: [產業…]}；形狀不合回 None"""
    mp = classify.get("map") if isinstance(classify, dict) else None
    if not isinstance(mp, dict) or not mp:
        return None
    out: dict[str, set] = {}
    for v in mp.values():
        for p in (v.get("p") if isinstance(v, dict) and isinstance(v.get("p"), list) else []):
            if isinstance(p, list) and len(p) == 2 and isinstance(p[0], str) and isinstance(p[1], str):
                out.setdefault(p[1], set()).add(p[0])
    return {k: sorted(v) for k, v in out.items()} or None


def roll_up(subs: list[str], parents: dict[str, list[str]], vals: dict | None = None):
    """回 (items=[{key, via:[次產業…]}], unmapped=[次產業…])。只收**唯一**對到一個產業的次產業。
    vals（§8，選填）＝{次產業: 金額（元）}：給了就在每個 item 附 viam（各入選次產業自己的金額，億）。
    **刻意不帶上卷合計與名次**：同一檔個股常同屬多個次產業，各次產業的金額各自含它，相加會把同一筆持股變動重複計算。
    只附加欄位，items 的成員與順序不變。"""
    via: dict[str, list[str]] = {}
    unmapped = []
    for s in subs:
        ps = parents.get(s) or []
        if len(ps) == 1:
            via.setdefault(ps[0], []).append(s)
        else:
            unmapped.append(s)
    items = [{"key": k, "via": v} for k, v in sorted(via.items())]
    if vals is not None:
        for it in items:
            it["viam"] = {s: rnd(vals[s] / 1e8, 2) for s in it["via"]}
    return items, unmapped


def code_pairs(classify) -> dict[str, set] | None:
    """classify.json map[code].p → {代號: {(產業, 次產業), …}}；形狀不合回 None"""
    mp = classify.get("map") if isinstance(classify, dict) else None
    if not isinstance(mp, dict) or not mp:
        return None
    out = {}
    for code, v in mp.items():
        ps = {(p[0], p[1]) for p in (v.get("p") if isinstance(v, dict) and isinstance(v.get("p"), list) else [])
              if isinstance(p, list) and len(p) == 2 and isinstance(p[0], str) and isinstance(p[1], str)}
        if ps:
            out[code] = ps
    return out or None


def c_dedup_net(diff, pairs, items):
    """§9.1-2：C 各項目（產業）的**去重後合計**（元）。回 ({產業: 元｜None}, 範圍內金額不是有限數而未計的筆數)；算不了回 (None, 0)。
    路徑＝diff.etfs[<ETF>].buy＋.sell 逐筆 (ETF, 個股) 的 val（ETF 維度的唯一正確路徑；不可走 subs[].detail[]，會重複計算）。
    範圍＝該產業**入選次產業**（項目的 via）的聯集：一筆 (ETF, 個股) 只要屬於其中任一個次產業就計入，且**只計一次**。
    只取 d1 等於 primary_date 的 ETF——diff.subs／stocks 本來就只由這些 ETF 組成，口徑才對得上（單一次產業的項目，合計＝該次產業金額）。
    某產業範圍內一筆有限數都沒有 → None（不當 0）。"""
    etfs = diff.get("etfs") if isinstance(diff, dict) else None
    prim = norm_date(diff.get("primary_date")) if isinstance(diff, dict) else None
    if not isinstance(etfs, dict) or not etfs or not pairs or not prim:
        return None, 0
    want = {(it["key"], s) for it in items for s in it.get("via") or []}
    tot: dict[str, float] = {}
    skipped = 0
    for e in etfs.values():
        if not isinstance(e, dict) or norm_date(e.get("d1")) != prim:
            continue
        for side_rows in (e.get("buy"), e.get("sell")):
            for r in side_rows if isinstance(side_rows, list) else []:
                if not isinstance(r, dict) or not isinstance(r.get("c"), str):
                    continue
                inds = {p[0] for p in pairs.get(r["c"], ()) if p in want}   # set：同一筆在同一產業只計一次
                if not inds:
                    continue
                if not fin(r.get("val")):
                    skipped += 1
                    continue
                for k in inds:
                    tot[k] = tot.get(k, 0) + r["val"]
    return {it["key"]: tot.get(it["key"]) for it in items}, skipped


# ---------- 容許窗 ----------

def _d(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def revenue_valid(month: str, base: str) -> bool:
    """營收月份 M（YYYY-MM）：基準日落在 [M+1 月 1 日, M+2 月 REV_VALID_UNTIL_DAY 日] 才計入"""
    y, m = int(month[:4]), int(month[5:7])
    y1, m1 = (y + 1, 1) if m == 12 else (y, m + 1)
    y2, m2 = (y1 + 1, 1) if m1 == 12 else (y1, m1 + 1)
    return dt.date(y1, m1, 1) <= _d(base) <= dt.date(y2, m2, REV_VALID_UNTIL_DAY)


def holder_valid(hdd: str, base: str) -> bool:
    return 0 <= (_d(base) - _d(hdd)).days <= HOLDER_MAX_AGE_DAYS


# ---------- 方向參數（流入側／流出側共用同一批來源函式；docs/market-overview.md §6） ----------
# 流出側各來源是流入側的鏡像，逐項打開實檔核對後定案（2026-11-13）：
#   A′ 同檔同窗，net_amt_k<0 依淨賣金額（絕對值）遞減前 10          → sign=-1
#   B′ radarQuad 的 acc_out（加速流出：近 20 日日均 <0 且近 5 日日均 < 近 20 日日均）——acc_in 的嚴格鏡像；
#      另一個流出象限 slow_out（流出放緩）不保證近 5 日為淨賣，不取。acc_out 保證近 5 日淨額 <0 → A′、B′ 仍併「法人資金流」一組
#   C′ diff.subs 中 val<0 依減碼金額遞減前 10，上卷規則同 C
#   D′ 不納入：morning.json 的 signals 只有 cont_subs／new_subs／dual（都是湧入側），沒有退潮類訊號
#   E′ rrgdPersistList 對四個象限名通用；改善（RS<100、動能≥100）的鏡像＝轉弱（RS≥100、動能<100），領先的鏡像＝落後。
#      前端 rrgd tab 只列改善／領先兩份清單，流出側以同一純函式換象限名取得，不另創口徑
#   a′ latest.json pages.sync.sync_sell   b′ aetfInsight 的 nSellers(s)>=2（by 為負的 ETF 數）
#   c′ 不納入（追蹤名單只有選入）   d′ cls ∈ 低預期仍Miss／Miss   e′ radarHolders(diag,"all").down
SIDES = {
    "in": {"sign": 1, "quad": "acc_in", "rrgd": (("改善", 1), ("領先", 0)), "sync": "sync_buy",
           "rev_cls": REV_CLS, "holders": "up"},
    "out": {"sign": -1, "quad": "acc_out", "rrgd": (("轉弱", 1), ("落後", 0)), "sync": "sync_sell",
            "rev_cls": REV_CLS_OUT, "holders": "down"},
}


# ---------- 來源抽取（每個回 {date,items,note?}；失敗 raise；side＝"in"｜"out"） ----------

def src_A(sr, side="in"):
    sg = SIDES[side]["sign"]
    r5 = sr["windows"]["r5"]
    rows = r5["classifications"]["chain"]["investors"]["total"]
    date = norm_date(r5.get("end")) or norm_date(sr.get("date"))
    if not date or not isinstance(rows, list):
        raise ValueError("形狀不合")
    pos = [r for r in rows if isinstance(r, dict) and isinstance(r.get("sector"), str)
           and fin(r.get("net_amt_k")) and sg * r["net_amt_k"] > 0]
    pos.sort(key=lambda r: (-sg * r["net_amt_k"], r["sector"]))
    return {"date": date, "metrics": [_mt("net", "近5日淨額", "億", 2, True)], "rank_label": "淨買" if sg > 0 else "淨賣",
            "items": [{"key": r["sector"], "m": {"net": rnd(r["net_amt_k"] / 1e5, 2)}, "rank": i + 1} for i, r in enumerate(pos[:TOP_A])]}


def src_B(sr, side="in"):
    quad = SIDES[side]["quad"]
    w = sr["windows"]
    date = norm_date(w["r5"].get("end")) or norm_date(sr.get("date"))
    if not date:
        raise ValueError("形狀不合")
    pts = radar_points(w["r5"], w["r20"], "chain", "total")
    if not pts:
        raise ValueError("r5／r20 無可比類股")
    return {"date": date, "metrics": [_mt("a5", "近5日日均", "億/日", 2, True), _mt("a20", "近20日日均", "億/日", 2, True)],
            "list_desc": SIDES[side]["sign"] > 0,
            "items": [{"key": p["sector"], "m": {"a5": rnd(p["a5"], 2), "a20": rnd(p["x"], 2)}}
                      for p in sorted(pts, key=lambda p: p["sector"]) if p["q"] == quad]}


def src_C(diff, parents, side="in", pairs=None):
    sg = SIDES[side]["sign"]
    date = norm_date(diff.get("primary_date"))
    subs = diff.get("subs")
    if not date or not isinstance(subs, list):
        raise ValueError("形狀不合")
    pos = [s for s in subs if isinstance(s, dict) and isinstance(s.get("name"), str) and fin(s.get("val")) and sg * s["val"] > 0]
    pos.sort(key=lambda s: (-sg * s["val"], s["name"]))
    names = [s["name"] for s in pos[:TOP_C]]
    # C 沒有項目層的數值欄（metrics 為空）；viam 的單位與格式另由 via_metric 說明，via_note 是畫面上的短說明
    vmeta = {"metrics": [], "via_metric": _mt("val", "主動淨額", "億", 2, True), "via_note": VIA_NOTE_C, "short": "主動 ETF 次產業"}
    if parents is None:
        return {"date": date, "items": [], "subs": names, "listed": True, **vmeta,
                "note": "次產業對映檔（classify.json）讀不到，無法上卷到產業：另列、不計入交集"}
    vals = {}
    for s in pos[:TOP_C]:
        vals.setdefault(s["name"], s["val"])    # 同名只取第一筆（實檔次產業名不重複）
    items, unmapped = roll_up(names, parents, vals)
    # §9.1-2：去重後合計（只增欄位；成員、順序、viam 都不動，仍不帶 rank）。算不了（沒有 etfs 或個股對映）就維持沒有合計的舊形狀
    net, skipped = c_dedup_net(diff, pairs, items)
    if net is not None:
        for it in items:
            it["m"] = {"net": rnd(net[it["key"]] / 1e8, 2) if fin(net[it["key"]]) else None}
        vmeta.update({"metrics": [_mt("net", "入選次產業合計", "億", 2, True, "只含下列入選次產業，同一筆 ETF×個股只計一次；不是整個產業的淨額")],
                      "via_note": VIA_NOTE_C_NET, "list_desc": sg > 0})
        if skipped:
            vmeta["net_skipped"] = skipped   # 範圍內金額不是有限數而未計入合計的 (ETF, 個股) 筆數（不靜默；前端在收合的來源說明內顯示）
    return {"date": date, "items": items, "subs": names, "unmapped": unmapped, **vmeta}


def src_D(morning, parents, side="in"):
    if side != "in":
        raise ValueError("流出側無對應來源")   # 防呆：流出側的 defs 不含 D，不會走到
    sig = morning.get("signals")
    date = norm_date((morning.get("recap") or {}).get("baseline_date"))
    if not isinstance(sig, dict) or not date:
        raise ValueError("形狀不合")
    names = []
    for k in ("cont_subs", "new_subs"):
        for s in (sig.get(k) if isinstance(sig.get(k), list) else []):
            if isinstance(s, str) and s not in names:
                names.append(s)
    if parents is None:
        return {"date": date, "items": [], "subs": names, "listed": True,
                "note": "次產業對映檔（classify.json）讀不到，無法上卷到產業：另列、不計入交集"}
    items, unmapped = roll_up(names, parents)
    return {"date": date, "items": items, "subs": names, "unmapped": unmapped, "metrics": [],   # 來源檔只有次產業名、沒有數值
            "stale_note": "資料日為前一交易日（morning.json 的連湧／新湧由前一交易日的資料算出），與基準日不同：另列、不計入"}


def src_E(series, side="in"):
    p = rrgd_prep(series)
    t = p["valid"][-1]
    date = norm_date(series["dates"][t])
    if not date:
        raise ValueError("日期不合")
    items = []
    for q, sort_key in SIDES[side]["rrgd"]:
        items += [{"key": k, "via": [q], "m": {"rs": rnd(p["coords"][k][t][0], 2), "mom": rnd(p["coords"][k][t][1], 2)}}
                  for k in rrgd_persist_list(p["coords"], t, q, RRGD_PERSIST, sort_key)]
    return {"date": date, "metrics": [_mt("rs", "RS-Ratio", "", 2, tip="100 為分界"), _mt("mom", "RS-Momentum", "", 2, tip="100 為分界")],
            "list_desc": SIDES[side]["sign"] > 0,
            "items": sorted(items, key=lambda x: x["key"])}


def _stock_item(code, name, **extra):
    """extra（§8）：m／rank／tag 等附加欄位，接在 key、name 之後；值為 None 的不寫。"""
    if not isinstance(code, str) or not CODE_RE.match(code):
        return None
    return {"key": code, "name": _s(name), **{k: v for k, v in extra.items() if v is not None}}


def _yi_k(v):
    """千元 → 億（兩位小數）"""
    return rnd(v / 1e5, 2) if fin(v) else None


def src_a(tf, side="in"):
    date = norm_date(tf.get("date"))
    rows = tf["pages"]["sync"][SIDES[side]["sync"]]
    if not date or not isinstance(rows, list):
        raise ValueError("形狀不合")
    # rank＝在來源檔該清單中的位置（1 起算；實檔依強度 strength_k 遞減排好）
    items = [x for x in (_stock_item(r.get("code"), r.get("name"), rank=i + 1,
                                     m={"f": _yi_k(r.get("f_amt_k")), "t": _yi_k(r.get("t_amt_k")), "str": _yi_k(r.get("strength_k"))})
                         for i, r in enumerate(rows) if isinstance(r, dict)) if x]
    return {"date": date, "items": items, "rank_label": "同步買超" if side == "in" else "同步賣超",
            "metrics": [_mt("f", "外資", "億", 2, True), _mt("t", "投信", "億", 2, True),
                        _mt("str", "強度", "億", 2, tip="＝外資與投信金額較小者")]}


def src_b(diff, side="in"):
    date = norm_date(diff.get("primary_date"))
    if not date or not isinstance(diff.get("stocks"), list):
        raise ValueError("形狀不合")
    sg = SIDES[side]["sign"]
    items = [x for x in (_stock_item(s.get("c"), s.get("n"),
                                     m={"n": aetf_n_buyers(s, sg), "val": rnd(s["val"] / 1e8, 2) if fin(s.get("val")) else None})
                         for s in aetf_co_buy(diff, sg)) if x]
    # list_desc：第一項是同向 ETF 檔數（不帶號），兩側都由多到少（流出側若由小到大會把共識最少的排最前）
    return {"date": date, "items": items, "list_desc": True,
            "metrics": [_mt("n", "同向ETF", "檔", 0), _mt("val", "全部 ETF 主動淨額", "億", 2, True, "含反向操作的 ETF，不是只加同向的")]}


def src_c(track, side="in"):
    if side != "in":
        raise ValueError("流出側無對應來源")   # 防呆：流出側的 defs 不含 c
    date = norm_date(track.get("date"))
    rows = track.get("tracking")
    if track.get("schema") != 1 or not date or not isinstance(rows, list):
        raise ValueError("形狀不合")
    items = [x for x in (_stock_item(r.get("code"), r.get("name"), m={"score": rnd(r.get("last_score"), 1)})
                         for r in rows if isinstance(r, dict)) if x]
    return {"date": date, "items": items, "metrics": [_mt("score", "多空總分", "分", 1)], "list_desc": True}


def src_d(rev, side="in"):
    month = rev.get("month")
    rows = rev.get("rows")
    if not isinstance(month, str) or not MONTH_RE.match(month) or not isinstance(rows, list):
        raise ValueError("形狀不合")
    items = [x for x in (_stock_item(r.get("code"), r.get("name"), tag=r.get("cls"),
                                     m={"sur": rnd(r.get("sur"), 1), "yoy": rnd(r.get("yoy"), 1)})
                         for r in rows if isinstance(r, dict) and r.get("cls") in SIDES[side]["rev_cls"]) if x]
    return {"date": month, "items": items, "short": "月營收", "list_desc": side == "in",
            "metrics": [_mt("sur", "驚喜", "%", 1, True), _mt("yoy", "年增", "%", 1, True)]}


def src_e(diag, side="in"):
    h = radar_holders(diag)
    if not h["cover"] or not h["hdd"] or not DATE_RE.match(h["hdd"]):
        raise ValueError("無大戶資料或集保資料日不合")
    items = [x for x in (_stock_item(r["code"], r["name"], m={"hdw": rnd(r["hdw"], 2)}, rank=i + 1)
                         for i, r in enumerate(h[SIDES[side]["holders"]])) if x]
    return {"date": h["hdd"], "items": items, "metrics": [_mt("hdw", "大戶持股比率週變化", "百分點", 2, True)],
            "rank_label": "大戶增加" if side == "in" else "大戶減少"}


# ---------- 交集 ----------

# 計票群組（group）：同一群組內命中幾個來源都只算 1 票。A、B 讀同一個檔的同一個 r5 窗，而 acc_in 的定義
# （近 20 日日均 ≥0 且近 5 日日均 ≥ 近 20 日日均）保證近 5 日淨額不為負——B 的成員只要進 A 前 10 就必然兩者皆中，
# 不是兩個獨立來源，故併為「法人資金流」一組。個股層逐對查過，沒有「同檔同窗、其一成立即保證另一成立」的來源對
# （c 的多空總分 12 項中有 1 項用到 e 的 hdw，但不構成保證），各自成組。
GROUP_NAMES = {"flow": "法人資金流"}
SECTOR_DEFS = [
    ("A", "產業鏈資金流：近 5 日三大法人淨買前 10", "daily", "flow"),
    ("B", "籌碼雷達：近 5 日對近 20 日「加速流入」象限", "daily", "flow"),
    ("C", "主動 ETF 次產業加碼前 10（上卷到產業）", "daily", "C"),
    ("D", "連湧／新湧次產業（上卷到產業）", "daily", "D"),
    ("E", "日級輪動雷達：連續 3 日「改善」或「領先」", "daily", "E"),
]
STOCK_DEFS = [
    ("a", "外資投信同步買超 Top30", "daily", "a"),
    ("b", "主動 ETF 跨 ETF 加碼共識（≥2 檔同買）", "daily", "b"),
    ("c", "選股二追蹤名單", "daily", "c"),
    ("d", "月營收 Beat／高預期仍Beat", "monthly", "d"),
    ("e", "千張大戶週增前 20", "weekly", "e"),
]
# 流出側（§6.1）：id 與流入側相同（位於頂層 out 之下，不會混淆），名稱寫明方向；A、B 同樣併「法人資金流」一組
# （acc_out 保證近 5 日淨額 <0，與流入側同型的互相保證）。個股層逐對查過，沒有同檔同窗且互相保證的來源對。
SECTOR_DEFS_OUT = [
    ("A", "產業鏈資金流：近 5 日三大法人淨賣前 10", "daily", "flow"),
    ("B", "籌碼雷達：近 5 日對近 20 日「加速流出」象限", "daily", "flow"),
    ("C", "主動 ETF 次產業減碼前 10（上卷到產業）", "daily", "C"),
    ("E", "日級輪動雷達：連續 3 日「轉弱」或「落後」", "daily", "E"),
]
STOCK_DEFS_OUT = [
    ("a", "外資投信同步賣超 Top30", "daily", "a"),
    ("b", "主動 ETF 跨 ETF 減碼共識（≥2 檔同賣）", "daily", "b"),
    ("d", "月營收 Miss／低預期仍Miss", "monthly", "d"),
    ("e", "千張大戶週減前 20", "weekly", "e"),
]


def _excluded(sid, name, note):
    return {"id": sid, "name": name, "freq": "daily", "group": sid, "date": None, "ok": False, "stale": False,
            "counted": False, "status": "excluded", "n": 0, "items": [], "note": note}


EXCLUDED_D_OUT = _excluded("D", "連湧／新湧次產業的流出側對應", "不納入：morning.json 的 signals 只有連湧／新湧（湧入側），沒有退潮類訊號，無對應來源")
EXCLUDED_C_OUT = _excluded("c", "選股二追蹤名單的流出側對應", "不納入：追蹤名單只有選入、沒有流出側名單，無對應來源")
SIDE_DEFS = {"in": (SECTOR_DEFS, STOCK_DEFS), "out": (SECTOR_DEFS_OUT, STOCK_DEFS_OUT)}
EXCLUDED_F = {"id": "f", "name": "彙總分析精華標的", "freq": "daily", "group": "f", "date": None, "ok": False, "stale": False,
              "counted": False, "status": "excluded", "n": 0, "items": [],
              "note": "不納入：彙總分析為 AI 自由文字，標題格式逐場不同，方向無法可靠解析"}


def judge(defs, got: dict, base_id: str, valid_fn) -> tuple[str | None, list[dict]]:
    """got[id]＝抽取結果 dict 或 Exception。回 (base_date, sources)"""
    b = got.get(base_id)
    base = b["date"] if isinstance(b, dict) else None
    out = []
    for sid, name, freq, grp in defs:
        g = got.get(sid)
        s = {"id": sid, "name": name, "freq": freq, "group": grp, "date": None, "ok": False, "stale": False,
             "counted": False, "status": "fail", "n": 0, "items": []}
        if not isinstance(g, dict):
            s["note"] = "讀取失敗或形狀不合" + (f"（{type(g).__name__}）" if isinstance(g, Exception) else "")
            out.append(s)
            continue
        s.update({"date": g["date"], "ok": True, "n": len(g["items"]), "items": g["items"]})
        for k in ("subs", "unmapped", "note"):
            if g.get(k):
                s[k] = g[k]
        if isinstance(g.get("metrics"), list):
            s["metrics"] = g["metrics"]   # §8：items[].m 各欄的說明（只增欄位，不影響任何判定）
        for k in ("via_metric", "via_note"):   # §8：items[].viam 的單位／格式與短說明（目前只有 C）
            if g.get(k):
                s[k] = g[k]
        for k in ("rank_label", "short"):      # §9：名次的方向詞、條目短名（短字串；前端通用渲染）
            if g.get(k):
                s[k] = g[k]
        if fin(g.get("net_skipped")):
            s["net_skipped"] = g["net_skipped"]
        if isinstance(g.get("list_desc"), bool):   # §9.1-7：沒有名次的來源在「各來源清單」的顯示方向（True＝第一個數值由大到小）
            s["list_desc"] = g["list_desc"]
        if g.get("listed"):
            s["status"] = "listed"
        elif base is None:
            s["status"] = "stale"
            s["stale"] = True
            s["note"] = "基準來源讀不到，無從比對資料日，不計入"
        elif valid_fn(sid, g["date"], base):
            s["status"] = "valid"
            s["counted"] = True
        else:
            s["status"] = "stale"
            s["stale"] = True
            if g.get("stale_note") and not s.get("note"):
                s["note"] = g["stale_note"]
        if grp in GROUP_NAMES:
            s["group_name"] = GROUP_NAMES[grp]
        out.append(s)
    return base, out


def sector_valid(sid, date, base) -> bool:
    return date == base


def stock_valid(sid, date, base) -> bool:
    if sid == "d":
        return revenue_valid(date, base)
    if sid == "e":
        return holder_valid(date, base)
    return date == base


def intersect(sources: list[dict], with_name: bool) -> tuple[list[dict], str | None]:
    counted = [s for s in sources if s["counted"]]
    ngroups = len({s["group"] for s in counted})
    if ngroups < MIN_VALID:
        return [], f"有效計票群組只有 {ngroups} 個（少於 {MIN_VALID} 個），不輸出交集"
    hits: dict[str, list[str]] = {}
    groups: dict[str, set] = {}
    names: dict[str, str] = {}
    via: dict[str, dict] = {}
    for s in counted:
        seen = set()
        for it in s["items"]:
            k = it["key"]
            if k not in seen:
                seen.add(k)
                hits.setdefault(k, []).append(s["id"])
                groups.setdefault(k, set()).add(s["group"])
            if with_name and it.get("name") and k not in names:
                names[k] = it["name"]
            if it.get("via"):
                via.setdefault(k, {}).setdefault(s["id"], [])
                via[k][s["id"]] += [v for v in it["via"] if v not in via[k][s["id"]]]
    rows = []
    # count＝命中的**計票群組**數（同組多個來源只算 1 票）；hits 仍列出每一個命中的來源
    for k in sorted(hits, key=lambda k: (-len(groups[k]), k)):
        if len(groups[k]) < 2:
            continue
        r = {"key": k, "count": len(groups[k]), "hits": hits[k]}
        if with_name:
            r["name"] = names.get(k, "")
        if k in via:
            r["via"] = via[k]
        rows.append(r)
    return rows, None


# ---------- 連續上榜天數（§9.1-1；純描述，不參與任何判定） ----------

def trading_dates(inp: dict) -> set[str]:
    """已知交易日：chain_daily/series.json 的 dates ∪ sector_ranges_lite 各窗的 dates。只用來判斷兩個快照日之間有沒有缺交易日。"""
    out: set[str] = set()
    se, sr = inp.get("series"), inp.get("sr")
    lists = [se.get("dates")] if isinstance(se, dict) else []
    ws = sr.get("windows") if isinstance(sr, dict) else None
    lists += [w.get("dates") for w in ws.values() if isinstance(w, dict)] if isinstance(ws, dict) else []
    for ds in lists:
        for d in ds if isinstance(ds, list) else []:
            n = norm_date(d)
            if n:
                out.add(n)
    return out


def prev_trading_day(date: str, known: set[str]) -> str:
    """date 的前一個交易日。已知交易日涵蓋的區間內以它為準（國定假日因此不算缺口）；區間外退回只排週末
    （該區間內的國定假日會被當成缺口＝少數、不會多數）。"""
    lo, hi = (min(known), max(known)) if known else (None, None)
    d = _d(date)
    while True:
        d -= dt.timedelta(days=1)
        s = d.isoformat()
        if (s in known) if (lo and lo <= s <= hi) else d.weekday() < 5:
            return s


def snap_keys(snap, date: str, side: str, layer: str):
    """某日快照在該側該層交集表的鍵集合；快照不存在／形狀不合／檔內日期不符／該側不存在（舊檔沒有 out）→ None。"""
    if not isinstance(snap, dict) or snap.get("schema") != SCHEMA or snap.get("date") != date:
        return None
    blk = snap if side == "in" else snap.get("out")
    lay = blk.get(layer) if isinstance(blk, dict) else None
    rows = lay.get("rows") if isinstance(lay, dict) else None
    if not isinstance(rows, list):
        return None
    return {r["key"] for r in rows if isinstance(r, dict) and isinstance(r.get("key"), str)}


def add_streak(out: dict, snap_fn, known: set[str]) -> None:
    """就地附加 rows[].streak（含本日的連續上榜天數，正整數）與層級 streak_from（往回數到的最早快照日）。
    snap_fn(date) → 該日每日快照（已解析）或 None。**只讀比本日早的快照**——本日那份不讀，所以同一基準日重建結果相同、不會把本日算兩次。
    缺口（前一交易日沒有快照、或該快照沒有這一側）即停。"""
    base = out["date"]
    chain, cur = [], base                     # chain＝由近到遠、彼此相連的快照日
    while len(chain) < STREAK_MAX:
        cur = prev_trading_day(cur, known)
        s = snap_fn(cur) if snap_fn else None
        if not isinstance(s, dict) or s.get("schema") != SCHEMA or s.get("date") != cur:
            break
        chain.append((cur, s))
    for side, blk in (("in", out), ("out", out["out"])):
        for layer in ("sectors", "stocks"):
            sets = []
            for d, s in chain:
                ks = snap_keys(s, d, side, layer)
                if ks is None:
                    break
                sets.append((d, ks))
            for r in blk[layer]["rows"]:
                n = 1
                for _, ks in sets:
                    if r["key"] not in ks:
                        break
                    n += 1
                r["streak"] = n
            blk[layer]["streak_from"] = sets[-1][0] if sets else base


def px_map(diag):
    """§8.4：個股收盤與漲跌%，取自本站 data/diag/diag.json（c＝收盤、d1＝當日漲跌%、頂層 date＝該價格的資料日）。
    回 code → {close, chg_pct, date}｜None 的查詢函式；diag 讀不到、該檔不在 diag（涵蓋約 1200 檔）或收盤不是有限數 → None。純描述，不影響任何判定。"""
    st = diag.get("stocks") if isinstance(diag, dict) else None
    st = st if isinstance(st, dict) else {}
    date = norm_date(diag.get("date")) if isinstance(diag, dict) else None

    def px(code):
        r = st.get(code)
        close = rnd(r.get("c"), 2) if isinstance(r, dict) else None
        if close is None or not date:
            return None
        return {"close": close, "chg_pct": rnd(r.get("d1"), 2), "date": date}
    return px


def build(inp: dict, gen: str) -> dict | None:
    """inp＝{sr, tf, diff, morning, series, classify, track, rev, diag}，值為已解析 JSON 或 Exception／None。
    選填 inp["snap"]＝date → 該日每日快照（或 None）的函式，供連續上榜天數往回數；沒有就全部列 streak＝1。"""
    def run(fn, *keys):
        args = [inp.get(k) for k in keys]
        if any(not isinstance(a, dict) for a in args):
            bad = next(a for a in args if not isinstance(a, dict))
            return bad if isinstance(bad, Exception) else ValueError("缺檔")
        try:
            return fn(*args)
        except Exception as e:  # noqa: BLE001
            return e

    px = px_map(inp.get("diag"))
    cl = inp.get("classify")
    parents = sub_parents(cl) if isinstance(cl, dict) else None
    pairs = code_pairs(cl) if isinstance(cl, dict) else None

    def with_parents(fn, key):
        a = inp.get(key)
        if not isinstance(a, dict):
            return a if isinstance(a, Exception) else ValueError("缺檔")
        try:
            return fn(a, parents)
        except Exception as e:  # noqa: BLE001
            return e

    fns = {"A": (src_A, "sr"), "B": (src_B, "sr"), "C": (src_C, "diff"), "D": (src_D, "morning"), "E": (src_E, "series"),
           "a": (src_a, "tf"), "b": (src_b, "diff"), "c": (src_c, "track"), "d": (src_d, "rev"), "e": (src_e, "diag")}

    def layers(side):
        """同一套抽取→judge→intersect，side 只決定方向參數與來源清單。回 (類股基準日, 個股基準日, sectors, stocks)"""
        sdefs, tdefs = SIDE_DEFS[side]

        def got(defs):
            out = {}
            for sid, *_ in defs:
                fn, key = fns[sid]
                if sid == "C":
                    out[sid] = with_parents(lambda a, p: src_C(a, p, side, pairs), key)
                elif sid == "D":
                    out[sid] = with_parents(lambda a, p, fn=fn: fn(a, p, side), key)
                else:
                    out[sid] = run(lambda a, fn=fn: fn(a, side), key)
            return out

        sbase, ssrc = judge(sdefs, got(sdefs), "A", sector_valid)
        tbase, tsrc = judge(tdefs, got(tdefs), "a", stock_valid)
        srows, snote = intersect(ssrc, False)
        trows, tnote = intersect(tsrc, True)
        for s in tsrc:                       # §8.4：個股附收盤與漲跌（intersect 之後才附，不參與任何判定）
            for it in s["items"]:
                it["px"] = px(it["key"])
        for r in trows:
            r["px"] = px(r["key"])
        if side == "out":   # 無對應來源者以 excluded 列出（順序比照流入側的 A–E／a–f）
            ssrc = ssrc[:3] + [dict(EXCLUDED_D_OUT)] + ssrc[3:]
            tsrc = tsrc[:2] + [dict(EXCLUDED_C_OUT)] + tsrc[2:]
        sectors = {"base_date": sbase, "sources": ssrc, "rows": srows}
        stocks = {"base_date": tbase, "sources": tsrc + [dict(EXCLUDED_F)], "rows": trows}
        if snote:
            sectors["note"] = snote
        if tnote:
            stocks["note"] = tnote
        return sbase, tbase, sectors, stocks

    sbase, tbase, sectors, stocks = layers("in")
    date = tbase or sbase
    if not date:
        return None
    _, _, osec, ostk = layers("out")
    out = {"schema": SCHEMA, "date": date, "generated_at": gen, "label": LABEL, "side": "long",
           "sectors": sectors, "stocks": stocks, "out": {"sectors": osec, "stocks": ostk}}
    snap_fn = inp.get("snap")
    add_streak(out, snap_fn if callable(snap_fn) else None, trading_dates(inp))
    return out


# ---------- 輸入／輸出 ----------

def load_json(p: Path):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def fetch_remote(repo: str, path: str, src_root: str | None):
    """跨 repo 檔：本機 checkout（--src-root）或 raw main（逾時 30 秒、失敗重試一次）。失敗回 Exception。"""
    if src_root:
        try:
            return load_json(Path(src_root) / repo / path)
        except Exception as e:  # noqa: BLE001
            return e
    import requests
    err: Exception = ValueError("unknown")
    for attempt in (1, 2):
        try:
            r = requests.get(RAW.format(repo=repo, path=path), timeout=FETCH_TIMEOUT)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            err = e
            print(f"  ! {repo}/{path} 讀取失敗（{type(e).__name__}）" + ("，重試一次" if attempt == 1 else ""))
            if attempt == 1:
                time.sleep(3)
    return err


def load_local(root: Path) -> dict:
    out = {}

    def tryload(key, fn):
        try:
            out[key] = fn()
        except Exception as e:  # noqa: BLE001
            out[key] = e

    tryload("track", lambda: load_json(root / "data/pick2/track.json"))
    tryload("diag", lambda: load_json(root / "data/diag/diag.json"))

    def rev():
        idx = load_json(root / "data/revenue/index.json")
        m = idx.get("latest")
        if not isinstance(m, str) or not MONTH_RE.match(m):
            raise ValueError("index.latest 不合")
        return load_json(root / f"data/revenue/{m}.json")
    tryload("rev", rev)
    return out


def strip_gen(o):
    return {k: v for k, v in o.items() if k != "generated_at"} if isinstance(o, dict) else o


def write_if_changed(p: Path, obj: dict) -> bool:
    """generated_at 以外內容相同就不重寫（不產生 commit 噪音）。回是否寫了檔。"""
    if p.exists():
        try:
            if strip_gen(load_json(p)) == strip_gen(obj):
                return False
        except Exception:  # noqa: BLE001
            pass
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    tmp.replace(p)
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="市場總覽交集表每日建置")
    ap.add_argument("--root", default=str(ROOT), help="repo 根目錄（測試用）")
    ap.add_argument("--src-root", default=os.environ.get("OVERVIEW_SRC_ROOT") or None,
                    help="姊妹 repo 本機 checkout 的上一層目錄（預設走 raw main）")
    a = ap.parse_args(argv)
    root = Path(a.root)
    inp = load_local(root)
    for key, (repo, path) in SRC_FILES.items():
        inp[key] = fetch_remote(repo, path, a.src_root)
    cache: dict = {}

    def snap(date):
        """每日快照（唯讀；本檔只會寫本日那一份，不回填、不改寫過去日期的檔）。讀不到／壞檔回 None。"""
        if date not in cache:
            try:
                cache[date] = load_json(root / f"data/overview/daily/{date}.json")
            except Exception:  # noqa: BLE001
                cache[date] = None
        return cache[date]

    inp["snap"] = snap
    gen = dt.datetime.now(TAIPEI).isoformat(timespec="seconds")
    out = build(inp, gen)
    if out is None:
        print("::error::類股與個股兩層的基準來源（A 產業鏈資金流、a 同步買超）都讀不到，不寫檔")
        return 2
    for tag, blk in (("", out), ("流出側 ", out["out"])):
        for layer in ("sectors", "stocks"):
            for s in blk[layer]["sources"]:
                if s["status"] in ("fail", "stale", "listed"):
                    print(f"::warning::overview {tag}來源 {s['id']}（{s['name']}）{s['status']}：資料日 {s['date']}／基準日 {blk[layer]['base_date']}")
    w1 = write_if_changed(root / "data/overview/latest.json", out)
    w2 = write_if_changed(root / f"data/overview/daily/{out['date']}.json", out)
    print(f"overview {out['date']}: 類股交集 {len(out['sectors']['rows'])} 列、個股交集 {len(out['stocks']['rows'])} 列；"
          f"流出側 類股 {len(out['out']['sectors']['rows'])} 列、個股 {len(out['out']['stocks']['rows'])} 列；"
          f"latest {'已寫' if w1 else '內容相同未寫'}、daily {'已寫' if w2 else '內容相同未寫'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
