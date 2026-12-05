"""Build output/Anthropic_IPO_Case.xlsx: inputs with sources, every output an Excel formula.
Run recalc.ps1 afterwards so Excel calculates and caches the results. Facts only: no pricing view."""
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src"))
import ipo_case as m  # noqa: E402

OUT = ROOT / "output" / "Anthropic_IPO_Case.xlsx"
NAVY = "0A2540"
BLUE, BLACK = Font(name="Calibri", size=10, color="0000FF"), Font(name="Calibri", size=10)
BOLD, NOTE = Font(name="Calibri", size=10, bold=True), Font(name="Calibri", size=9, italic=True, color="595959")
WHITE_B, TITLE = Font(name="Calibri", size=10, bold=True, color="FFFFFF"), Font(name="Calibri", size=14, bold=True, color=NAVY)
FILL = PatternFill("solid", fgColor=NAVY)
F_BN, F_MN, F_SH, F_X, F_PCT, F_PX = '#,##0.0;(#,##0.0)', '#,##0;(#,##0)', '#,##0', '0.0"x"', '0.0%;(0.0%)', '#,##0.00'

wb = Workbook()
wb.remove(wb.active)
cells = {}


def name(n, ref):
    wb.defined_names[n] = DefinedName(n, attr_text=ref)


def sheet(title, heading, sub=None):
    ws = wb.create_sheet(title)
    ws["A1"], ws["A1"].font = heading, TITLE
    if sub:
        ws["A2"], ws["A2"].font = sub, NOTE
    ws.sheet_view.showGridLines = False
    return ws


def header(ws, row, labels):
    for i, lab in enumerate(labels, start=1):
        c = ws.cell(row=row, column=i, value=lab)
        c.font, c.fill = WHITE_B, FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def put(ws, r, c, v, fmt=None, font=None, key=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = font or (BLACK if isinstance(v, str) and v.startswith("=") else BLUE)
    if fmt:
        cell.number_format = fmt
    if key:
        cells[key] = f"'{ws.title}'!{cell.coordinate}"
    return cell


def absref(ws, coord):
    col = "".join(ch for ch in coord if ch.isalpha())
    return f"'{ws.title}'!${col}${coord[len(col):]}"


def widths(ws, w):
    for i, x in enumerate(w, start=1):
        ws.column_dimensions[get_column_letter(i)].width = x


def block(ws, start, rows, col=2):
    """rows: (label, formula-or-value, fmt, key). Formulas may use {key} for rows in this block."""
    pos = {k: start + i for i, (_, _, _, k) in enumerate(rows) if k}
    for i, (lab, f, fmt, key) in enumerate(rows):
        r = start + i
        put(ws, r, 1, lab, font=BOLD if f is None else BLACK)
        if f is not None:
            put(ws, r, col, f.format(**{k: f"B{v}" for k, v in pos.items()}) if isinstance(f, str) else f, fmt, key=key)
    return start + len(rows)


# ---------------------------------------------------------------- Terms
ws = sheet("Terms", "Anthropic, PBC IPO: offer terms", "Blue = input from SEC filings (see source columns). USD million unless stated.")
header(ws, 4, ["Field", "Value", "Unit", "Source URL", "Page", "Source date", "Notes"])
r = 5
for row in m.read("ipo_terms.csv"):
    v = m._num(row["value"])
    fmt = F_SH if row["unit"] == "shares" else (F_MN if row["unit"] == "USD mn" else (F_PX if row["unit"].startswith("USD/") else None))
    put(ws, r, 1, row["field"], font=BLACK)
    put(ws, r, 2, v, fmt)
    for j, k in enumerate(["unit", "source_url", "source_page", "source_date", "notes"], start=3):
        put(ws, r, j, row[k], font=NOTE if k == "notes" else BLACK)
    if isinstance(v, float):
        name("t_" + row["field"], absref(ws, f"B{r}"))
    r += 1
widths(ws, [36, 18, 10, 60, 12, 12, 60])
ws.freeze_panes = "B5"

# ---------------------------------------------------------------- Financials
ws = sheet("Financials", "Consolidated statements of operations (424B4)", "USD million. FY = year to 31 Dec. Quarters unaudited.")
periods = ["FY2023", "FY2024", "FY2025", "9M2025", "9M2026"]
header(ws, 4, ["Metric"] + periods + ["Page"])
fin = m.financials()
meta = {}
for row in m.read("financials.csv"):
    meta.setdefault(row["metric"], row)
r = 5
for metric in ["revenue", "operating_loss", "net_loss", "fair_value_change_notes", "sbc", "adjusted_operating_income"]:
    put(ws, r, 1, metric, font=BLACK)
    for j, p in enumerate(periods, start=2):
        put(ws, r, j, fin[metric][p], F_MN)
        name(f"f_{metric}_{p}", absref(ws, f"{get_column_letter(j)}{r}"))
    put(ws, r, 7, meta[metric]["source_page"], font=BLACK)
    r += 1
r += 1
qs = ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025", "Q1-2026", "Q2-2026", "Q3-2026"]
header(ws, r, ["Quarter"] + qs)
r += 1
qrow = {}
for metric in ["revenue_quarter", "operating_income_quarter"]:
    put(ws, r, 1, metric, font=BLACK)
    for j, q in enumerate(qs, start=2):
        put(ws, r, j, fin[metric][q], F_MN)
        name(f"q_{metric}_{q.replace('-', '_')}", absref(ws, f"{get_column_letter(j)}{r}"))
    qrow[metric] = r
    r += 1
put(ws, r, 1, "Revenue growth q/q", font=BLACK)
for j in range(3, 9):
    c, p = get_column_letter(j), get_column_letter(j - 1)
    put(ws, r, j, f"={c}{qrow['revenue_quarter']}/{p}{qrow['revenue_quarter']}-1", F_PCT)
r += 2
r = block(ws, r, [
    ("Derived (USD bn)", None, None, None),
    ("LTM revenue (Q4-25 to Q3-26)", "=(f_revenue_FY2025+f_revenue_9M2026-f_revenue_9M2025)/1000", F_BN, "ltm_revenue"),
    ("Check: sum of four quarters", "=(q_revenue_quarter_Q4_2025+q_revenue_quarter_Q1_2026+q_revenue_quarter_Q2_2026+q_revenue_quarter_Q3_2026)/1000-{ltm_revenue}", F_BN, "ltm_check"),
    ("Run-rate revenue (Q3-26 x 4)", "=q_revenue_quarter_Q3_2026*4/1000", F_BN, "run_rate_revenue"),
    ("LTM adjusted operating income", "=(f_adjusted_operating_income_FY2025+f_adjusted_operating_income_9M2026-f_adjusted_operating_income_9M2025)/1000", F_BN, "ltm_adjusted_operating_income"),
    ("LTM GAAP operating income", "=(q_operating_income_quarter_Q4_2025+q_operating_income_quarter_Q1_2026+q_operating_income_quarter_Q2_2026+q_operating_income_quarter_Q3_2026)/1000", F_BN, "ltm_operating_income"),
    ("Q3 revenue growth y/y", "=q_revenue_quarter_Q3_2026/q_revenue_quarter_Q3_2025-1", F_PCT, "q3_yoy_growth"),
    ("9M revenue growth y/y", "=f_revenue_9M2026/f_revenue_9M2025-1", F_PCT, "nine_month_growth"),
    ("FY2025 revenue growth", "=f_revenue_FY2025/f_revenue_FY2024-1", F_PCT, "fy2025_growth"),
])
for k in ["ltm_revenue", "run_rate_revenue", "ltm_adjusted_operating_income", "ltm_operating_income", "q3_yoy_growth", "nine_month_growth", "fy2025_growth", "ltm_check"]:
    cells["op_" + k] = cells.pop(k)
    name("op_" + k, cells["op_" + k].replace("!", "!$").replace("!$B", "!$B$"))
widths(ws, [36, 12, 12, 12, 12, 12, 12, 12])

# ---------------------------------------------------------------- Peers
ws = sheet("Peers", "Peers at the price-range date (Nasdaq close, 10 Nov 2026)",
           "Alphabet is the only listed competitor named in the S-1 (p.244); Microsoft and Meta are selected. LTM to 30-Sep-2026 from 10-Q/10-K XBRL. USD million.")
P = m.peers()
header(ws, 4, ["Input"] + m.PEER_ORDER + ["Unit"])
put(ws, 5, 1, "Company", font=BLACK)
for j, s in enumerate(m.PEER_ORDER, start=2):
    put(ws, 5, j, P[s]["name"], font=BLACK)
prow = {}
r = 6
for key, unit, fmt in [("close_price_2026_11_10", "USD/share", F_PX), ("shares_outstanding", "shares", F_SH), ("ltm_revenue", "USD mn", F_MN), ("ltm_revenue_prior", "USD mn", F_MN),
                       ("ltm_operating_income", "USD mn", F_MN), ("ltm_net_income", "USD mn", F_MN), ("cash_and_securities", "USD mn", F_MN),
                       ("total_debt", "USD mn", F_MN), ("equity", "USD mn", F_MN)]:
    put(ws, r, 1, key, font=BLACK)
    for j, s in enumerate(m.PEER_ORDER, start=2):
        put(ws, r, j, P[s][key], fmt)
    put(ws, r, 5, unit, font=BLACK)
    prow[key] = r
    r += 1
put(ws, r, 1, "Per-figure sources and dates: data/peers.csv", font=NOTE)
r += 2
header(ws, r, ["Calculated (USD bn)"] + m.PEER_ORDER + ["Median", "Low", "High"])
r += 1
calc = ["market_cap", "ev", "ltm_revenue", "revenue_growth", "operating_margin", "ev_ltm_revenue", "ev_ltm_operating_income", "pe"]
crow = {k: r + i for i, k in enumerate(calc)}
labels = {"market_cap": "Market cap", "ev": "Enterprise value", "ltm_revenue": "LTM revenue", "revenue_growth": "LTM revenue growth y/y",
          "operating_margin": "LTM operating margin",
          "ev_ltm_revenue": "EV / LTM revenue", "ev_ltm_operating_income": "EV / LTM operating income", "pe": "P/E (LTM)"}
for k in calc:
    put(ws, crow[k], 1, labels[k], font=BLACK)
    fmt = F_PCT if k in ("operating_margin", "revenue_growth") else (F_X if k in m.MULTIPLES else F_BN)
    for j, s in enumerate(m.PEER_ORDER, start=2):
        c = get_column_letter(j)
        f = {"market_cap": f"={c}{prow['close_price_2026_11_10']}*{c}{prow['shares_outstanding']}/1E9",
             "ev": f"={c}{crow['market_cap']}+({c}{prow['total_debt']}-{c}{prow['cash_and_securities']})/1000",
             "ltm_revenue": f"={c}{prow['ltm_revenue']}/1000",
             "revenue_growth": f"={c}{prow['ltm_revenue']}/{c}{prow['ltm_revenue_prior']}-1",
             "operating_margin": f"={c}{prow['ltm_operating_income']}/{c}{prow['ltm_revenue']}",
             "ev_ltm_revenue": f"={c}{crow['ev']}/{c}{crow['ltm_revenue']}",
             "ev_ltm_operating_income": f"={c}{crow['ev']}/({c}{prow['ltm_operating_income']}/1000)",
             "pe": f"={c}{crow['market_cap']}/({c}{prow['ltm_net_income']}/1000)"}[k]
        put(ws, crow[k], j, f, fmt, key=f"peer_{s}_{k}")
    if k in m.MULTIPLES or k in ("operating_margin", "revenue_growth"):
        for j, fn in zip((5, 6, 7), ("MEDIAN", "MIN", "MAX")):
            put(ws, crow[k], j, f"={fn}(B{crow[k]}:D{crow[k]})", fmt, key=f"peer_{fn.lower()}_{k}")
        name(f"peer_median_{k}", absref(ws, f"E{crow[k]}"))
widths(ws, [30, 18, 18, 18, 12, 10, 10])

# ---------------------------------------------------------------- Valuation
ws = sheet("Valuation", "Valuation at the range, the IPO price and the listing-day close (USD bn)",
           "Share structure is the final deal (post greenshoe) in every column. Fully diluted adds Amazon note shares, unvested RSUs and options (treasury method).")
cases = [("range_low", "Range low", "=t_price_range_low"), ("range_high", "Range high", "=t_price_range_high"),
         ("ipo_price", "IPO price", "=t_final_issue_price"), ("listing_close", "Listing close", None)]
header(ws, 4, [""] + [c[1] for c in cases])
rows = ["price", "basic_shares", "fd_shares", "market_cap_basic", "market_cap_fd", "net_cash", "ev", "ev_ltm_revenue", "ev_run_rate_revenue", "ev_ltm_adjusted_operating_income"]
lab = {"price": "Price (USD/share)", "basic_shares": "Basic shares (all classes)", "fd_shares": "Fully diluted shares", "market_cap_basic": "Market cap, basic",
       "market_cap_fd": "Market cap, fully diluted", "net_cash": "Net cash (pro forma 30-Sep-26)", "ev": "Enterprise value",
       "ev_ltm_revenue": "EV / LTM revenue", "ev_run_rate_revenue": "EV / run-rate revenue", "ev_ltm_adjusted_operating_income": "EV / LTM adjusted operating income"}
vrow = {k: 5 + i for i, k in enumerate(rows)}
listing_close = next(float(x["close"]) for x in m.read("post_listing.csv") if x["label"] == "Listing day" and x["series"] == "ANT")
for k in rows:
    put(ws, vrow[k], 1, lab[k], font=BLACK)
for j, (case, _, pref) in enumerate(cases, start=2):
    c = get_column_letter(j)
    R = lambda k: f"{c}{vrow[k]}"  # noqa: E731
    f = {"price": pref if pref else listing_close,
         "basic_shares": "=t_shares_outstanding_post_greenshoe",
         "fd_shares": f"=t_shares_outstanding_post_greenshoe+t_amazon_note_conversion_shares+t_rsus_unvested+t_rsus_granted_after_q3+t_options_outstanding*MAX(0,1-t_options_wtd_avg_exercise_price/{R('price')})",
         "market_cap_basic": f"={R('basic_shares')}*{R('price')}/1E9",
         "market_cap_fd": f"={R('fd_shares')}*{R('price')}/1E9",
         "net_cash": "=(t_cash_pro_forma_as_adjusted_greenshoe-t_credit_facility_drawn)/1000",
         "ev": f"={R('market_cap_fd')}-{R('net_cash')}",
         "ev_ltm_revenue": f"={R('ev')}/op_ltm_revenue",
         "ev_run_rate_revenue": f"={R('ev')}/op_run_rate_revenue",
         "ev_ltm_adjusted_operating_income": f"={R('ev')}/op_ltm_adjusted_operating_income"}
    for k in rows:
        fmt = F_PX if k == "price" else (F_SH if "shares" in k else (F_X if k.startswith("ev_") else F_BN))
        put(ws, vrow[k], j, f[k], fmt, key=None if (k == "price" and not pref) else f"val_{case}_{k}")
r = vrow[rows[-1]] + 2
header(ws, r, ["vs peers (IPO price)", "Anthropic", "Peer median", "Premium / (discount)", "Peer low", "Peer high"])
r += 1
put(ws, r, 1, "EV / LTM revenue", font=BLACK)
put(ws, r, 2, f"=D{vrow['ev_ltm_revenue']}", F_X)
put(ws, r, 3, "=peer_median_ev_ltm_revenue", F_X)
put(ws, r, 4, f"=B{r}/C{r}-1", F_PCT, key="prem_ev_ltm_revenue")
put(ws, r, 5, f"={cells['peer_min_ev_ltm_revenue']}", F_X)
put(ws, r, 6, f"={cells['peer_max_ev_ltm_revenue']}", F_X)
r += 1
put(ws, r, 1, "P/E: not meaningful (net loss); EV / LTM operating income: GAAP LTM operating income is negative", font=NOTE)
r += 2

# Analytics: mechanical consequences of the IPO price (computed facts, no view)
header(ws, r, ["Analytics at the IPO price", "Value"])
r += 1
D = lambda k: f"$D${vrow[k]}"  # noqa: E731
a_rows = [
    ("Implied LTM revenue at peer-median EV / revenue (USD bn)", f"={D('ev')}/peer_median_ev_ltm_revenue", F_BN, "implied_revenue_at_peer_median"),
    ("  as multiple of Anthropic LTM revenue", "={implied_revenue_at_peer_median}/op_ltm_revenue", F_X, "implied_revenue_x_ltm"),
    ("  as multiple of Q3-26 run-rate revenue", "={implied_revenue_at_peer_median}/op_run_rate_revenue", F_X, "implied_revenue_x_run_rate"),
    ("Anthropic 9M revenue growth y/y", "=op_nine_month_growth", F_PCT, "anthropic_growth_9m"),
    ("Peer median LTM revenue growth y/y", "=peer_median_revenue_growth", F_PCT, "peer_growth_median"),
    ("Class N held by wholly owned subsidiary (shares)", "=t_class_n_issued_post-t_class_n_outstanding_accounting_post", F_SH, "subsidiary_held_class_n"),
]
a_pos = {k: r + i for i, (_, _, _, k) in enumerate(a_rows)}
for i, (labl, f, fmt, key) in enumerate(a_rows):
    put(ws, r + i, 1, labl, font=BLACK)
    put(ws, r + i, 2, f.format(**{k: f"B{v}" for k, v in a_pos.items()}), fmt, key=f"an_{key}")
r += len(a_rows) + 1
header(ws, r, ["EV / LTM revenue sensitivity at $83", "Shares", "EV (USD bn)", "EV / LTM revenue", "x peer median"])
r += 1
sub = f"B{a_pos['subsidiary_held_class_n']}"
basis = {"basic": "t_shares_outstanding_post_greenshoe", "basic_ex_sub": f"t_shares_outstanding_post_greenshoe-{sub}",
         "fd": D("fd_shares"), "fd_ex_sub": f"{D('fd_shares')}-{sub}"}
sens_rows = []
for key, labl, b, notes in m.SENSITIVITY:
    put(ws, r, 1, labl, font=BLACK)
    put(ws, r, 2, f"={basis[b]}", F_SH, key=f"sens_{key}_shares")
    put(ws, r, 3, f"=B{r}*t_final_issue_price/1E9-{D('net_cash')}" + ("+t_convertible_notes_pro_forma/1000" if notes == "debt" else ""), F_BN, key=f"sens_{key}_ev")
    put(ws, r, 4, f"=C{r}/op_ltm_revenue", F_X, key=f"sens_{key}_ev_ltm_revenue")
    put(ws, r, 5, f"=D{r}/peer_median_ev_ltm_revenue", F_X, key=f"sens_{key}_x_peer_median")
    sens_rows.append(r)
    r += 1
put(ws, r, 1, "Range of EV / LTM revenue across definitions", font=BOLD)
put(ws, r, 2, f"=MIN(D{sens_rows[0]}:D{sens_rows[-1]})", F_X, key="an_sensitivity_low")
put(ws, r, 3, f"=MAX(D{sens_rows[0]}:D{sens_rows[-1]})", F_X, key="an_sensitivity_high")
r += 2
put(ws, r, 1, "YOUR VIEW: how you would have priced it. Facts-only build: this section is left for you to write.", font=BOLD)
ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor="FFF2CC")
widths(ws, [44, 18, 18, 18, 18, 12])

# ---------------------------------------------------------------- Proceeds & Dilution
ws = sheet("Proceeds & Dilution", "Proceeds, use of proceeds and dilution (USD bn)")
block(ws, 4, [
    ("Primary IPO shares (base + greenshoe)", "=t_primary_shares+t_greenshoe_exercised_shares", F_SH, "primary_ipo_shares"),
    ("Gross primary IPO proceeds", "={primary_ipo_shares}*t_final_issue_price/1E9", F_BN, "gross_primary_ipo"),
    ("Gross secondary (selling stockholders)", "=t_secondary_shares*t_final_issue_price/1E9", F_BN, "gross_secondary"),
    ("Gross concurrent private placement", "=t_private_placement_shares*t_final_issue_price/1E9", F_BN, "gross_private_placement"),
    ("Total gross raise", "={gross_primary_ipo}+{gross_secondary}+{gross_private_placement}", F_BN, "gross_total"),
    ("Check: vs 8-K ($119.5bn, rounded)", "=ROUND({gross_total},1)-t_gross_proceeds_total/1000", F_BN, "chk_gross"),
    ("Secondary share of IPO shares", "=t_secondary_shares/t_ipo_total_shares", F_PCT, "secondary_share_of_ipo"),
    ("Primary share of total raise", "=({gross_primary_ipo}+{gross_private_placement})/{gross_total}", F_PCT, "primary_share_of_total_raise"),
    ("Underwriting fee (% of price)", "=t_underwriting_discount_per_share/t_final_issue_price", F_PCT, "underwriting_fee_pct"),
    ("Company fees and expenses", "=(t_underwriting_discount_company+t_offering_expenses_company)/1000", F_BN, "fees_and_expenses"),
    ("Net proceeds to company (calc)", "={gross_primary_ipo}+{gross_private_placement}-{fees_and_expenses}", F_BN, "net_proceeds_calc"),
    ("Net proceeds as reported (approx.)", "=t_net_proceeds_with_greenshoe/1000", F_BN, "net_proceeds_reported"),
    ("Use: RSU settlement tax withholding", "=t_rsu_tax_withholding/1000", F_BN, "rsu_tax"),
    ("Use: remainder, general corporate purposes incl. compute", "={net_proceeds_reported}-{rsu_tax}", F_BN, "gcp"),
    ("Cash, equivalents and ST investments after (pro forma)", "=t_cash_pro_forma_as_adjusted_greenshoe/1000", F_BN, "cash_after"),
    ("New shares issued (IPO primary + private placement)", "={primary_ipo_shares}+t_private_placement_shares", F_SH, "new_shares"),
    ("Dilution: new shares / post-IPO basic shares", "={new_shares}/t_shares_outstanding_post_greenshoe", F_PCT, "dilution"),
    ("Private placement share of post-IPO shares", "=t_private_placement_shares/t_shares_outstanding_post_greenshoe", F_PCT, "pp_share_of_post"),
    ("Public float: IPO shares / post-IPO basic shares", "=t_ipo_total_shares/t_shares_outstanding_post_greenshoe", F_PCT, "float_pct"),
    ("NTBV per share after offering (prospectus)", "=t_ntbv_per_share_pro_forma_as_adjusted", F_PX, "ntbv"),
    ("Dilution per share to new investors (prospectus)", "=t_dilution_per_share_new_investors", F_PX, "ntbv_dilution"),
])
for k in list(cells):
    if k in ("primary_ipo_shares", "gross_primary_ipo", "gross_secondary", "gross_private_placement", "gross_total", "chk_gross", "secondary_share_of_ipo",
             "primary_share_of_total_raise", "underwriting_fee_pct", "fees_and_expenses", "net_proceeds_calc", "net_proceeds_reported", "rsu_tax", "gcp",
             "cash_after", "new_shares", "dilution", "pp_share_of_post", "float_pct", "ntbv", "ntbv_dilution"):
        cells["pd_" + k] = cells.pop(k)
widths(ws, [52, 18])

# ---------------------------------------------------------------- Demand
ws = sheet("Demand", "Demand signals and money left on the table",
           "US IPOs publish no subscription by investor category: the signals below are what the filings disclose.")
lst = next(float(x["close"]) for x in m.read("post_listing.csv") if x["label"] == "Listing day" and x["series"] == "ANT")
block(ws, 4, [
    ("Price vs top of range", "=t_final_issue_price/t_price_range_high-1", F_PCT, "price_vs_range_top"),
    ("Price vs range midpoint", "=t_final_issue_price/AVERAGE(t_price_range_low,t_price_range_high)-1", F_PCT, "price_vs_range_mid"),
    ("Primary shares upsized (launch to pricing)", "=t_primary_shares/t_range_primary_shares-1", F_PCT, "primary_upsize"),
    ("Base deal upsized", "=(t_primary_shares+t_secondary_shares)/(t_range_primary_shares+t_range_secondary_shares)-1", F_PCT, "base_deal_upsize"),
    ("Greenshoe exercised as % of base deal", "=t_greenshoe_exercised_shares/(t_primary_shares+t_secondary_shares)", F_PCT, "greenshoe_pct_of_base"),
    ("Concurrent private placement (USD bn)", "=t_private_placement_amount/1000", F_BN, "pp"),
    ("Listing-day close (Nasdaq)", lst, F_PX, "listing_close"),
    ("Listing-day gain per share", "={listing_close}-t_final_issue_price", F_PX, "listing_gain_per_share"),
    ("Listing-day gain %", "={listing_gain_per_share}/t_final_issue_price", F_PCT, "listing_gain_pct"),
    ("Money left on the table, IPO shares (USD bn)", "={listing_gain_per_share}*t_ipo_total_shares/1E9", F_BN, "money_left_on_table_ipo"),
    ("  of which primary (company)", "={listing_gain_per_share}*(t_primary_shares+t_greenshoe_exercised_shares)/1E9", F_BN, "money_left_primary"),
    ("  of which secondary (sellers)", "={listing_gain_per_share}*t_secondary_shares/1E9", F_BN, "money_left_secondary"),
    ("Day-one gain on private placement shares (USD bn)", "={listing_gain_per_share}*t_private_placement_shares/1E9", F_BN, "private_placement_gain"),
    ("Latest close, 25-Nov (Nasdaq)", next(float(x["close"]) for x in m.read("post_listing.csv") if x["label"] == "Latest (+6 days)" and x["series"] == "ANT"), F_PX, "latest_close"),
    ("Money left on the table at the latest close (USD bn)", "=({latest_close}-t_final_issue_price)*t_ipo_total_shares/1E9", F_BN, "money_left_latest"),
])
for k in ["price_vs_range_top", "price_vs_range_mid", "primary_upsize", "base_deal_upsize", "greenshoe_pct_of_base", "pp", "listing_close",
          "listing_gain_per_share", "listing_gain_pct", "money_left_on_table_ipo", "money_left_primary", "money_left_secondary", "private_placement_gain",
          "latest_close", "money_left_latest"]:
    cells["dem_" + k] = cells.pop(k)
widths(ws, [50, 16])

# ---------------------------------------------------------------- Aftermarket
ws = sheet("Aftermarket", "Aftermarket returns vs Nasdaq Composite and Nasdaq-100",
           "Base = IPO price $83 and index closes on 18-Nov-2026 (pricing date). +30, +90 and +180 days have not elapsed (built 26-Nov-2026).")
header(ws, 4, ["Checkpoint", "Date", "ANT", "COMP", "NDX", "Return: ANT", "Return: COMP", "Return: NDX", "Excess vs COMP", "Excess vs NDX"])
rows_pl = m.read("post_listing.csv")
labels = ["Pricing (2026-11-18)"] + m.CHECKPOINTS
for i, labl in enumerate(labels):
    r = 5 + i
    px = {x["series"]: m._num(x["close"]) for x in rows_pl if x["label"] == labl}
    put(ws, r, 1, labl, font=BLACK)
    put(ws, r, 2, next(x["date"] or x["target_date"] for x in rows_pl if x["label"] == labl), font=BLACK)
    for j, s in enumerate(["ANT", "COMP", "NDX"], start=3):
        put(ws, r, j, px.get(s), F_PX)
    if i:
        for j, c in enumerate("CDE", start=6):
            put(ws, r, j, f'=IF({c}{r}="","n/a",{c}{r}/{c}$5-1)', F_PCT, key=f"am_{labl}_{c}")
        put(ws, r, 9, f'=IF(C{r}="","n/a",F{r}-G{r})', F_PCT, key=f"am_{labl}_xcomp")
        put(ws, r, 10, f'=IF(C{r}="","n/a",F{r}-H{r})', F_PCT, key=f"am_{labl}_xndx")
widths(ws, [22, 12, 10, 12, 12, 13, 13, 13, 15, 15])

# ---------------------------------------------------------------- Checks
ws = sheet("Checks", "Integrity checks (all should be TRUE)")
header(ws, 3, ["Check", "Result", "Difference"])
checks = [
    ("IPO shares = primary + greenshoe + secondary", "=t_primary_shares+t_greenshoe_exercised_shares+t_secondary_shares-t_ipo_total_shares"),
    ("Base deal = 980m shares (FWP)", "=t_primary_shares+t_secondary_shares-980000000"),
    ("Base offering size = base shares x price", "=(t_primary_shares+t_secondary_shares)*t_final_issue_price/1E6-t_base_offering_size"),
    ("Private placement purchasers sum to total", "=t_pp_google_shares+t_pp_nvidia_shares+t_pp_amd_shares+t_pp_broadcom_shares+t_pp_micron_shares+t_pp_microsoft_shares+t_pp_tsmc_shares-t_private_placement_shares"),
    ("Private placement amount = shares x price (USD mn, rounded)", "=ROUND(t_private_placement_shares*t_final_issue_price/1E6,0)-t_private_placement_amount"),
    ("Post-IPO shares: base + greenshoe", "=t_shares_outstanding_post_base+t_greenshoe_exercised_shares-t_shares_outstanding_post_greenshoe"),
    ("Class A post greenshoe = base Class A + option", "=t_class_a_post_base+t_greenshoe_exercised_shares-t_class_a_post_greenshoe"),
    ("Underwriting fee: company total = per share x primary base", "=ROUND(t_underwriting_discount_per_share*t_primary_shares/1E6,6)-t_underwriting_discount_company"),
    ("Underwriting fee: sellers total = per share x secondary", "=ROUND(t_underwriting_discount_per_share*t_secondary_shares/1E6,6)-t_underwriting_discount_sellers"),
    ("Net proceeds reconcile to $117.0bn (within $0.05bn)", f"=IF(ABS({cells['pd_net_proceeds_calc']}-t_net_proceeds_with_greenshoe/1000)<0.05,0,1)"),
    ("Gross raise reconciles to 8-K", f"={cells['pd_chk_gross']}"),
    ("LTM revenue = sum of four quarters", f"={cells['op_ltm_check']}"),
]
r = 4
for labl, f in checks:
    put(ws, r, 1, labl, font=BLACK)
    put(ws, r, 3, f, '#,##0.000000;(#,##0.000000);0', key=f"chk_diff_{r}")
    put(ws, r, 2, f"=ABS(C{r})<0.0005", key=f"chk_{r}")
    r += 1
put(ws, r + 1, 1, "All checks pass", font=BOLD)
put(ws, r + 1, 2, f"=AND(B4:B{r - 1})", key="chk_all")
widths(ws, [60, 10, 16])

wb._sheets = [wb[n] for n in ["Terms", "Financials", "Peers", "Valuation", "Proceeds & Dilution", "Demand", "Aftermarket", "Checks"]]
wb.active = 3
OUT.parent.mkdir(exist_ok=True)
wb.save(OUT)
(ROOT / "output" / "cell_map.json").write_text(json.dumps(cells, indent=1))
print(f"wrote {OUT} ({len(cells)} mapped cells)")
