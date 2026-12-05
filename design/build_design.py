"""Build the web slide deck and the one-pager / dashboard canvas from output/results.json.

    python design/build_design.py        (from the repository root, after src/ipo_case.py)

Facts only, like the deck, tearsheet and workbook: the analyst view stays in docs/ipo_case.md.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

R = json.loads((ROOT / "output" / "results.json").read_text(encoding="utf-8"))
t, op, vc, ps, pd, dm, an, am = (R[k] for k in ("terms", "operating", "valuation", "peer_summary", "proceeds", "demand", "analytics", "aftermarket"))
v = vc["ipo_price"]
Q = {r["period"]: float(r["value"]) for r in csv.DictReader(open(ROOT / "data" / "financials.csv", encoding="utf-8")) if r["metric"] == "revenue_quarter"}
QO = {r["period"]: float(r["value"]) for r in csv.DictReader(open(ROOT / "data" / "financials.csv", encoding="utf-8")) if r["metric"] == "operating_income_quarter"}
qs = ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025", "Q1-2026", "Q2-2026", "Q3-2026"]
assert all(q in Q and q in QO for q in qs), "data/financials.csv is missing a quarter"
assert abs(sum(Q[q] for q in qs[-4:]) / 1000 - op["ltm_revenue"]) < 0.01, "quarterly revenue does not add up to LTM revenue"

bn = lambda x, d=1: f"{'−' if x < 0 else ''}${abs(x):,.{d}f}bn"  # noqa: E731
tn = lambda x: f"${x / 1000:.2f}tn"  # noqa: E731
mx = lambda x: f"{x:.1f}x"  # noqa: E731
pc = lambda x, d=1: f"{x * 100:.{d}f}%"  # noqa: E731
sg = lambda x, d=1: f"{'+' if x >= 0 else '−'}{abs(x * 100):,.{d}f}%"  # noqa: E731
FOOT = "SEC filings (S-1/A, 424B4, 8-K), peers' 10-Q and XBRL, Nasdaq closes · facts only · not investment advice"

points_v = [("$70", vc["range_low"]), ("$78", vc["range_high"]), ("$83", v), ("$97.17", vc["listing_close"])]
val_rows = [["Market cap, basic"] + [tn(p["market_cap_basic"]) for _, p in points_v],
            ["Market cap, fully diluted"] + [tn(p["market_cap_fd"]) for _, p in points_v],
            ["Enterprise value"] + [tn(p["ev"]) for _, p in points_v],
            ["EV / LTM revenue"] + [mx(p["ev_ltm_revenue"]) for _, p in points_v],
            ["EV / Q3 run-rate revenue"] + [mx(p["ev_run_rate_revenue"]) for _, p in points_v]]
peer_bars = [("Anthropic at $83, LTM", v["ev_ltm_revenue"], mx(v["ev_ltm_revenue"]), "navy"),
             ("Anthropic at $83, run-rate", v["ev_run_rate_revenue"], mx(v["ev_run_rate_revenue"]), "blue")] + [
    (R["peers"][k]["name"].split(",")[0].replace(" Inc.", "").replace(" Corporation", "").replace(" Platforms", ""), R["peers"][k]["ev_ltm_revenue"], mx(R["peers"][k]["ev_ltm_revenue"]), "amber")
    for k in sorted(R["peers"], key=lambda k: -R["peers"][k]["ev_ltm_revenue"])]
sens = an["sensitivity"]
sens_rows = [[s["label"], f"{s['shares'] / 1e9:.2f}bn", tn(s["ev"]), mx(s["ev_ltm_revenue"]), mx(s["x_peer_median"])] for s in sens.values()]
q_rows = [[q.replace("-20", " '"), bn(Q[q] / 1000), bn(QO[q] / 1000)] for q in qs]
ld, lt = am["Listing day"], am["Latest (+6 days)"]
after_rows = [["Listing day, 19 Nov", sg(ld["ANT"]), sg(ld["COMP"]), sg(ld["NDX"]), sg(ld["excess_vs_NDX"])],
              ["Latest close, 25 Nov (+6 days)", sg(lt["ANT"]), sg(lt["COMP"]), sg(lt["NDX"]), sg(lt["excess_vs_NDX"])]] + [
    [f"{k}", "not elapsed", "–", "–", "–"] for k in ("+30 days", "+90 days", "+180 days")]

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "ECM case study · Nasdaq: ANT",
     "title": ["Anthropic IPO", "Nasdaq, 2026"],
     "lede": f"{bn(pd['gross_total'])} raised: a {bn(pd['gross_ipo'])} IPO at $83, above the $70–78 range, plus a {bn(pd['gross_private_placement'])} private placement",
     "tag": "Reconstructed from SEC filings and Nasdaq data · facts only"},
    {"type": "kpi", "id": "summary", "eyebrow": "The deal in brief", "title": f"Priced {pc(dm['price_vs_range_top'])} above the range, upsized, and up {pc(dm['listing_gain_pct'])} on day one",
     "cards": [("Total raise", bn(pd["gross_total"]), f"IPO {bn(pd['gross_ipo'])} + placement {bn(pd['gross_private_placement'])}"),
               ("Offer price", "$83.00", "range $70–78"),
               ("Market cap at $83", tn(v["market_cap_basic"]), f"basic; {tn(v['market_cap_fd'])} fully diluted"),
               ("Day-one close", sg(dm["listing_gain_pct"]), f"${dm['listing_close']:.2f}")],
     "points": [f"{t['primary_shares'] / 1e6:,.1f}m primary and {t['secondary_shares'] / 1e6:,.1f}m secondary Class A shares, plus a {t['greenshoe_shares'] / 1e6:,.0f}m-share greenshoe exercised in full.",
                f"A {bn(pd['gross_private_placement'])} Class N private placement at $83 to Google, NVIDIA, AMD, Broadcom, Micron, Microsoft and TSMC.",
                "Goldman Sachs and Morgan Stanley led 8 bookrunners and 12 co-managers."]},
    {"type": "table", "id": "valuation", "eyebrow": "Valuation across the range", "title": f"At $83 the enterprise value was {tn(v['ev'])}: {mx(v['ev_ltm_revenue'])} LTM revenue",
     "header": ["", "$70 low", "$78 high", "$83 IPO", "$97.17 day one"], "widths": [32, 17, 17, 17, 17], "hl": 3, "rows": val_rows,
     "points": [f"LTM revenue to Sep-26 {bn(op['ltm_revenue'])}; Q3-26 run-rate {bn(op['run_rate_revenue'])}; pro forma net cash {bn(v['net_cash'])}.",
                "Fully diluted adds 1.55bn Amazon note shares, unvested RSUs and options (treasury method)."]},
    {"type": "bars", "id": "peer", "eyebrow": "Peer multiples, 10-Nov closes", "title": f"{mx(v['ev_ltm_revenue'])} LTM revenue against a {mx(ps['ev_ltm_revenue']['median'])} peer median",
     "rows": peer_bars, "note": "EV / LTM revenue. Alphabet is the only listed competitor the S-1 names; Microsoft and Meta are a stated selection."},
    {"type": "table", "id": "numbers", "eyebrow": "What the numbers show", "title": f"Every share-count definition leaves the multiple above {int(an['sensitivity_low'])}x",
     "header": ["Definition at $83", "Shares", "EV", "EV / LTM rev.", "x peer median"], "widths": [44, 13, 13, 15, 15], "hl": 3, "rows": sens_rows,
     "points": [f"At the peer median, $83 needs {bn(an['implied_revenue_at_peer_median'], 0)} of LTM revenue: {mx(an['implied_revenue_x_run_rate'])} the Q3 run-rate.",
                f"9M revenue grew {sg(an['anthropic_growth_9m'], 0)} against a {pc(an['peer_growth_median'], 0)} peer median."]},
    {"type": "split", "id": "growth", "eyebrow": "Operating record, 424B4", "title": f"Quarterly revenue went from {bn(Q[qs[0]] / 1000)} to {bn(Q[qs[-1]] / 1000)} in seven quarters",
     "header": ["Quarter", "Revenue", "Operating income"], "widths": [34, 33, 33], "hl": 7, "rows": q_rows,
     "side_cards": [("LTM revenue to Sep-26", bn(op["ltm_revenue"])), ("Q3-26 run-rate (x4)", bn(op["run_rate_revenue"])),
                    ("LTM operating income", bn(op["ltm_operating_income"])), ("LTM adjusted operating income", bn(op["ltm_adjusted_operating_income"]))]},
    {"type": "kpi", "id": "proceeds", "eyebrow": "Proceeds and dilution", "title": f"{pc(pd['primary_share_of_total_raise'], 0)} of the raise was primary; the float was {pc(pd['float_pct'])}",
     "cards": [("Net proceeds", bn(pd["net_proceeds_reported"]), f"reported; {bn(pd['net_proceeds_calc'], 2)} computed"),
               ("Fees and expenses", bn(pd["fees_and_expenses"], 2), f"{pc(pd['underwriting_fee_pct'], 2)} spread on base shares"),
               ("Dilution", pc(pd["dilution"]), "new shares / post-IPO shares"),
               ("Public float", pc(pd["float_pct"]), "IPO shares / all shares")],
     "points": [f"Use of proceeds: {bn(pd['rsu_tax'])} RSU tax withholding; the rest, {bn(pd['gcp'])}, general corporate purposes including compute.",
                f"Net tangible book value ${pd['ntbv']:.2f} a share pro forma: ${pd['ntbv_dilution']:.2f} dilution to new investors."]},
    {"type": "kpi", "id": "demand", "eyebrow": "Demand", "title": "Demand let the deal price above the range and upsize",
     "cards": [("Above the range top", sg(dm["price_vs_range_top"]), "$83 vs $78"),
               ("Primary upsize", sg(dm["primary_upsize"]), "shares at pricing vs launch"),
               ("Greenshoe", pc(dm["greenshoe_pct_of_base"], 0), "of base, exercised in full"),
               ("Day-one open", f"${dm['listing_open']:.2f}", f"{sg(dm['listing_open_gain_pct'])} on the offer")],
     "points": [f"At the day-one close, IPO buyers were {bn(dm['money_left_on_table_ipo'])} up: money left on the table.",
                f"Placement buyers at $83 were {bn(dm['private_placement_gain'])} up at the same close."]},
    {"type": "table", "id": "aftermarket", "eyebrow": "Aftermarket, return from $83", "title": f"The day-one gain reversed within a week: ${an['latest_close']:.2f} on 25 Nov",
     "header": ["Checkpoint", "ANT", "Nasdaq Comp.", "Nasdaq-100", "ANT vs Nasdaq-100"], "widths": [32, 17, 17, 17, 17], "hl": 2, "rows": after_rows,
     "points": [f"Money left on the table: {bn(an['money_left_day_one'])} at the day-one close, {bn(an['money_left_latest'])} at the 25-Nov close.",
                "The +30-day checkpoint is the 21 December 2026 close."]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "Rebuilt from public filings, facts only",
     "points": ["148 sourced figures from 20 SEC and Nasdaq documents, each with its URL, page and date in data/*.csv.",
                "Python computes every figure; the Excel workbook computes the same figures with live formulas and 12 integrity checks.",
                "Peers are Alphabet, the only listed competitor the S-1 names, plus Microsoft and Meta as a stated selection.",
                "Aftermarket checkpoints that have not happened yet are left blank.",
                "This deck contains no pricing view; the analyst view is in the write-up, labelled as judgement."]},
]
K.deck(ROOT / "design" / "slides", "Anthropic IPO - ECM case study", slides, FOOT,
       [("The deal", "cover"), ("Valuation", "valuation"), ("Proceeds and demand", "proceeds"), ("Aftermarket and method", "aftermarket")])

kp = [("Total raise", bn(pd["gross_total"]), f"IPO {bn(pd['gross_ipo'])}"), ("Offer price", "$83.00", "range $70–78"),
      ("EV / LTM revenue", mx(v["ev_ltm_revenue"]), f"peer median {mx(ps['ev_ltm_revenue']['median'])}"),
      ("Day one", sg(dm["listing_gain_pct"]), f"close ${dm['listing_close']:.2f}"), ("25 Nov 2026", sg(lt["ANT"]), f"${an['latest_close']:.2f}")]
onepager = {"page_title": "Anthropic IPO summary", "h": 1180, "board": "Deal one-pager", "eyebrow": "ECM case study · Nasdaq: ANT",
            "title": "Anthropic IPO: above the range, then back to the offer price",
            "subline": "Priced 18 Nov 2026 · first trade 19 Nov 2026 · USD · reconstructed from SEC filings and Nasdaq data",
            "rec_title": "What the numbers show", "rec_lines": [("Implied revenue:", f"{bn(an['implied_revenue_at_peer_median'], 0)} at the peer median, {mx(an['implied_revenue_x_run_rate'])} Q3 run-rate"),
                                                               ("Table money:", f"{bn(an['money_left_day_one'])} on day one; IPO buyers {bn(abs(an['money_left_latest']))} down by 25 Nov")],
            "kpis": kp,
            "left": [{"title": "Raise structure", "stack": [("Primary IPO", pd["gross_primary_ipo"] / pd["gross_total"] * 100, K.NAVY),
                                                            ("Placement", pd["gross_private_placement"] / pd["gross_total"] * 100, K.BLUE),
                                                            ("", pd["gross_secondary"] / pd["gross_total"] * 100, K.STEEL)],
                      "table": (["", "USD bn"], [["Primary IPO, incl. greenshoe", f"{pd['gross_primary_ipo']:.1f}"], ["Secondary", f"{pd['gross_secondary']:.1f}"],
                                                 ["Class N private placement", f"{pd['gross_private_placement']:.1f}"], ["Gross raise", f"{pd['gross_total']:.1f}"]]), "total": True},
                     {"title": "Offer terms", "table": (["", "Value"], [["Above range top", sg(dm["price_vs_range_top"])], ["Primary upsize", sg(dm["primary_upsize"])],
                                                                       ["Dilution / public float", f"{pc(pd['dilution'])} / {pc(pd['float_pct'])}"],
                                                                       ["Underwriting spread", pc(pd["underwriting_fee_pct"], 2)]])}],
            "right": [{"title": "EV / LTM revenue vs peers", "bars": [(lab, x, d) for lab, x, d, _ in peer_bars]},
                      {"title": "Aftermarket, return from $83", "table": (["Checkpoint", "ANT", "Nasdaq-100"], [[r[0], r[1], r[3]] for r in after_rows[:2]])}],
            "risks_title": "EV / LTM revenue at $83 by share-count definition",
            "risks": [(lab, mx(s["ev_ltm_revenue"]), f"{mx(s['x_peer_median'])} the peer median") for lab, s in
                      zip(["Basic ex sub-held; notes as debt", "Basic; notes as debt", "FD ex sub-held", "Fully diluted (base)"], sens.values())],
            "boxes": [("Sources", "S-1/A, pricing FWP, 424B4 and 8-K; peers' 10-Q and SEC XBRL; Nasdaq closes. 148 figures from 20 documents"),
                      ("Facts only", "No pricing view here: the analyst view is in docs/ipo_case.md, labelled as judgement")],
            "foot": FOOT}
dash = {"page_title": "Anthropic IPO dashboard concept", "h": 1400, "board": "Deal dashboard concept", "brand": "ECM case · Anthropic (ANT)", "tag": "SEC filings",
        "toggles": ["$83 IPO", "$97.17 day one"], "toggle_label": "Price point",
        "nav": ["Overview", "Offer terms", "Valuation", "Peers", "Share-count sensitivity", "Proceeds", "Demand", "Aftermarket", "Sources"],
        "side_note": ("Checks", "12 workbook integrity checks", "Python and Excel compute the same values"),
        "title": "Overview", "subline": "Anthropic, PBC · Nasdaq · priced 18 November 2026",
        "alert": ("Above the range, then back to the offer.", f"Day one {sg(dm['listing_gain_pct'])}; {sg(lt['ANT'])} by 25 Nov 2026."),
        "kpis": [("Total raise", f"{pd['gross_total']:.1f}", "USD bn · incl. placement"),
                 ("Market cap at $83", f"{v['market_cap_basic'] / 1000:.2f}", "USD tn · basic"),
                 ("EV / LTM revenue", mx(v["ev_ltm_revenue"]), f"{mx(v['ev_ltm_revenue'] / ps['ev_ltm_revenue']['median'])} peer median"),
                 ("Primary upsize", sg(dm["primary_upsize"]), "at pricing"), ("Public float", pc(pd["float_pct"]), "of all shares"),
                 ("Day-one gain", f"{dm['money_left_on_table_ipo']:.1f}", "USD bn to IPO buyers")],
        "chart": {"title": "Quarterly revenue", "sub": f"USD m · {Q[qs[0]]:,.0f} in Q1-25 to {Q[qs[-1]]:,.0f} in Q3-26 (424B4)",
                  "labels": qs, "ticks": [q.replace("-20", " '") for q in qs],
                  "series": [("Revenue", [Q[q] for q in qs], K.BLUE)]},
        "rows": [[{"title": "Valuation across the range", "table": (["", "$70", "$78", "$83"], [r[:4] for r in val_rows])},
                  {"title": "EV / LTM revenue vs peers", "bars": [(lab, x, d) for lab, x, d, _ in peer_bars]}],
                 [{"title": "Proceeds, USD bn", "table": (["", "Value"], [["Gross raise", f"{pd['gross_total']:.1f}"], ["Net proceeds (reported)", f"{pd['net_proceeds_reported']:.1f}"],
                                                                          ["Fees and expenses", f"{pd['fees_and_expenses']:.2f}"], ["RSU tax withholding", f"{pd['rsu_tax']:.1f}"]])},
                  {"title": "Aftermarket, return from $83", "table": (["Checkpoint", "ANT", "Nasdaq-100"], [[r[0], r[1], r[3]] for r in after_rows[:2]])}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "Anthropic IPO - Deal One-Pager and Dashboard Design", onepager, dash)
print("built")
