"""Tests: sourcing, multiple recomputation, share reconciliation, Excel-vs-Python parity.

Run:  python -m pytest -q   (after build_workbook.py and recalc.ps1)
"""
import csv
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import ipo_case as m  # noqa: E402

DATA, BOOK, CELLS = ROOT / "data", ROOT / "output" / "Anthropic_IPO_Case.xlsx", ROOT / "output" / "cell_map.json"
FLAGS = ("NEEDS MANUAL ENTRY", "NOT YET ELAPSED", "NOT APPLICABLE")
VALUE_COL = {"ipo_terms.csv": "value", "financials.csv": "value", "peers.csv": "value", "demand.csv": "value", "post_listing.csv": "close"}
PRIMARY = ("sec.gov", "nasdaq.com")


@pytest.mark.parametrize("fname", sorted(VALUE_COL))
def test_every_row_has_a_source(fname):
    rows = list(csv.DictReader(open(DATA / fname, newline="", encoding="utf-8")))
    assert rows
    for i, r in enumerate(rows, start=2):
        assert r["source_url"].startswith("https://") and any(p in r["source_url"] for p in PRIMARY), f"{fname}:{i}"
        assert r["source_page"].strip(), f"{fname}:{i} missing page"
        if r[VALUE_COL[fname]].strip() == "":
            assert any(f in r["notes"] for f in FLAGS), f"{fname}:{i} blank without flag"
        else:
            assert len(r["source_date"]) == 10, f"{fname}:{i} missing date"


def test_peer_prices_on_range_date():
    assert m.terms()["date_range_set"] == "2026-11-10"
    for r in csv.DictReader(open(DATA / "peers.csv", encoding="utf-8")):
        if r["metric"].startswith("close_price"):
            assert r["source_date"] == "2026-11-10"


def test_share_counts_reconcile():
    t = m.terms()
    assert t["primary_shares"] + t["greenshoe_exercised_shares"] + t["secondary_shares"] == t["ipo_total_shares"]
    assert t["shares_outstanding_post_base"] + t["greenshoe_exercised_shares"] == t["shares_outstanding_post_greenshoe"]
    assert t["class_a_post_base"] + t["greenshoe_exercised_shares"] == t["class_a_post_greenshoe"]
    pp = sum(t[k] for k in t if k.startswith("pp_") and k.endswith("_shares"))
    assert pp == t["private_placement_shares"]
    # post-IPO legal count = Class A + Class N issued + Class T + Class F
    assert t["class_a_post_greenshoe"] + t["class_n_issued_post"] + 2 == t["shares_outstanding_post_greenshoe"]


def test_proceeds_reconcile():
    p = m.proceeds_and_dilution()
    assert round(p["gross_total"], 1) == m.terms()["gross_proceeds_total"] / 1000
    assert abs(p["net_proceeds_calc"] - p["net_proceeds_reported"]) < 0.05


def test_ltm_revenue_matches_quarters():
    q = m.financials()["revenue_quarter"]
    assert m.operating()["ltm_revenue"] == pytest.approx((q["Q4-2025"] + q["Q1-2026"] + q["Q2-2026"] + q["Q3-2026"]) / 1000)


def test_multiples_recompute():
    t = m.terms()
    fd = 13366642276 + 1547676309 + 1026660010 + 47041287 + 1774342693 * (1 - 2.91 / 83)
    ev = fd * 83 / 1e9 - 244.6
    v = m.valuation_cases()["ipo_price"]
    assert v["fd_shares"] == pytest.approx(fd)
    assert v["ev"] == pytest.approx(ev)
    assert v["ev_ltm_revenue"] == pytest.approx(ev / 35.282)
    assert v["market_cap_basic"] == pytest.approx(t["shares_outstanding_post_greenshoe"] * 83 / 1e9)
    g = m.peer_multiples()["GOOGL"]
    assert g["ev_ltm_revenue"] == pytest.approx((287.38 * 12294e6 / 1e9 + (126118 - 265098) / 1000) / 471.098)
    s = m.peer_summary()
    for k in m.MULTIPLES:
        vals = sorted(m.peer_multiples()[x][k] for x in m.PEER_ORDER)
        assert s[k]["median"] == pytest.approx(vals[1])


def test_analytics_recompute():
    a = m.analytics()
    ev = m.valuation(83)["ev"]
    med = m.peer_summary()["ev_ltm_revenue"]["median"]
    assert a["implied_revenue_at_peer_median"] == pytest.approx(ev / med)
    assert a["implied_revenue_x_run_rate"] == pytest.approx(ev / med / (16956 * 4 / 1000))
    assert a["subsidiary_held_class_n"] == 5636538278 - 4789697318
    s = a["sensitivity"]
    assert s["fd"]["ev"] == pytest.approx(ev)
    assert s["basic_notes_debt"]["ev"] == pytest.approx(13366642276 * 83 / 1e9 - 244.6 + 109.742)
    assert a["sensitivity_low"] == pytest.approx(s["basic_ex_sub_notes_debt"]["ev_ltm_revenue"])
    assert a["money_left_latest"] == pytest.approx((82.79 - 83) * 1127000000 / 1e9)
    g = m.peer_multiples()["GOOGL"]["revenue_growth"]
    assert g == pytest.approx(471098 / 385476 - 1)


def test_money_left_on_table():
    d = m.demand()
    assert d["money_left_on_table_ipo"] == pytest.approx((97.17 - 83) * 1127000000 / 1e9)
    assert d["money_left_primary"] + d["money_left_secondary"] == pytest.approx(d["money_left_on_table_ipo"])


def _py(key):
    vc, pm, ps, pd, dm, am, op = (m.valuation_cases(), m.peer_multiples(), m.peer_summary(), m.proceeds_and_dilution(),
                                  m.demand(), m.aftermarket(), m.operating())
    if key.startswith("val_"):
        for c in vc:
            if key.startswith(f"val_{c}_"):
                return vc[c][key[len(c) + 5:]]
    if key.startswith("peer_"):
        _, a, b = key.split("_", 2)
        if a in ("median", "min", "max"):
            return ps[b][{"min": "low", "max": "high"}.get(a, a)]
        return pm[a][b]
    if key == "prem_ev_ltm_revenue":
        return m.premium_to_peers()["ev_ltm_revenue"]
    if key.startswith("pd_"):
        return pd.get(key[3:])
    an = m.analytics()
    if key in ("dem_money_left_latest", "dem_latest_close"):
        return an[key[4:]]
    if key.startswith("dem_"):
        return dm.get(key[4:])
    if key.startswith("an_"):
        return an[key[3:]]
    if key.startswith("sens_"):
        for sk, rec in an["sensitivity"].items():
            if key.startswith(f"sens_{sk}_") and key[len(sk) + 6:] in rec:
                return rec[key[len(sk) + 6:]]
    if key.startswith("op_"):
        return op.get(key[3:])
    if key.startswith("am_"):
        _, lab, col = key.split("_", 2)
        rec = am[lab]
        if rec is None:
            return "n/a"
        return rec[{"C": "ANT", "D": "COMP", "E": "NDX", "xcomp": "excess_vs_COMP", "xndx": "excess_vs_NDX"}[col]]
    return None


@pytest.fixture(scope="module")
def excel():
    from openpyxl import load_workbook
    wb = load_workbook(BOOK, data_only=True)
    cmap = json.loads(CELLS.read_text())
    return cmap, lambda ref: wb[ref.rsplit("!", 1)[0].strip("'")][ref.rsplit("!", 1)[1]].value


def test_excel_matches_python(excel):
    cmap, get = excel
    n = 0
    for k, ref in cmap.items():
        py = _py(k)
        if py is None or k.startswith("chk"):
            continue
        xl = get(ref)
        assert xl is not None, f"{k}: no cached value (run recalc.ps1)"
        if isinstance(py, str):
            assert xl == py, k
        else:
            assert math.isclose(xl, py, rel_tol=1e-9, abs_tol=1e-9), f"{k}: {xl} vs {py}"
        n += 1
    assert n >= 80, n


def test_excel_checks_all_true(excel):
    cmap, get = excel
    assert get(cmap["chk_all"]) is True


def test_no_hardcoded_outputs():
    from openpyxl import load_workbook
    wb = load_workbook(BOOK)
    for k, ref in json.loads(CELLS.read_text()).items():
        if k in ("dem_listing_close", "dem_latest_close"):
            continue
        v = wb[ref.rsplit("!", 1)[0].strip("'")][ref.rsplit("!", 1)[1]].value
        assert isinstance(v, str) and v.startswith("="), f"{k} at {ref} is not a formula"


def test_tearsheet_is_one_page():
    import pymupdf
    pdf = ROOT / "output" / "Anthropic_IPO_Tearsheet.pdf"
    assert pdf.exists(), "run build_tearsheet.py"
    assert pymupdf.open(pdf).page_count == 1


def test_disclosure_present():
    for f in ("README.md", "docs/ipo_case.md"):
        assert "built by Anthropic" in (ROOT / f).read_text(encoding="utf-8"), f
