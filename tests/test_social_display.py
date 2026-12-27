#!/usr/bin/env python3
# tests/test_social_display.py
# 「社群聲量」tab 前端純函式守門（2026-09-28 由 taiwan-stock-news tests/test_social_display.py 搬來，
# 規格正本 taiwan-stock-news/docs/social-display.md；2026-12-27 使用者裁決撤下多空標籤、排行、買賣建議、參考價位，見 §1c）。
# 做法：從本站 index.html 抽出 `social-pure:begin` ～ `social-pure:end` 之間的純函式，
# 丟進 node 沙箱跑一組案例、回傳 JSON，由 Python 斷言（免網路、免 token）。
# 另以靜態檢查守「撤下的東西沒有回來」／描述性措辭／tab 順序／S6（首屏不載）／CSP 不變；hash 白名單在 tests/test_frontend_moved.py。
#
# 用法：python -m pytest tests/ -q

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess

import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
INDEX = os.path.join(ROOT, "index.html")
BEGIN = "// ---- social-pure:begin"
END = "// ---- social-pure:end ----"


def _html() -> str:
    with open(INDEX, encoding="utf-8") as f:
        return f.read()


def _pure_js() -> str:
    s = _html()
    assert s.count(BEGIN) == 1 and s.count(END) == 1, "social-pure 標記須各唯一命中"
    i = s.index(BEGIN)
    return s[i:s.index(END, i)]


HARNESS = r"""
const R = {};
R.days = socialDays({days:[
  {date:"2026-09-26", fixture:true}, {date:"2026-09-28"}, {date:"2026-09-27"},
  {date:"bad"}, {date:"2026-09-28"}, null, {date:"2026-09-20", fixture:"yes"},
  {date:"2026-09-01"},{date:"2026-09-02"},{date:"2026-09-03"},{date:"2026-09-04"},{date:"2026-09-05"},{date:"2026-09-06"}]});
R.daysEmpty = socialDays(null);
R.fixFile = socialIsFixture({fixture:true});
R.fixNo = socialIsFixture({date:"2026-09-28"});
const D = ["2026-09-28", "2026-09-27"];
R.sd = [socialPickSd("2026-09-27", D), socialPickSd("2026-09-26", D), socialPickSd("2026-9-27", D),
        socialPickSd("<img>", D), socialPickSd("", D), socialPickSd(null, D), socialPickSd(" 2026-09-28 ", D)];
R.url = [socialSafeUrl("https://www.ptt.cc/bbs/Stock/M.1.A.1.html"),
         socialSafeUrl("javascript:alert(1)"), socialSafeUrl("http://www.ptt.cc/bbs/x.html"),
         socialSafeUrl("https://www.ptt.cc.evil.com/x"), socialSafeUrl("https://www.ptt.cc/\" onmouseover=\"x"),
         socialSafeUrl("https://www.ptt.cc/a b"), socialSafeUrl(null), socialSafeUrl(" https://www.ptt.cc/x"),
         socialSafeUrl("https://evil.com/?https://www.ptt.cc/")];
const st = {"2454":{n:2,push:1,boo:9,pos:0,neg:2,neu:0},"2330":{n:5,push:3,boo:0,pos:5,neg:0,neu:0},
            "2317":{n:2,push:7,boo:0,pos:0,neg:0,neu:2},"1101":{n:5,push:0,boo:0,pos:0,neg:5,neu:0}};
R.sortDefault = socialSortRows(st).map(r => r.code);
R.sortPush = socialSortRows(st, "push").map(r => r.code);
R.sortBoo = socialSortRows(st, "boo").map(r => r.code);
R.sortBad = ["pos", "neg", "ratio", "", null].map(k => socialSortRows(st, k).map(r => r.code));
process.stdout.write(JSON.stringify(R));
"""


@pytest.fixture(scope="module")
def R():
    node = shutil.which("node")
    if not node:
        pytest.fail("找不到 node：本測試需要 node 執行 index.html 抽出的純函式")
    out = subprocess.run([node, "-e", _pure_js() + "\n" + HARNESS],
                         capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_fixture_excluded(R):
    assert "2026-09-26" not in R["days"] and "2026-09-20" not in R["days"]
    assert R["days"][:2] == ["2026-09-28", "2026-09-27"]
    assert len(R["days"]) == 7 and len(set(R["days"])) == 7
    assert R["days"] == sorted(R["days"], reverse=True)
    assert R["daysEmpty"] == []
    assert R["fixFile"] is True and R["fixNo"] is False


def test_hash_sd_whitelist(R):
    assert R["sd"] == ["2026-09-27", None, None, None, None, None, "2026-09-28"]


def test_link_whitelist(R):
    assert R["url"][0] == "https://www.ptt.cc/bbs/Stock/M.1.A.1.html"
    assert R["url"][1:] == [None] * 8


def test_sort_keys(R):
    """只剩篇數／推／噓可排（降序、次鍵篇數再代號）；態度類的鍵一律退回篇數。"""
    assert R["sortDefault"] == ["1101", "2330", "2317", "2454"]
    assert R["sortPush"] == ["2317", "2330", "2454", "1101"]
    assert R["sortBoo"] == ["2454", "1101", "2330", "2317"]
    assert R["sortBad"] == [R["sortDefault"]] * 5


# ---- 靜態守門 ----

def _section() -> str:
    s = _html()
    return s[s.index("// ==== 社群聲量"):s.index("// ================= 市場情緒 tab")]


def test_withdrawn_signals_stay_out():
    """2026-12-27 使用者裁決：多空標籤、偏多比、排行、買賣建議、參考價位都撤下，不得在沒有新裁決時回來。"""
    code = "\n".join(ln for ln in _section().splitlines() if not ln.lstrip().startswith("//"))
    for w in ("偏多", "偏空", "分歧", "觀望", "買進", "賣出", "停損", "進場", "大戶", "AI 研判", "state.diag", "data-soc-rank", ".pos", ".neg", "sent["):
        assert w not in code, w
    css = "\n".join(ln for ln in _html().splitlines() if ".soc-" in ln and "{" in ln)
    assert "#ef5b5b" not in css and "#2fbf71" not in css                      # 純描述，不用紅綠


def test_disclaimer_and_tab_order():
    s = _html()
    # 描述性文字兩處（本 tab 副標題與區段內）都要寫「非買賣訊號」，且不得再掛「AI 研判」（已沒有研判內容）
    m = re.search(r'^\s*social:"([^"]*)",', s, re.M)
    assert m, "找不到 SUBS.social"
    assert "純描述，非買賣訊號" in m.group(1) and "AI 研判" not in m.group(1)
    # 本站 tab 由 TABS 陣列產生（HASH_TABS 由它自動生成）：兩個搬來的 tab 在末尾「日期」之前
    body = s[s.index("const TABS = ["):]
    body = body[:body.index("];")]
    tabs = re.findall(r'\["([a-z]+)",', body)
    # 2026-09-29 加市場情緒 sentiment（social 之後、dates 之前）；2026-11-12 加月營收 revenue（sentiment 之後、dates 之前）。
    # 2026-11-12 另加市場總覽 overview（排在最前）。此 regex 只收純小寫 id，pick2 含數字不計入，所以是 19 而非 20
    # 2026-11-30 加技術分析 tech（revenue 之後、dates 之前）→ 20；2026-12-13 移除摘要分析 insight／彙總分析 summary → 18
    assert len(tabs) == 18
    assert tabs[-6:] == ["chipradar", "social", "sentiment", "revenue", "tech", "dates"]
    assert "const HASH_TABS = new Set(TABS.map(t => t[0]));" in s


def test_social_not_loaded_on_first_screen():
    """S6：社群產物只在 loadSocial() 內抓，且 loadSocial 只由 render() 的 social 分支與日期切換呼叫。"""
    s = _html()
    assert 'const SOCIAL_BASE = "../taiwan-stock-news/data/social/";' in s
    assert s.count("loadJSON(SOCIAL_BASE") == 2
    # 定義 1 處；呼叫只有 render() 分派 1 處＋日期切換 1 處
    assert s.count("async function loadSocial()") == 1
    assert s.count("loadSocial();") == 2
    assert 'else if (state.tab === "social") loadSocial();' in s
    # CSP 未新增來源（跨站讀檔全走同源相對路徑）
    csp = re.search(r'Content-Security-Policy" content="([^"]+)"', s).group(1)
    assert "connect-src 'self' https://api.anthropic.com https://api.finmindtrade.com https://raw.githubusercontent.com https://api.github.com https://taiwan-flow-v2.shihpc.workers.dev" in csp
