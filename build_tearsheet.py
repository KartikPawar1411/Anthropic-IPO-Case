"""Build output/Anthropic_IPO_Tearsheet.pdf: a one-page deal tearsheet from output/results.json.

Facts only: every number comes from results.json (run `python src/ipo_case.py` first). No pricing view.
"""
import json
import re
from pathlib import Path

from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.shapes import Drawing, Line, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).parent
R = json.loads((ROOT / "output" / "results.json").read_text())
OUT = ROOT / "output" / "Anthropic_IPO_Tearsheet.pdf"

NAVY, TEAL, SLATE, STEEL, MINT, RED, LIGHT = (colors.HexColor(h) for h in
                                              ("#0A2540", "#1F5AA6", "#C3CCD8", "#7F9CC2", "#A9C1E0", "#B42318", "#EEF2F7"))
t, op, v, vc = R["terms"], R["operating"], R["valuation"]["ipo_price"], R["valuation"]
pd, dm, am, an, ps, pm = R["proceeds"], R["demand"], R["aftermarket"], R["analytics"], R["peer_summary"], R["peers"]

bn = lambda x, d=1: f"${x:,.{d}f}bn"  # noqa: E731
tn = lambda x: f"${x / 1000:,.2f}tn"  # noqa: E731
mx = lambda x: f"{x:.1f}x"  # noqa: E731
pc = lambda x, d=1: f"{x * 100:+,.{d}f}%"  # noqa: E731
pp = lambda x, d=1: f"{x * 100:,.{d}f}%"  # noqa: E731
FIN = {}
for _r in __import__("csv").DictReader(open(ROOT / "data" / "financials.csv", encoding="utf-8")):
    FIN.setdefault(_r["metric"], {})[_r["period"]] = float(_r["value"]) if _r["value"] else None

base = ParagraphStyle("b", fontName="Helvetica", fontSize=7.8, leading=9.6, textColor=colors.HexColor("#0A2540"))
small = ParagraphStyle("s", parent=base, fontSize=6.4, leading=7.8, textColor=colors.HexColor("#5E6878"))
head = ParagraphStyle("h", parent=base, fontName="Helvetica-Bold", fontSize=8.6, leading=10.5, textColor=colors.white, backColor=NAVY, borderPadding=(2, 3, 2, 3), spaceBefore=6, spaceAfter=5)

HDR_BG = NAVY
_NEG = re.compile(r"^[−-]\s?((?:US\$|SAR |INR |Rs |₹|\$)?[\d,]*\.?\d+(?:\s?(?:%|x|bp|pp|cr|mn|bn|m))?)$")
_BLANK = {"", "–", "—", "-", "n/a", "n.a.", "n.m."}


def _isnum(s):
    s = re.sub(r"<[^>]+>", "", str(s)).strip()
    return bool(s) and len(s) < 22 and (s[0].isdigit() or s[0] in "-−+($₹~" or s.startswith(("US$", "SAR", "INR", "Rs", "USD")))


def cells(rows, bold_cols=(0,), bold_rows=(), style=None):
    """Banking table cells: white bold header on navy, figure columns right-aligned, bare negatives in brackets."""
    st = style or base
    ncol = max(len(r) for r in rows)
    body = rows[1:] or rows
    numc = []
    for j in range(ncol):
        col = [r[j] for r in body if j < len(r) and re.sub(r"<[^>]+>", "", str(r[j])).strip().lower() not in _BLANK]
        numc.append(j > 0 and bool(col) and sum(_isnum(c) for c in col) * 2 >= len(col))
    out = []
    for i, r in enumerate(rows):
        line = []
        for j, c in enumerate(r):
            txt = str(c)
            if i and _NEG.match(txt.strip()):
                txt = _NEG.sub(r"(\1)", txt.strip())
            if i == 0 or j in bold_cols or i in bold_rows:
                txt = f"<b>{txt}</b>"
            line.append(Paragraph(txt, ParagraphStyle(f"c{i}{j}", parent=st, alignment=2 if numc[j] else 0,
                                                      textColor=colors.white if i == 0 else st.textColor)))
        out.append(line)
    return out
W, H = landscape(letter)
M = 0.4 * inch
COLW = (W - 2 * M - 2 * 0.22 * inch) / 3


def kv(rows, widths=(1.25 * inch, None)):
    w0 = widths[0]
    tbl = Table([[Paragraph(a, base), Paragraph(b, base)] for a, b in rows], colWidths=[w0, COLW - w0])
    tbl.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#D0D7E1")),
                             ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                             ("TOPPADDING", (0, 0), (-1, -1), 1.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                             ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")]))
    return tbl


def grid(rows, widths, bold_last=False):
    data = cells(rows, bold_cols=(), bold_rows=(len(rows) - 1,) if bold_last else ())
    tbl = Table(data, colWidths=widths)
    st = [("BACKGROUND", (0, 0), (-1, 0), HDR_BG), ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#D0D7E1")),
          ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
          ("TOPPADDING", (0, 0), (-1, -1), 1.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.4)]
    if bold_last:
        st.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#E4ECF6")))
    tbl.setStyle(TableStyle(st))
    return tbl


def bar_h(labels, values, fills, title, width, height=1.45 * inch, fmt="%.1fx"):
    d = Drawing(width, height)
    c = HorizontalBarChart()
    c.x, c.y, c.width, c.height = 78, 6, width - 112, height - 26
    c.data = [values]
    c.categoryAxis.categoryNames = labels
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.8
    c.categoryAxis.reverseDirection = 1
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = 0, max(values) * 1.15
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = fmt, 6.8, "Helvetica"
    c.barLabels.boxAnchor, c.barLabels.dx = "w", 2
    c.bars.strokeColor = None
    for i, f in enumerate(fills):
        c.bars[(0, i)].fillColor = f
    c.categoryAxis.strokeColor = colors.HexColor("#C3CCD8")
    d.add(c)
    d.add(String(0, height - 10, title, fontName="Helvetica-Bold", fontSize=7.6, fillColor=NAVY))
    return d


def price_path(width, height=1.45 * inch):
    labels = ["Range\nlow", "Range\nhigh", "IPO", "Day-1\nopen", "Day-1\nclose", "25-Nov"]
    vals = [t["price_range_low"], t["price_range_high"], t["final_issue_price"], dm["listing_open"], dm["listing_close"], an["latest_close"]]
    d = Drawing(width, height)
    c = VerticalBarChart()
    c.x, c.y, c.width, c.height = 6, 18, width - 12, height - 40
    y83 = c.y + c.height * t["final_issue_price"] / (max(vals) * 1.18)
    d.add(Line(c.x, y83, c.x + c.width, y83, strokeColor=RED, strokeWidth=0.6, strokeDashArray=[2, 2]))
    c.data = [vals]
    c.categoryAxis.categoryNames = labels
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.2
    c.categoryAxis.labels.dy = -2
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = 0, max(vals) * 1.18
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = "$%.2f", 6.4, "Helvetica"
    c.barLabels.nudge = 6
    c.bars.strokeColor = None
    for i, f in enumerate([SLATE, SLATE, TEAL, MINT, STEEL, STEEL]):
        c.bars[(0, i)].fillColor = f
    d.add(c)
    d.add(String(0, height - 10, "ANT price path (USD per share); dashed line = $83 IPO price", fontName="Helvetica-Bold", fontSize=7.6, fillColor=NAVY))
    return d


def quarterly_revenue(width, height=1.5 * inch):
    qs = ["Q1-2025", "Q2-2025", "Q3-2025", "Q4-2025", "Q1-2026", "Q2-2026", "Q3-2026"]
    vals = [FIN["revenue_quarter"][q] / 1000 for q in qs]
    d = Drawing(width, height)
    c = VerticalBarChart()
    c.x, c.y, c.width, c.height = 6, 16, width - 12, height - 36
    c.data = [vals]
    c.categoryAxis.categoryNames = [q.replace("-20", " '") for q in qs]
    c.categoryAxis.labels.fontName, c.categoryAxis.labels.fontSize = "Helvetica", 6.4
    c.valueAxis.visible = 0
    c.valueAxis.valueMin, c.valueAxis.valueMax = 0, max(vals) * 1.18
    c.barLabelFormat, c.barLabels.fontSize, c.barLabels.fontName = "$%.1fbn", 6.4, "Helvetica"
    c.barLabels.nudge = 6
    c.bars.strokeColor = None
    for i in range(len(vals)):
        c.bars[(0, i)].fillColor = TEAL if i == len(vals) - 1 else STEEL
    d.add(c)
    d.add(String(0, height - 10, f"Quarterly revenue (424B4 p.165); Q3-26 {pc(op['q3_yoy_growth'], 0)} y/y", fontName="Helvetica-Bold", fontSize=7.6, fillColor=NAVY))
    return d


def header_band(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, H - 0.78 * inch, W, 0.78 * inch, stroke=0, fill=1)
    canvas.setFillColor(colors.HexColor("#1F5AA6"))
    canvas.rect(0, H - 0.78 * inch - 2.5, W, 2.5, stroke=0, fill=1)
    canvas.setFont("Helvetica", 5.8)
    canvas.setFillColor(colors.HexColor("#A9C1E0"))
    canvas.drawRightString(W - M, H - 0.16 * inch, "STRICTLY PRIVATE AND CONFIDENTIAL  |  FOR DISCUSSION PURPOSES ONLY")
    canvas.setStrokeColor(colors.HexColor("#D0D7E1"))
    canvas.setLineWidth(0.5)
    canvas.line(M, 0.37 * inch, W - M, 0.37 * inch)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 17)
    canvas.drawString(M, H - 0.42 * inch, "Anthropic, PBC (Nasdaq: ANT)  |  IPO tearsheet")
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(MINT)
    canvas.drawString(M, H - 0.62 * inch, f"Priced 18-Nov-2026 at ${t['final_issue_price']:.2f}  |  first trade 19-Nov-2026  |  "
                      f"{bn(pd['gross_total'])} total raise  |  facts only, data to 25-Nov-2026")
    stats = [(tn(v["market_cap_fd"]), "FD market cap at IPO"), (mx(v["ev_ltm_revenue"]), "EV / LTM revenue"), (pc(dm["listing_gain_pct"]), "day-one close")]
    x = W - M
    for big, lab in reversed(stats):
        canvas.setFont("Helvetica-Bold", 15)
        canvas.setFillColor(colors.white)
        wbig = max(canvas.stringWidth(big, "Helvetica-Bold", 15), canvas.stringWidth(lab, "Helvetica", 7))
        canvas.drawRightString(x, H - 0.42 * inch, big)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MINT)
        canvas.drawRightString(x, H - 0.6 * inch, lab)
        x -= wbig + 0.3 * inch
    canvas.setFont("Helvetica", 6.2)
    canvas.setFillColor(colors.HexColor("#5E6878"))
    canvas.drawString(M, 0.28 * inch, "Sources: S-1/A No. 2 (10-Nov-2026), pricing FWP (18-Nov), 424B4 (18-Nov), 8-K (25-Nov), peers' 10-Q filings and SEC XBRL, Nasdaq closes. "
                      "Every figure with URL, page and date: data/*.csv and docs/sources.md.")
    canvas.drawString(M, 0.17 * inch, "This tearsheet reports facts and computed figures only; it contains no pricing view or recommendation.")
    canvas.restoreState()


def col1():
    out = [Paragraph("Offering", head), kv([
        ("Range / price", f"${t['price_range_low']:.0f}-{t['price_range_high']:.0f} (S-1/A, 10-Nov) / <b>${t['final_issue_price']:.2f}</b> ({pc(dm['price_vs_range_top'])} vs top)"),
        ("Class A sold", f"{t['primary_shares'] / 1e6:,.1f}m primary + {t['greenshoe_exercised_shares'] / 1e6:,.0f}m greenshoe (full) + {t['secondary_shares'] / 1e6:,.1f}m secondary"),
        ("Upsizing", f"Primary shares {pc(dm['primary_upsize'])} from launch ({t['range_primary_shares'] / 1e6:,.1f}m)"),
        ("Private placement", f"{bn(pd['gross_private_placement'])} Class N at $83: Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC"),
        ("Gross / net", f"{bn(pd['gross_total'])} gross; ~{bn(pd['net_proceeds_reported'])} net to company ({pp(pd['primary_share_of_total_raise'], 0)} primary)"),
        ("Use of proceeds", f"{bn(pd['rsu_tax'])} RSU tax withholding; rest general corporate purposes incl. compute"),
        ("Fees", f"{pp(pd['underwriting_fee_pct'], 2)} spread on base shares only; ${t['offering_expenses_company']:.0f}m expenses"),
        ("Bookrunners", "Goldman Sachs, Morgan Stanley (lead); 8 bookrunners, 12 co-managers"),
        ("Governance", "Class F (founders) 50.1% of votes; Class T (Long-Term Benefit Trust) elects board majority; Class N non-voting"),
    ])]
    out += [Spacer(1, 5), Paragraph("Timeline", head), kv([
        ("01-Jun-2026", "Confidential DRS submitted"), ("26-Oct-2026", "Public S-1 filed"),
        ("10-Nov-2026", "Range set at $70-78 (S-1/A No. 2)"), ("18-Nov-2026", "Effective; priced at $83, upsized"),
        ("19-Nov-2026", "First trade: open $%.2f, close $%.2f" % (dm["listing_open"], dm["listing_close"])),
        ("20-Nov-2026", "Closing, greenshoe and private placement"),
    ], widths=(0.85 * inch, None))]
    out += [Spacer(1, 6), quarterly_revenue(COLW)]
    return out


def col2():
    names = {"GOOGL": "Alphabet", "MSFT": "Microsoft", "META": "Meta"}
    out = [Paragraph("Valuation at $83 (USD)", head), grid([
        ["", "Range low", "Range high", "IPO", "Day-1 close"],
        ["Price"] + [f"${vc[k]['price']:.2f}" for k in ("range_low", "range_high", "ipo_price", "listing_close")],
        ["Mkt cap, basic"] + [tn(vc[k]["market_cap_basic"]) for k in ("range_low", "range_high", "ipo_price", "listing_close")],
        ["Mkt cap, FD"] + [tn(vc[k]["market_cap_fd"]) for k in ("range_low", "range_high", "ipo_price", "listing_close")],
        ["EV"] + [tn(vc[k]["ev"]) for k in ("range_low", "range_high", "ipo_price", "listing_close")],
        ["EV / LTM rev."] + [mx(vc[k]["ev_ltm_revenue"]) for k in ("range_low", "range_high", "ipo_price", "listing_close")],
        ["EV / run-rate"] + [mx(vc[k]["ev_run_rate_revenue"]) for k in ("range_low", "range_high", "ipo_price", "listing_close")],
    ], [0.86 * inch] + [(COLW - 0.86 * inch) / 4] * 4)]
    out.append(Paragraph(f"LTM revenue {bn(op['ltm_revenue'])}; Q3-26 run-rate {bn(op['run_rate_revenue'])}; net cash {bn(v['net_cash'])} pro forma. "
                         "FD adds 1.55bn Amazon note shares, unvested RSUs and options (treasury method).", small))
    out += [Spacer(1, 4), bar_h(["Anthropic @ $83", "Anthropic, run-rate"] + [names[k] for k in ("MSFT", "GOOGL", "META")],
                                [v["ev_ltm_revenue"], v["ev_run_rate_revenue"]] + [pm[k]["ev_ltm_revenue"] for k in ("MSFT", "GOOGL", "META")],
                                [TEAL, MINT, SLATE, SLATE, SLATE], f"EV / revenue vs peers (peer median {mx(ps['ev_ltm_revenue']['median'])}, 10-Nov closes)", COLW)]
    out += [grid([["Peer", "EV/LTM rev.", "EV/LTM EBIT", "P/E", "Growth", "Op. margin"]] +
                 [[names[k], mx(pm[k]["ev_ltm_revenue"]), mx(pm[k]["ev_ltm_operating_income"]), mx(pm[k]["pe"]), pp(pm[k]["revenue_growth"], 0), pp(pm[k]["operating_margin"], 0)]
                  for k in ("GOOGL", "MSFT", "META")],
                 [0.72 * inch] + [(COLW - 0.72 * inch) / 5] * 5)]
    out.append(Paragraph("Alphabet is the only listed competitor named in the S-1 (p.244); Microsoft and Meta are a selection. Google and Microsoft bought in the private placement.", small))
    return out


def col3():
    S = an["sensitivity"]
    out = [Paragraph("What the numbers show", head), kv([
        ("Implied revenue", f"At the peer-median multiple, $83 implies <b>{bn(an['implied_revenue_at_peer_median'], 0)}</b> of LTM revenue: "
                            f"{an['implied_revenue_x_run_rate']:.1f}x the Q3 run-rate"),
        ("Definitions", f"EV / LTM revenue spans <b>{mx(an['sensitivity_low'])}-{mx(an['sensitivity_high'])}</b> on share count and note treatment; "
                        f"the low end is {mx(S['basic_ex_sub_notes_debt']['x_peer_median'])} the peer median"),
        ("Growth gap", f"9M revenue {pc(an['anthropic_growth_9m'], 0)} y/y vs peer median LTM {pc(an['peer_growth_median'], 0)}"),
        ("Table money", f"{bn(dm['money_left_on_table_ipo'])} left at the day-1 close; <b>{'-' if an['money_left_latest'] < 0 else ''}{bn(abs(an['money_left_latest']))}</b> at the 25-Nov close"),
    ], widths=(0.85 * inch, None))]
    out += [Spacer(1, 4), price_path(COLW)]
    rows = [["Checkpoint", "ANT", "Nasdaq Comp.", "Nasdaq-100"]]
    for k, lab in (("Listing day", "Day 1 (19-Nov)"), ("Latest (+6 days)", "25-Nov (+6d)")):
        rows.append([lab, pc(am[k]["ANT"]), pc(am[k]["COMP"]), pc(am[k]["NDX"])])
    rows += [["+30 / +90 / +180d", "not elapsed", "", ""]]
    out += [Paragraph("Aftermarket (from $83 and 18-Nov index closes)", head), grid(rows, [1.0 * inch] + [(COLW - 1.0 * inch) / 3] * 3)]
    out.append(Paragraph(f"Dilution from new shares {pp(pd['dilution'])}; IPO float {pp(pd['float_pct'])} of all shares; "
                         f"NTBV dilution to new investors ${t['dilution_per_share_new_investors']:.2f}/share.", small))
    out += [Spacer(1, 5), Paragraph("EV / LTM revenue at $83 by definition", head), grid(
        [["Share count; notes", "EV", "EV/rev.", "x peers"]] +
        [[lab, tn(S[k]["ev"]), mx(S[k]["ev_ltm_revenue"]), mx(S[k]["x_peer_median"])] for k, lab in (
            ("basic_ex_sub_notes_debt", "Basic ex sub-held; debt"), ("basic_notes_debt", "Basic; debt"),
            ("fd_ex_sub", "FD ex sub-held; shares"), ("fd", "FD; shares (base)"))],
        [1.35 * inch] + [(COLW - 1.35 * inch) / 3] * 3, bold_last=True)]
    return out


doc = SimpleDocTemplate(str(OUT), pagesize=landscape(letter), leftMargin=M, rightMargin=M, topMargin=0.92 * inch, bottomMargin=0.42 * inch,
                        title="Anthropic IPO tearsheet", author="ECM case study", subject="Facts-only IPO tearsheet")
layout = Table([[col1(), col2(), col3()]], colWidths=[COLW, COLW + 0.22 * inch, COLW + 0.22 * inch])  # the gap is the left padding of columns 2 and 3
layout.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                            ("LEFTPADDING", (1, 0), (2, 0), 0.22 * inch)]))
doc.build([layout], onFirstPage=header_band)
print(f"wrote {OUT}")
