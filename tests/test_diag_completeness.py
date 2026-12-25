# 上櫃股自 2026-12-16 起消失的回歸測試（docs/diag-completeness.md）：
# ①某市場沒到齊不得寫入 panel ②缺一天的代號不得被永久刪除 ③快取改版重建 ④檔數下限檢查。
import datetime as dt
import json

import pytest

import build_diag as bd

TW = [f"{c}" for c in range(1101, 1101 + 650)]          # 上市 650 檔
OT = [f"{c}" for c in range(6101, 6101 + 450)]          # 上櫃 450 檔
EM = [f"{c}" for c in range(7001, 7001 + 80)]           # 興櫃 80 檔（無法人資料）
CLS = {**{c: {"n": c, "t": "emerging"} for c in EM}, **{c: {"n": c, "t": "twse"} for c in TW}, **{c: {"n": c, "t": "tpex"} for c in OT},
       "Electronic": {"n": "電子", "t": "twse"}, "00878": {"n": "ETF", "t": "twse"}}
TODAY = dt.date(2026, 12, 16)                            # 週三


def _wd(n, end=TODAY):
    out, d = [], end
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d -= dt.timedelta(days=1)
    return out[::-1]


class Api:
    """假 FinMind：gone(dataset, date) 回傳 True 時該日少了上櫃。"""

    def __init__(self, gone=lambda ds, d: False, last=TODAY.isoformat(), fail=None, em_gone=None, empty=None):
        self.gone, self.last, self.fail, self.calls = gone, last, fail, []
        self.em_gone, self.empty = em_gone, empty

    def __call__(self, ds, data_id=None, start_date=None, end_date=None):
        self.calls.append((ds, data_id, start_date))
        if self.fail and self.fail(ds, start_date):
            raise RuntimeError("API 掛了")
        if data_id == "TAIEX":
            return [{"date": d, "close": 100.0} for d in _wd(70) if d <= self.last]
        if data_id:
            return []
        if ds == "TaiwanStockMonthRevenue":
            y, m = int(start_date[:4]), int(start_date[5:7])
            y, m = (y - 1, 12) if m == 1 else (y, m - 1)
            return [{"stock_id": c, "revenue_year": y, "revenue_month": m, "revenue": 100} for c in TW + OT]
        if start_date > self.last or dt.date.fromisoformat(start_date).weekday() > 4:
            return []
        if ds == "TaiwanStockPrice" and start_date == self.empty:
            return []
        codes = TW + ([] if self.gone(ds, start_date) else OT)
        if ds == "TaiwanStockPrice":
            return [{"stock_id": c, "close": 10.0, "Trading_Volume": 1e6, "Trading_money": 1e8 - (int(c) if c.isdigit() else 0)}
                    for c in codes + ([] if start_date == self.em_gone else EM) + ["Electronic", "00878", "030001"]]
        if ds == "TaiwanStockInstitutionalInvestorsBuySell":
            return [{"stock_id": c, "name": "Foreign_Investor", "buy": 2000, "sell": 1000} for c in codes]
        if ds == "TaiwanStockPER":
            return []
        return [{"stock_id": c, "MarginPurchaseTodayBalance": 5, "SBLShortSalesCurrentDayBalance": 5000} for c in codes]


@pytest.fixture
def run(monkeypatch, tmp_path):
    monkeypatch.setattr(bd, "CACHE_PATH", tmp_path / "cache.json")
    monkeypatch.setattr(bd, "PM_PATH", tmp_path / "none.json")
    monkeypatch.setattr(bd, "get_raw", lambda u: {"map": CLS} if u.endswith("classify.json") else None)
    monkeypatch.setattr(bd, "fetch_disposal", lambda t: ({}, set()))
    monkeypatch.setattr(bd, "token", lambda: "x")
    out = tmp_path / "diag.json"
    monkeypatch.setattr(bd, "OUT_PATH", out)
    monkeypatch.setattr("sys.argv", ["build_diag.py", "--out", str(out)])

    def go(api, today=TODAY):
        monkeypatch.setattr(bd, "api_get", api)
        monkeypatch.setattr(bd, "taipei_today", lambda: today)
        bd.main()
        return json.loads(out.read_text(encoding="utf-8"))
    go.out, go.cache = out, tmp_path / "cache.json"
    return go


def test_full_run_has_both_markets(run):
    d = run(Api())
    assert d["date"] == "2026-12-16"
    assert d["coverage"] == {"twse": 650, "tpex": 450, "other": 80}
    assert "Electronic" not in d["stocks"] and "00878" not in d["stocks"]   # 宇宙口徑不變
    assert bd.health_problems(d) == []


def test_early_run_without_tpex_is_not_written_then_recovers(run):
    """重現 12-16 15:13：上櫃還沒到齊那班不得寫入；晚間再跑要完整補回。"""
    run(Api(last="2026-12-15"), dt.date(2026, 12, 15))
    early = run(Api(gone=lambda ds, d: d == "2026-12-16"))
    assert early["date"] == "2026-12-15"                 # 停在前一日，不寫半套
    assert early["coverage"]["tpex"] == 450
    late = run(Api())
    assert late["date"] == "2026-12-16" and late["coverage"]["tpex"] == 450


def test_inst_gate_only_blocks_that_panel(run):
    run(Api(last="2026-12-15"), dt.date(2026, 12, 15))
    d = run(Api(gone=lambda ds, x: ds == "TaiwanStockInstitutionalInvestorsBuySell" and x == "2026-12-16"))
    c = json.loads(run.cache.read_text(encoding="utf-8"))
    assert d["date"] == "2026-12-16" and c["inst"]["dates"][-1] == "2026-12-15"
    assert d["panel_dates"]["inst"] == "2026-12-15" and bd.health_problems(d)      # 籌碼落後要告警
    run(Api())
    c = json.loads(run.cache.read_text(encoding="utf-8"))
    assert c["inst"]["dates"][-1] == "2026-12-16" and c["inst"]["stocks"]["6101"][0][-1] == 1


def test_missing_emerging_market_is_also_blocked(run):
    run(Api(last="2026-12-15"), dt.date(2026, 12, 15))
    assert run(Api(em_gone="2026-12-16"))["date"] == "2026-12-15"
    assert run(Api())["date"] == "2026-12-16"


def test_hole_in_price_dates_writes_nothing(run):
    with pytest.raises(RuntimeError, match="缺交易日"):
        run(Api(empty="2026-12-10"))
    assert not run.out.exists() and not run.cache.exists()
    taiex = [{"date": d} for d in _wd(30)]
    dates = [d for d in _wd(30) if d != "2026-12-01"]
    bd.check_price_dates(dates, taiex, run.out, TODAY, False)                # 平日：太舊的洞只警告
    with pytest.raises(RuntimeError):
        bd.check_price_dates(dates, taiex, run.out, TODAY, True)             # 重建：一個洞都不行


def test_date_never_goes_backwards(run):
    run(Api())
    run.cache.unlink()
    with pytest.raises(RuntimeError, match="早於現有"):
        run(Api(last="2026-12-10"))


def test_no_classify_no_output(run, monkeypatch):
    monkeypatch.setattr(bd, "get_raw", lambda u: None)
    with pytest.raises(RuntimeError, match="classify"):
        run(Api())


def test_other_panels_never_run_ahead_of_price(run):
    run(Api(last="2026-12-15"), dt.date(2026, 12, 15))
    run(Api(gone=lambda ds, d: ds == "TaiwanStockPrice" and d == "2026-12-16"))
    c = json.loads(run.cache.read_text(encoding="utf-8"))
    assert {c[k]["dates"][-1] for k in ("price", "inst", "mg", "sb")} == {"2026-12-15"}


def test_old_gap_is_accepted_after_grace():
    core = {"twse": TW[:200], "tpex": OT[:200]}
    day = {c: 1 for c in TW}
    assert bd._gate("price", "2026-12-16", day, core, TODAY) is False
    assert bd._gate("price", "2026-12-16", day, core, TODAY + dt.timedelta(days=3)) is False
    assert bd._gate("price", "2026-12-16", day, core, TODAY + dt.timedelta(days=4)) is True


def test_one_missing_day_does_not_purge_history():
    """舊版：末日沒收盤或不滿 5 天就從快取刪除，之後每晚都只有 1 天、永遠回不來。"""
    full = [[10.0] * 30, [1] * 30, [100] * 30]
    gap = [[10.0] * 29 + [None], [1] * 29 + [None], [100] * 29 + [None]]
    new = [[None] * 29 + [10.0], [None] * 29 + [1], [None] * 29 + [100]]
    uni, keep = bd.select_universe({"2330": full, "6101": gap, "6102": new, "00878": full})
    assert uni == ["2330"]                               # 當日沒收盤／不滿 5 天者不進畫面
    assert keep == {"2330", "6101", "6102"}              # 但歷史要留著


def test_v1_cache_is_rebuilt_and_single_stock_caches_kept(run):
    run(Api())
    c = json.loads(run.cache.read_text(encoding="utf-8"))
    del c["v"]
    for k in ("price", "inst", "mg", "sb", "rev"):
        c[k]["stocks"] = {s: a for s, a in c[k]["stocks"].items() if s in TW}   # 現況：上櫃已被刪光
    c["hold"]["1101"] = {"chk": "2026-12-16", "p": [50.0, 49.0], "d": "2026-12-12"}
    run.cache.write_text(json.dumps(c), encoding="utf-8")
    d = run(Api())
    assert d["coverage"]["tpex"] == 450 and d["stocks"]["6101"]["r20"] is not None
    assert d["stocks"]["6101"]["ma60"] is not None and d["stocks"]["6101"]["rym"]
    assert d["stocks"]["1101"]["hd"] == [50.0, 49.0]
    api = Api()
    run(api)                                             # 第二次不再重建
    assert not [x for x in api.calls if x[0] == "TaiwanStockPrice" and x[1] is None]


@pytest.mark.parametrize("ds", ["TaiwanStockPrice", "TaiwanStockInstitutionalInvestorsBuySell", "TaiwanStockMonthRevenue"])
def test_failed_rebuild_writes_nothing(run, ds):
    run(Api())
    c = json.loads(run.cache.read_text(encoding="utf-8"))
    del c["v"]
    run.cache.write_text(json.dumps(c), encoding="utf-8")
    before = (run.cache.read_bytes(), run.out.read_bytes())
    stop = "2026-12-01"
    with pytest.raises(RuntimeError):
        run(Api(fail=lambda x, d: x == ds and d and d >= stop))
    assert (run.cache.read_bytes(), run.out.read_bytes()) == before


def test_check_flags_missing_market(tmp_path):
    p = tmp_path / "d.json"
    p.write_text(json.dumps({"date": "2026-12-24", "coverage": {"twse": 820, "tpex": 0, "other": 100}}), encoding="utf-8")
    assert bd.run_check(p) == 1
    p.write_text(json.dumps({"date": "2026-12-24", "coverage": {"twse": 650, "tpex": 430, "other": 120}}), encoding="utf-8")
    assert bd.run_check(p) == 0


def test_health_flags_missing_emerging():
    ok = {"coverage": {"twse": 650, "tpex": 370, "other": 77}, "panel_dates": {"price": "2026-12-24", "inst": "2026-12-24"}}
    assert bd.health_problems(ok) == []
    assert "興櫃" in bd.health_problems({**ok, "coverage": {"twse": 650, "tpex": 370, "other": 0}})[0]
