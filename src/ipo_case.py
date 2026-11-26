"""Anthropic, PBC IPO (Nasdaq: ANT): valuation, proceeds, demand and aftermarket calculations.

Every input comes from the CSVs in ../data, and each row carries its source.
Amounts in the CSVs are USD million unless the unit says otherwise; outputs are USD billion.

FACTS ONLY. This module reconstructs what happened. It contains no pricing view.

Definitions:
  Basic shares   = all classes outstanding after the IPO, the private placement and the
                   full greenshoe, as the prospectus counts them (p.21). This includes 846.8m
                   Class N shares held by a wholly owned subsidiary (Public Benefit Issuance).
  Fully diluted  = basic + Class N issuable on the remaining Amazon notes + unvested RSUs
                   + options by the treasury-stock method at the price used.
  Net cash       = pro forma as adjusted cash, equivalents and short-term investments
                   (30-Sep-2026, with greenshoe) less drawn credit facility. The remaining
                   convertible notes are counted as shares, not debt, so they are excluded here.
  EV             = fully diluted market cap - net cash
  LTM            = Q4-2025 to Q3-2026 (FY2025 + 9M2026 - 9M2025)
  Run-rate       = Q3-2026 revenue x 4
  Peers          = Alphabet (named in the S-1), Microsoft, Meta; Nasdaq closes on 10-Nov-2026,
                   the day the price range was set. EV = market cap + debt - cash and securities.
"""
from __future__ import annotations

import csv
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent.parent / "data"
BN = 1000.0  # USD million per billion

PEER_ORDER = ["GOOGL", "MSFT", "META"]
CHECKPOINTS = ["Listing day", "+30 days", "+90 days", "+180 days", "Latest (+6 days)"]
INDICES = ["COMP", "NDX"]
MULTIPLES = ["ev_ltm_revenue", "ev_ltm_operating_income", "pe"]


def read(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _num(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return v


def terms() -> dict:
    return {r["field"]: _num(r["value"]) for r in read("ipo_terms.csv")}


def financials() -> dict:
    out: dict = {}
    for r in read("financials.csv"):
        out.setdefault(r["metric"], {})[r["period"]] = _num(r["value"])
    return out


def peers() -> dict:
    out: dict = {}
    for r in read("peers.csv"):
        out.setdefault(r["symbol"], {"name": r["peer"]})[r["metric"]] = _num(r["value"])
    return out


# ---------------------------------------------------------------- operating metrics
def operating() -> dict:
    f = financials()
    ltm = lambda k: f[k]["FY2025"] + f[k]["9M2026"] - f[k]["9M2025"]  # noqa: E731
    q = f["revenue_quarter"]
    return {
        "ltm_revenue": ltm("revenue") / BN,
        "run_rate_revenue": q["Q3-2026"] * 4 / BN,
        "ltm_adjusted_operating_income": ltm("adjusted_operating_income") / BN,
        "ltm_operating_income": sum(f["operating_income_quarter"][k] for k in ("Q4-2025", "Q1-2026", "Q2-2026", "Q3-2026")) / BN,
        "q3_yoy_growth": q["Q3-2026"] / q["Q3-2025"] - 1,
        "nine_month_growth": f["revenue"]["9M2026"] / f["revenue"]["9M2025"] - 1,
        "fy2025_growth": f["revenue"]["FY2025"] / f["revenue"]["FY2024"] - 1,
    }


# ---------------------------------------------------------------- (a) valuation
def fd_shares(price: float, t: dict | None = None) -> float:
    t = t or terms()
    options_tsm = t["options_outstanding"] * max(0.0, 1 - t["options_wtd_avg_exercise_price"] / price)
    return (t["shares_outstanding_post_greenshoe"] + t["amazon_note_conversion_shares"]
            + t["rsus_unvested"] + t["rsus_granted_after_q3"] + options_tsm)


def valuation(price: float) -> dict:
    t, op = terms(), operating()
    basic = t["shares_outstanding_post_greenshoe"]
    fd = fd_shares(price, t)
    net_cash = (t["cash_pro_forma_as_adjusted_greenshoe"] - t["credit_facility_drawn"]) / BN
    mcap_basic = basic * price / 1e9
    mcap_fd = fd * price / 1e9
    ev = mcap_fd - net_cash
    aoi = op["ltm_adjusted_operating_income"]
    return {
        "price": price, "basic_shares": basic, "fd_shares": fd,
        "market_cap_basic": mcap_basic, "market_cap_fd": mcap_fd, "net_cash": net_cash, "ev": ev,
        "ev_ltm_revenue": ev / op["ltm_revenue"], "ev_run_rate_revenue": ev / op["run_rate_revenue"],
        "ev_ltm_adjusted_operating_income": ev / aoi if aoi > 0 else None,
        "pe": None,  # net loss: not meaningful
    }


def valuation_cases() -> dict:
    t = terms()
    listing = next(float(r["close"]) for r in read("post_listing.csv") if r["label"] == "Listing day" and r["series"] == "ANT")
    return {
        "range_low": valuation(t["price_range_low"]),
        "range_high": valuation(t["price_range_high"]),
        "ipo_price": valuation(t["final_issue_price"]),
        "listing_close": valuation(listing),
    }


# ---------------------------------------------------------------- (b) peers
def peer_multiples(p: dict | None = None) -> dict:
    p = p or peers()
    out = {}
    for s in PEER_ORDER:
        d = p[s]
        mcap = d["close_price_2026_11_10"] * d["shares_outstanding"] / 1e9
        ev = mcap + (d["total_debt"] - d["cash_and_securities"]) / BN
        out[s] = {
            "name": d["name"], "price": d["close_price_2026_11_10"], "shares": d["shares_outstanding"],
            "market_cap": mcap, "ev": ev, "ltm_revenue": d["ltm_revenue"] / BN,
            "operating_margin": d["ltm_operating_income"] / d["ltm_revenue"],
            "revenue_growth": d["ltm_revenue"] / d["ltm_revenue_prior"] - 1,
            "ev_ltm_revenue": ev / (d["ltm_revenue"] / BN),
            "ev_ltm_operating_income": ev / (d["ltm_operating_income"] / BN),
            "pe": mcap / (d["ltm_net_income"] / BN),
        }
    return out


def peer_summary(pm: dict | None = None) -> dict:
    pm = pm or peer_multiples()
    return {m: {"median": median(pm[k][m] for k in PEER_ORDER), "low": min(pm[k][m] for k in PEER_ORDER),
                "high": max(pm[k][m] for k in PEER_ORDER)} for m in MULTIPLES + ["operating_margin", "revenue_growth"]}


def premium_to_peers(case: str = "ipo_price") -> dict:
    v, s = valuation_cases()[case], peer_summary()
    return {"ev_ltm_revenue": v["ev_ltm_revenue"] / s["ev_ltm_revenue"]["median"] - 1}


# ---------------------------------------------------------------- (c) proceeds and dilution
def proceeds_and_dilution() -> dict:
    t = terms()
    px = t["final_issue_price"]
    primary_ipo_shares = t["primary_shares"] + t["greenshoe_exercised_shares"]
    gross_primary_ipo = primary_ipo_shares * px / 1e9
    gross_secondary = t["secondary_shares"] * px / 1e9
    gross_pp = t["private_placement_shares"] * px / 1e9
    new_shares = primary_ipo_shares + t["private_placement_shares"]
    return {
        "gross_primary_ipo": gross_primary_ipo, "gross_secondary": gross_secondary, "gross_private_placement": gross_pp,
        "gross_total": gross_primary_ipo + gross_secondary + gross_pp,
        "gross_ipo": gross_primary_ipo + gross_secondary,
        "secondary_share_of_ipo": t["secondary_shares"] / t["ipo_total_shares"],
        "primary_share_of_total_raise": (gross_primary_ipo + gross_pp) / (gross_primary_ipo + gross_secondary + gross_pp),
        "underwriting_fee_pct": t["underwriting_discount_per_share"] / px,
        "fees_and_expenses": (t["underwriting_discount_company"] + t["offering_expenses_company"]) / BN,
        "net_proceeds_reported": t["net_proceeds_with_greenshoe"] / BN,
        "net_proceeds_calc": (gross_primary_ipo + gross_pp) - (t["underwriting_discount_company"] + t["offering_expenses_company"]) / BN,
        "rsu_tax": t["rsu_tax_withholding"] / BN,
        "gcp": (t["net_proceeds_with_greenshoe"] - t["rsu_tax_withholding"]) / BN,
        "primary_ipo_shares": primary_ipo_shares,
        "ntbv": t["ntbv_per_share_pro_forma_as_adjusted"],
        "ntbv_dilution": t["dilution_per_share_new_investors"],
        "cash_after": t["cash_pro_forma_as_adjusted_greenshoe"] / BN,
        "new_shares": new_shares,
        "dilution": new_shares / t["shares_outstanding_post_greenshoe"],
        "pp_share_of_post": t["private_placement_shares"] / t["shares_outstanding_post_greenshoe"],
        "float_pct": t["ipo_total_shares"] / t["shares_outstanding_post_greenshoe"],
    }


# ---------------------------------------------------------------- (d) demand
def demand() -> dict:
    t = terms()
    listing = {r["series"]: _num(r["close"]) for r in read("post_listing.csv") if r["label"] == "Listing day"}
    gain = listing["ANT"] - t["final_issue_price"]
    opening = next(float(r["value"]) for r in read("demand.csv") if r["signal"] == "Listing-day open")
    return {
        "listing_open": opening,
        "pp": t["private_placement_amount"] / BN,
        "listing_open_gain_pct": opening / t["final_issue_price"] - 1,
        "price_vs_range_top": t["final_issue_price"] / t["price_range_high"] - 1,
        "price_vs_range_mid": t["final_issue_price"] / ((t["price_range_low"] + t["price_range_high"]) / 2) - 1,
        "primary_upsize": t["primary_shares"] / t["range_primary_shares"] - 1,
        "base_deal_upsize": (t["primary_shares"] + t["secondary_shares"]) / (t["range_primary_shares"] + t["range_secondary_shares"]) - 1,
        "greenshoe_pct_of_base": t["greenshoe_exercised_shares"] / (t["primary_shares"] + t["secondary_shares"]),
        "listing_close": listing["ANT"],
        "listing_gain_per_share": gain,
        "listing_gain_pct": gain / t["final_issue_price"],
        "money_left_on_table_ipo": gain * t["ipo_total_shares"] / 1e9,
        "money_left_primary": gain * (t["primary_shares"] + t["greenshoe_exercised_shares"]) / 1e9,
        "money_left_secondary": gain * t["secondary_shares"] / 1e9,
        "private_placement_gain": gain * t["private_placement_shares"] / 1e9,
    }


# ---------------------------------------------------------------- (e) aftermarket
def aftermarket() -> dict:
    rows = read("post_listing.csv")
    base = {r["series"]: float(r["close"]) for r in rows if r["label"].startswith("Pricing")}
    out = {}
    for label in CHECKPOINTS:
        px = {r["series"]: _num(r["close"]) for r in rows if r["label"] == label}
        if px.get("ANT") is None:
            out[label] = None
            continue
        rec = {"date": next(r["date"] for r in rows if r["label"] == label)}
        for s in ["ANT"] + INDICES:
            rec[s] = px[s] / base[s] - 1
        for s in INDICES:
            rec["excess_vs_" + s] = rec["ANT"] - rec[s]
        out[label] = rec
    return out


# ---------------------------------------------------------------- (f) analytics (computed facts, no view)
SENSITIVITY = [
    # (key, label, share basis, notes treatment)
    ("basic_ex_sub_notes_debt", "Basic ex subsidiary-held Class N; notes as debt", "basic_ex_sub", "debt"),
    ("basic_notes_debt", "Basic (prospectus count); notes as debt", "basic", "debt"),
    ("fd_ex_sub", "Fully diluted ex subsidiary-held Class N; notes as shares", "fd_ex_sub", "shares"),
    ("fd", "Fully diluted; notes as shares (base case)", "fd", "shares"),
]


def analytics() -> dict:
    """Mechanical consequences of the IPO price: implied revenue at peer multiples, how much the
    headline multiple depends on share-count and note definitions, growth gap, and how day-one
    'money left on the table' changed by the latest close."""
    t, op, ps, dm = terms(), operating(), peer_summary(), demand()
    px = t["final_issue_price"]
    v = valuation(px)
    sub_held = t["class_n_issued_post"] - t["class_n_outstanding_accounting_post"]
    notes = t["convertible_notes_pro_forma"] / BN
    shares = {"basic": t["shares_outstanding_post_greenshoe"], "basic_ex_sub": t["shares_outstanding_post_greenshoe"] - sub_held,
              "fd": v["fd_shares"], "fd_ex_sub": v["fd_shares"] - sub_held}
    sens = {}
    for key, label, basis, note_tr in SENSITIVITY:
        ev = shares[basis] * px / 1e9 - v["net_cash"] + (notes if note_tr == "debt" else 0.0)
        sens[key] = {"label": label, "shares": shares[basis], "ev": ev, "ev_ltm_revenue": ev / op["ltm_revenue"],
                     "x_peer_median": ev / op["ltm_revenue"] / ps["ev_ltm_revenue"]["median"]}
    implied_rev = v["ev"] / ps["ev_ltm_revenue"]["median"]
    latest = next(float(r["close"]) for r in read("post_listing.csv") if r["label"] == "Latest (+6 days)" and r["series"] == "ANT")
    return {
        "subsidiary_held_class_n": sub_held,
        "implied_revenue_at_peer_median": implied_rev,
        "implied_revenue_x_ltm": implied_rev / op["ltm_revenue"],
        "implied_revenue_x_run_rate": implied_rev / op["run_rate_revenue"],
        "run_rate_multiple_x_peer_median": v["ev_run_rate_revenue"] / ps["ev_ltm_revenue"]["median"],
        "sensitivity": sens,
        "sensitivity_low": min(s["ev_ltm_revenue"] for s in sens.values()),
        "sensitivity_high": max(s["ev_ltm_revenue"] for s in sens.values()),
        "anthropic_growth_9m": op["nine_month_growth"],
        "peer_growth_median": ps["revenue_growth"]["median"],
        "money_left_day_one": dm["money_left_on_table_ipo"],
        "money_left_latest": (latest - px) * t["ipo_total_shares"] / 1e9,
        "latest_close": latest,
    }


def results() -> dict:
    return {"terms": terms(), "operating": operating(), "valuation": valuation_cases(), "peers": peer_multiples(),
            "peer_summary": peer_summary(), "premium": premium_to_peers(), "proceeds": proceeds_and_dilution(),
            "demand": demand(), "aftermarket": aftermarket(), "analytics": analytics()}


if __name__ == "__main__":
    import json
    out = DATA.parent / "output" / "results.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(results(), indent=1, default=str))
    print(json.dumps(results(), indent=1, default=str))
