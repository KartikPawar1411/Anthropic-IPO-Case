// Builds output/Anthropic_IPO_Case.pptx from output/results.json (`python src/ipo_case.py`).
// Facts only: no figure is typed here and there is no pricing view.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(path.join(__dirname, "scripts", "apply_theme.js"));

const R = JSON.parse(fs.readFileSync(path.join(__dirname, "output", "results.json"), "utf8"));
const OUT = path.join(__dirname, "output", "Anthropic_IPO_Case.pptx");
const THEME = {
  name: "ECM Case", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "1C2430", lt1: "FFFFFF", dk2: "1F2A44", lt2: "EEF1F5", accent1: "2E7D7A", accent2: "8A97A8",
            accent3: "3C5A80", accent4: "A9CFC9", accent5: "4E7D5B", accent6: "A23B2A", hlink: "3C5A80", folHlink: "8A97A8" },
};
const H = THEME.colors;
const t = R.terms, op = R.operating, vc = R.valuation, v = vc.ipo_price, ps = R.peer_summary, pd = R.proceeds, dm = R.demand, am = R.aftermarket;
const bn = (x, d = 1) => `$${x.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })}bn`;
const tn = (x) => `$${(x / 1000).toFixed(2)}tn`;
const mx = (x) => `${x.toFixed(1)}x`;
const pc = (x, d = 1) => `${x < 0 ? "−" : ""}${Math.abs(x * 100).toFixed(d)}%`;
const sg = (x, d = 1) => `${x >= 0 ? "+" : "−"}${Math.abs(x * 100).toFixed(d)}%`;
const usd = (x) => `$${x.toFixed(2)}`;
const mil = (x) => `${(x / 1e6).toLocaleString("en-US", { maximumFractionDigits: 1 })}m`;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Anthropic IPO: pricing reconstruction";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({ title: "COVER", background: { color: H.dk2 }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.9, w: 11.9, h: 1.4, fontFace: THEME.headFontFace, fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left" }, text: "" } },
  { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 3.45, w: 11.9, h: 1.0, fontFace: THEME.bodyFontFace, fontSize: 18, color: H.accent4, valign: "top", align: "left" }, text: "" } },
] });
pres.defineSlideMaster({ title: "CONTENT", background: { color: H.lt1 }, objects: [
  { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontFace: THEME.headFontFace, fontSize: 24, bold: true, color: C.text2, valign: "middle", align: "left" }, text: "" } },
  { placeholder: { options: { name: "source", type: "body", x: 0.6, y: 6.92, w: 11.2, h: 0.4, fontFace: THEME.bodyFontFace, fontSize: 9, color: H.accent2, valign: "middle" }, text: "" } },
], slideNumber: { x: 12.3, y: 6.92, w: 0.5, h: 0.4, fontFace: THEME.bodyFontFace, fontSize: 9, color: H.accent2, align: "right" } });

const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt" };
const quiet = () => ({ ...chartText, catAxisLabelColor: H.dk1, valAxisLabelColor: H.accent2, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
  dataLabelFontSize: 11, dataLabelColor: H.dk1, valGridLine: { color: "D9DEE3", size: 0.5 }, catGridLine: { style: "none" },
  showTitle: true, titleFontSize: 13, titleColor: H.dk2 });
const content = (title, source, section) => { const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section }); s.addText(title, { placeholder: "title" }); s.addText(source, { placeholder: "source" }); return s; };
function stat(s, x, y, w, h, big, label, color, nm) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.08, objectName: nm + " card" });
  s.addText(big, { x: x + 0.2, y: y + 0.12, w: w - 0.4, h: h * 0.55, fontSize: 28, bold: true, color: color || C.accent1, fontFace: THEME.headFontFace, margin: 0, valign: "bottom", isTextBox: true });
  s.addText(label, { x: x + 0.2, y: y + h * 0.62, w: w - 0.4, h: h * 0.34, fontSize: 12, color: C.text1, margin: 0, valign: "top", isTextBox: true });
}
const bullets = (s, items, x, y, w, h, size = 13) => s.addText(items.map((it, i) => ({ text: it, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6 } })),
  { x, y, w, h, fontSize: size, color: C.text1, valign: "top", margin: 0.05, isTextBox: true });
function table(s, rows, opt) {
  const hd = (x) => ({ text: x, options: { bold: true, color: C.background1, fill: { color: C.text2 }, fontSize: opt.fontSize || 12 } });
  s.addTable(rows.map((r, i) => (i ? r.map((c) => (typeof c === "object" ? c : { text: String(c) })) : r.map(hd))),
    { fontSize: 12, color: C.text1, border: { type: "solid", pt: 0.5, color: "D9DEE3" }, fill: { color: C.background1 }, valign: "middle", margin: 0.05, ...opt });
}

// 1. Cover
pres.addSection({ title: "Cover" });
{
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Cover" });
  s.addText("Anthropic IPO", { placeholder: "title" });
  s.addText(`How a ${bn(pd.gross_total)} Nasdaq listing was priced, sized and received  |  ECM case study, facts only, data to 25 Nov 2026`, { placeholder: "body" });
  [[bn(pd.gross_total), "Total raise incl. private placement"], [`$${t.final_issue_price}`, `Price vs $${t.price_range_low}–${t.price_range_high} range`],
   [tn(v.market_cap_basic * 1000 / 1000 * 1), "Market cap at IPO (basic)"], [sg(dm.listing_gain_pct), "Listing-day close vs IPO"]].forEach(([b, l], i) => {
    const x = 0.7 + i * 3.05;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 5.0, w: 2.8, h: 1.35, fill: { color: H.accent3 }, line: { type: "none" }, rectRadius: 0.08 });
    s.addText(b, { x: x + 0.2, y: 5.1, w: 2.4, h: 0.7, fontSize: 28, bold: true, color: C.background1, fontFace: THEME.headFontFace, margin: 0, valign: "bottom", isTextBox: true });
    s.addText(l, { x: x + 0.2, y: 5.85, w: 2.4, h: 0.4, fontSize: 12, color: H.accent4, margin: 0, isTextBox: true });
  });
  s.addText("Disclosure: this analysis was produced with Claude, a model built by Anthropic. It reports facts from SEC filings and Nasdaq data and contains no pricing view.",
    { x: 0.7, y: 6.6, w: 11.9, h: 0.5, fontSize: 11, italic: true, color: H.accent4, margin: 0, isTextBox: true });
}

// 2. Transaction summary
pres.addSection({ title: "Transaction" });
{
  const s = content(`Upsized ${pc(dm.primary_upsize, 0)} and priced ${pc(dm.price_vs_range_top)} above the range: ${bn(pd.gross_total)} raised, ${pc(pd.primary_share_of_total_raise, 0)} primary`,
    "Source: S-1/A No. 2 (10-Nov-2026) cover; pricing FWP (18-Nov-2026); 424B4 pp.20-21, 129, 330, 337; 8-K (25-Nov-2026) Item 8.01.", "Transaction");
  table(s, [["Term", "Detail"],
    ["Range at launch / IPO price", `$${t.price_range_low}–${t.price_range_high} / $${t.final_issue_price} (priced 18-Nov, traded 19-Nov)`],
    ["Primary Class A", `${mil(t.primary_shares)} base (${mil(t.range_primary_shares)} at launch) + ${mil(t.greenshoe_exercised_shares)} greenshoe, all exercised`],
    ["Secondary Class A", `${mil(t.secondary_shares)} shares by selling stockholders (${pc(pd.secondary_share_of_ipo)} of IPO shares)`],
    ["Concurrent private placement", `${bn(pd.gross_private_placement)} of non-voting Class N at the IPO price: Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC`],
    ["Net proceeds / use", `≈${bn(pd.net_proceeds_reported)}; ${bn(pd.rsu_tax)} RSU tax withholding, rest general corporate purposes incl. compute`],
    ["Fees", `Underwriting ${pc(pd.underwriting_fee_pct, 2)} of price (none on greenshoe or placement); expenses $${t.offering_expenses_company}m`],
    ["Shares after IPO", `${(t.shares_outstanding_post_greenshoe / 1e9).toFixed(2)}bn all classes; IPO float ${pc(pd.float_pct)}`],
    ["Governance", "Class F (Founder LLC) holds 50.1% of votes; Class T (Long-Term Benefit Trust) elects a board majority"],
    ["Lead bookrunners", "Goldman Sachs, Morgan Stanley (+ 8 bookrunners, 12 co-managers)"],
  ], { x: 0.6, y: 1.45, w: 8.2, colW: [2.3, 5.9], rowH: 0.42, fontSize: 11 });
  stat(s, 9.1, 1.45, 3.6, 1.5, tn(v.market_cap_basic), `Market cap at $83, basic (${tn(v.market_cap_fd)} fully diluted)`, C.accent1, "mcap");
  stat(s, 9.1, 3.15, 3.6, 1.5, bn(op.ltm_revenue), `LTM revenue to Sep-26; Q3 run-rate ${bn(op.run_rate_revenue)}`, C.accent3, "rev");
  stat(s, 9.1, 4.85, 3.6, 1.5, sg(op.q3_yoy_growth, 0), "Q3-2026 revenue growth year on year", C.accent5, "growth");
}

// 3. Valuation vs peers
pres.addSection({ title: "Valuation" });
{
  const s = content(`At $83, EV was ${mx(v.ev_ltm_revenue)} LTM revenue: ${pc(R.premium.ev_ltm_revenue, 0)} above the peer median of ${mx(ps.ev_ltm_revenue.median)}`,
    "Peers: Alphabet (named in S-1 p.244), Microsoft, Meta; Nasdaq close 10-Nov-2026 (range date); 10-Q covers and XBRL to 30-Sep-2026. Anthropic EV = fully diluted market cap less $244.6bn pro forma cash.", "Valuation");
  const peersOrd = ["MSFT", "GOOGL", "META"], nm = { MSFT: "Microsoft", GOOGL: "Alphabet", META: "Meta" };
  s.addChart(pres.charts.BAR, [{ name: "EV / LTM revenue", labels: ["Anthropic @ $83", "Anthropic, run-rate"].concat(peersOrd.map((k) => nm[k])),
    values: [v.ev_ltm_revenue, v.ev_run_rate_revenue].concat(peersOrd.map((k) => R.peers[k].ev_ltm_revenue)) }], {
    x: 0.6, y: 1.4, w: 6.4, h: 3.6, barDir: "bar", ...quiet(), title: "EV / revenue (Anthropic run-rate = Q3-26 × 4)",
    chartColors: [H.accent1, H.accent4, H.accent2, H.accent2, H.accent2], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"x"',
    valAxisHidden: true, valGridLine: { style: "none" }, showLegend: false, catAxisOrientation: "maxMin" });
  table(s, [["At each price", "Range low", "Range high", "IPO", "Listing close"],
    ["Price", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => usd(vc[k].price))],
    ["Market cap, basic", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => tn(vc[k].market_cap_basic))],
    ["Market cap, fully diluted", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => tn(vc[k].market_cap_fd))],
    ["EV", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => tn(vc[k].ev))],
    ["EV / LTM revenue", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => mx(vc[k].ev_ltm_revenue))],
    ["EV / run-rate revenue", ...["range_low", "range_high", "ipo_price", "listing_close"].map((k) => mx(vc[k].ev_run_rate_revenue))],
  ], { x: 7.3, y: 1.45, w: 5.45, colW: [1.85, 0.9, 0.9, 0.9, 0.9], rowH: 0.42, fontSize: 11 });
  table(s, [["Peers (10-Nov-2026)", "Market cap", "EV / LTM rev.", "EV / LTM op. inc.", "P/E", "Op. margin"],
    ...peersOrd.map((k) => [nm[k], tn(R.peers[k].market_cap), mx(R.peers[k].ev_ltm_revenue), mx(R.peers[k].ev_ltm_operating_income), mx(R.peers[k].pe), pc(R.peers[k].operating_margin, 0)]),
    ["Median", "", mx(ps.ev_ltm_revenue.median), mx(ps.ev_ltm_operating_income.median), mx(ps.pe.median), pc(ps.operating_margin.median, 0)],
  ], { x: 0.6, y: 5.15, w: 12.15, colW: [2.6, 1.9, 1.9, 1.95, 1.9, 1.9], rowH: 0.3, fontSize: 10 });
}

// 3b. What the numbers show (computed facts, no view)
{
  const a = R.analytics, S = a.sensitivity;
  const s = content(`At $83, peer multiples would need ${bn(a.implied_revenue_at_peer_median, 0)} of revenue: ${a.implied_revenue_x_run_rate.toFixed(1)}x Q3's run-rate`,
    "Computed from the inputs on slides 2-3: EV at $83 ÷ peer-median EV/LTM revenue (7.2x). Sensitivity varies only the share count and the treatment of Amazon's $109.7bn notes; cash is $244.6bn throughout.", "Valuation");
  stat(s, 0.6, 1.45, 2.85, 1.55, bn(a.implied_revenue_at_peer_median, 0), `LTM revenue needed at peer multiples (LTM today ${bn(op.ltm_revenue)})`, C.accent1, "implied");
  stat(s, 3.65, 1.45, 2.85, 1.55, `${mx(a.sensitivity_low)}–${mx(a.sensitivity_high)}`, "EV / LTM revenue across share-count definitions", C.accent3, "range");
  stat(s, 6.7, 1.45, 2.85, 1.55, `+${(a.anthropic_growth_9m * 100).toLocaleString("en-US", { maximumFractionDigits: 0 })}%`, `9M revenue growth vs ${pc(a.peer_growth_median, 0)} peer median LTM`, C.accent5, "growth");
  stat(s, 9.75, 1.45, 2.95, 1.55, `${a.money_left_latest < 0 ? "−" : ""}${bn(Math.abs(a.money_left_latest), 1)}`, `Money left on the table at the 25-Nov close (day one: ${bn(a.money_left_day_one)})`, C.accent6, "molt");
  const order = ["basic_ex_sub_notes_debt", "basic_notes_debt", "fd_ex_sub", "fd"];
  table(s, [["Definition at $83", "Shares", "EV", "EV / LTM revenue", "x peer median"],
    ...order.map((k) => [S[k].label, `${(S[k].shares / 1e9).toFixed(2)}bn`, tn(S[k].ev), mx(S[k].ev_ltm_revenue), mx(S[k].x_peer_median)])],
    { x: 0.6, y: 3.3, w: 7.6, colW: [3.6, 1.0, 1.0, 1.0, 1.0], rowH: 0.42, fontSize: 11 });
  bullets(s, [
    `Even the narrowest count, which strips out ${(a.subsidiary_held_class_n / 1e6).toFixed(0)}m subsidiary-held Class N shares and keeps the notes as debt, gives ${mx(a.sensitivity_low)}: ${mx(S.basic_ex_sub_notes_debt.x_peer_median)} the peer median.`,
    `On Q3 run-rate revenue the multiple is ${mx(v.ev_run_rate_revenue)}, still ${a.run_rate_multiple_x_peer_median.toFixed(1)}x the peers' LTM multiple.`,
    "The day-one gain had fully reversed within a week: on the 25-Nov close, IPO buyers were slightly below the offer price.",
  ], 8.5, 3.3, 4.25, 3.4, 13);
}

// 4. Proceeds & dilution
pres.addSection({ title: "Proceeds" });
{
  const s = content(`${bn(pd.net_proceeds_reported, 0)} of net proceeds lifts cash to ${bn(pd.cash_after, 0)}; new shares dilute holders by ${pc(pd.dilution)}`,
    "Source: 424B4 pp.20-21, 122, 129, 131-133, 135, 330, 337; 8-K 25-Nov-2026. Convertible notes of $109.7bn (all Amazon) convert to 1.55bn Class N after the IPO, counted as shares, not debt.", "Proceeds");
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Gross raise", labels: ["Primary IPO (incl. greenshoe)", "Concurrent private placement", "Secondary (selling stockholders)"],
    values: [pd.gross_primary_ipo, pd.gross_private_placement, pd.gross_secondary].map((x) => Math.round(x * 10) / 10) }], {
    x: 0.6, y: 1.4, w: 5.6, h: 4.9, ...chartText, holeSize: 55, chartColors: [H.accent1, H.accent3, H.accent2],
    showTitle: true, title: `Gross raise ${bn(pd.gross_total)} (USD bn)`, titleFontSize: 13, titleColor: H.dk2,
    showValue: true, dataLabelColor: H.lt1, dataLabelFontSize: 11, dataLabelFormatCode: "#,##0.0", showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: H.dk1 });
  stat(s, 6.6, 1.4, 3.0, 1.45, pc(pd.dilution), `Dilution: ${(pd.new_shares / 1e9).toFixed(2)}bn new shares / post-IPO shares`, C.accent1, "dil");
  stat(s, 9.75, 1.4, 3.0, 1.45, pc(pd.float_pct), "Public float: IPO shares / all shares", C.accent3, "float");
  stat(s, 6.6, 3.05, 3.0, 1.45, `$${t.dilution_per_share_new_investors.toFixed(2)}`, `NTBV dilution per share to new investors (NTBV $${t.ntbv_per_share_pro_forma_as_adjusted.toFixed(2)})`, C.accent6, "ntbv");
  stat(s, 9.75, 3.05, 3.0, 1.45, bn(pd.fees_and_expenses, 2), `Company fees and expenses (${pc(pd.underwriting_fee_pct, 2)} underwriting spread)`, C.accent2, "fees");
  bullets(s, [
    `Use of proceeds is general corporate purposes, including compute and infrastructure, after ${bn(pd.rsu_tax)} of RSU tax withholding; no specific allocation is given.`,
    `Only ${pc(pd.secondary_share_of_ipo)} of IPO shares were secondary: the deal is almost entirely new money.`,
    `The private placement adds ${pc(pd.pp_share_of_post)} of post-IPO shares, non-voting and not under the underwriters' lock-up.`,
  ], 6.6, 4.7, 6.15, 1.95, 13);
}

// 5. Demand
pres.addSection({ title: "Demand" });
{
  const s = content(`Demand signals: priced ${pc(dm.price_vs_range_top)} above the range, upsized, greenshoe exercised; day one left ${bn(dm.money_left_on_table_ipo)} on the table`,
    "Source: S-1/A No. 2 cover; pricing FWP; 8-K Item 8.01; 424B4 cover; Nasdaq close 19-Nov-2026. US IPOs publish no subscription by investor category.", "Demand");
  s.addChart(pres.charts.BAR, [{ name: "Price", labels: ["Range low", "Range high", "IPO price", "Day-one open", "Day-one close", "Latest (25-Nov)"],
    values: [t.price_range_low, t.price_range_high, t.final_issue_price, dm.listing_open, dm.listing_close, R.terms.final_issue_price * (1 + am["Latest (+6 days)"].ANT)] }], {
    x: 0.6, y: 1.4, w: 6.6, h: 5.2, barDir: "col", ...quiet(), title: "ANT price points (USD per share)",
    chartColors: [H.accent2, H.accent2, H.accent1, H.accent4, H.accent3, H.accent3], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '"$"0.00',
    valAxisHidden: true, valGridLine: { style: "none" }, showLegend: false });
  stat(s, 7.6, 1.4, 2.5, 1.4, sg(dm.primary_upsize), "Primary shares upsized at pricing", C.accent3, "upsize");
  stat(s, 10.25, 1.4, 2.5, 1.4, pc(dm.greenshoe_pct_of_base, 0), "Greenshoe, exercised in full", C.accent3, "shoe");
  stat(s, 7.6, 3.0, 2.5, 1.4, sg(dm.listing_gain_pct), `Listing-day close $${dm.listing_close.toFixed(2)}`, C.accent1, "pop");
  stat(s, 10.25, 3.0, 2.5, 1.4, bn(dm.money_left_on_table_ipo), "Money left on table (gain × IPO shares)", C.accent6, "molt");
  bullets(s, [
    `${bn(dm.money_left_primary)} of that fell on Anthropic's primary shares and ${bn(dm.money_left_secondary, 2)} on sellers.`,
    `Private placement buyers paid the same $83: a ${bn(dm.private_placement_gain)} paper gain on day one.`,
    "Directors and affiliates indicated interest in up to $305m at the IPO price (non-binding).",
  ], 7.6, 4.6, 5.15, 2.0, 13);
}

// 6. Aftermarket
pres.addSection({ title: "Aftermarket" });
{
  const pts = ["Listing day", "Latest (+6 days)"];
  const L = am["Latest (+6 days)"];
  const s = content(`After a ${sg(am["Listing day"].ANT)} debut, ANT closed 25-Nov at ${sg(L.ANT)} vs IPO; Nasdaq-100 is ${sg(L.NDX)} since pricing`,
    "Source: Nasdaq end-of-day closes. Base: IPO price $83 and index closes on 18-Nov-2026 (pricing date). +30, +90 and +180 days have not elapsed.", "Aftermarket");
  s.addChart(pres.charts.BAR, [
    { name: "ANT", labels: ["Listing day (19-Nov)", "25-Nov (+6 days)"], values: pts.map((p) => am[p].ANT) },
    { name: "Nasdaq Composite", labels: ["Listing day (19-Nov)", "25-Nov (+6 days)"], values: pts.map((p) => am[p].COMP) },
    { name: "Nasdaq-100", labels: ["Listing day (19-Nov)", "25-Nov (+6 days)"], values: pts.map((p) => am[p].NDX) },
  ], { x: 0.6, y: 1.4, w: 7.6, h: 5.2, barDir: "col", barGrouping: "clustered", ...quiet(), title: "Return from IPO pricing",
    chartColors: [H.accent1, H.accent3, H.accent2], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0%", dataLabelFontSize: 10,
    valAxisLabelFormatCode: "0%", showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: H.dk1 });
  table(s, [["Checkpoint", "ANT", "vs COMP", "vs NDX"],
    ...pts.map((p) => [p, sg(am[p].ANT), sg(am[p].excess_vs_COMP), sg(am[p].excess_vs_NDX)]),
    ["+30 days", "not elapsed", "–", "–"], ["+90 days", "not elapsed", "–", "–"], ["+180 days", "not elapsed", "–", "–"],
  ], { x: 8.5, y: 1.5, w: 4.25, colW: [1.45, 1.0, 0.9, 0.9], rowH: 0.45, fontSize: 11 });
  bullets(s, [`ANT opened at $${dm.listing_open.toFixed(2)} (${sg(dm.listing_open_gain_pct)} on the IPO price) and had given all of it back by 25-Nov.`,
    "Both indices fell over the same period, so ANT still outperformed them from pricing."], 8.5, 4.6, 4.25, 2.0, 12);
}

// 7. Notes
pres.addSection({ title: "Notes" });
{
  const s = content("Method, limitations and what is left for you",
    "Full source register: data/*.csv (URL, page and date for every figure). Workbook: output/Anthropic_IPO_Case.xlsx; checks on the Checks sheet.", "Notes");
  [["Method", ["Primary sources only: S-1/A, pricing FWP, 424B4, 8-K, peers' 10-Qs and Nasdaq closes.", "Peer prices on 10-Nov-2026, the day the range was set.",
               "EV counts the remaining Amazon notes as 1.55bn shares, not debt.", "Fully diluted adds unvested RSUs and options (treasury method)."]],
   ["Limitations", ["Only Alphabet is a listed competitor named in the S-1; Microsoft and Meta are my selection. Google and Microsoft also bought in the private placement.",
                    "Peers are mature, profitable and growing far slower: multiples compare very different businesses.",
                    "Alphabet's LTM net income includes large non-operating gains, which lowers its P/E.", "No subscription data exists for US IPOs."]],
   ["Left for you", ["Your pricing view: this build is facts only.", "+30-day (21-Dec-2026), +90 and +180-day closes once they occur.",
                     "Any peer you would add or remove."]]].forEach(([hd, items], i) => {
    const x = 0.6 + i * 4.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.6, w: 3.85, h: 4.6, fill: { color: C.background2 }, line: { type: "none" }, rectRadius: 0.08 });
    s.addText(hd, { x: x + 0.25, y: 1.8, w: 3.4, h: 0.5, fontSize: 18, bold: true, color: C.accent1, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
    bullets(s, items, x + 0.25, 2.4, 3.4, 3.7, 13);
  });
}

(async () => { await pres.writeFile({ fileName: OUT }); await applyTheme(OUT, THEME); console.log("wrote " + OUT); })();
