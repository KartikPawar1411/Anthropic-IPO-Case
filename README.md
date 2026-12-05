# Anthropic IPO | ECM case study

[![tests](https://github.com/KartikPawar1411/Anthropic-IPO-Case/actions/workflows/tests.yml/badge.svg)](https://github.com/KartikPawar1411/Anthropic-IPO-Case/actions/workflows/tests.yml)
![sources](https://img.shields.io/badge/sourced_figures-148_from_20_SEC%2FNasdaq_documents-0A2540)
![view](https://img.shields.io/badge/analyst_view-%2483_was_about_right-1F5AA6)

**How Anthropic's $93.5bn IPO (Nasdaq: ANT, first trade 19 November 2026), raised alongside a $26.0bn concurrent private placement for $119.5bn in total, was priced, sized and received, reconstructed from SEC filings and Nasdaq data, with my own view of where it should have priced.**

**Result.** Anthropic launched at **$70–78**, upsized the primary offering by 19% and priced at **$83**. At that price:
- Enterprise value was **$1.22tn**, or **34.7x LTM revenue**, against a **7.2x** median for its listed peers.
- At the peer median multiple, the price implies **$170bn of revenue**. That is 2.5x Anthropic's Q3-2026 run-rate.

The stock opened at $111.50, closed day one at $97.17 (+17.1%), and was back at $82.79 a week later.

[![Tearsheet](docs/img/tearsheet.png)](output/Anthropic_IPO_Tearsheet.pdf)
<sub>One-page deal tearsheet. Click it for the PDF.</sub>

| Open | What it is |
|---|---|
| [**Tearsheet**](output/Anthropic_IPO_Tearsheet.pdf) | One page: terms, timeline, valuation, peers, findings, price path, aftermarket |
| [**Deck**](output/Anthropic_IPO_Case.pptx) | 8 slides: transaction, valuation vs peers, what the numbers show, proceeds, demand, aftermarket, method |
| [**Workbook**](output/Anthropic_IPO_Case.xlsx) | Eight sheets with every output a live formula; 12 integrity checks on the Checks sheet |
| [**Write-up**](docs/ipo_case.md) | Method, definitions, peer selection, limitations, five interview questions with answers |
| [**Source register**](docs/sources.md) | Every primary document and the figures it supports; generated from the data |
| [**Presentation design**](design/) | A 10-slide web deck, a deal one-pager and a dashboard concept, all read from output/results.json; facts only |

## The deal in 30 seconds

| | |
|---|---:|
| Price range → IPO price | $70–78 → **$83.00** (+6.4% vs top) |
| Class A sold | 956.4m primary + 147.0m greenshoe (exercised in full) + 23.6m secondary |
| Concurrent private placement | **$26.0bn** at $83: Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC |
| IPO gross proceeds / concurrent placement | **$93.5bn** / $26.0bn |
| Gross raise / net to company | **$119.5bn** / ≈$117.0bn (98% primary) |
| Underwriting spread | 0.68%, on base shares only |
| Market cap at $83: basic / fully diluted | $1.11tn / **$1.47tn** |
| EV / LTM revenue (EV / Q3 run-rate) | **34.7x** (18.1x) |
| Day one: open / close | $111.50 / $97.17 (+17.1%) |
| Money left on the table: day one → 25-Nov | $16.0bn → **−$0.2bn** |
| Dilution from new shares / IPO float | 10.6% / 8.4% |

## What the numbers show

These follow mechanically from the filings. None of them is a view on the right price.

1. **The price only works at peer multiples with $170bn of revenue.** That is 4.8x Anthropic's $35.3bn LTM revenue and 2.5x its $67.8bn Q3 run-rate.
2. **The headline multiple swings with definitions.** EV/LTM revenue runs from **25.6x to 34.7x** depending only on two choices:
   - whether the 847m Class N shares held by an Anthropic subsidiary are counted;
   - whether Amazon's $109.7bn of convertible notes is treated as debt or as the 1.55bn shares it converts into.

   Even the narrowest definition is 3.6x the peer median.
3. **The growth gap is two orders of magnitude.** Anthropic's revenue for the first nine months of 2026 grew **1,206%**. The peers' median growth over the last 12 months was **22%**.
4. **The day-one pop reversed within a week.** The $16.0bn "left on the table" at the first close had become −$0.2bn by 25 November.

![What the numbers show](docs/img/what-the-numbers-show.png)

<details>
<summary><b>Valuation vs peers, demand signals and aftermarket</b></summary>

![Valuation vs peers](docs/img/valuation-vs-peers.png)
![Demand](docs/img/demand.png)
![Aftermarket](docs/img/aftermarket.png)

</details>

## Analyst view: how I would have priced it

> **This is my judgement, not reported fact.** Reasoning and figures are in the [write-up](docs/ipo_case.md#how-i-would-have-priced-it-analyst-view).

- **$83 was about right.** I would have marketed a higher range, about $76–84, and still priced at $83, not above it.
- **For going higher:** priced 6.4% above the range, 19.3% primary upsize, full greenshoe, $26.0bn strategic placement at the same price, and a +17.1% first day.
- **Against:** at $83 the stock already needs revenue of 2.5x its Q3 run-rate to reach peer multiples. It was back at $82.79 within a week. At $90, IPO buyers would have been about $8.1bn down after one week, for about $7.7bn of extra primary proceeds. An 8.4% float and founder/trust control argue for a discount.
- **The test:** the +30-day close on 21 December 2026.

## Built to be checked

- **Primary sources only:** 148 figures from 20 documents, namely the S-1/A filings, the pricing FWP, the 424B4, the 8-K, the peers' 10-Qs and SEC XBRL data, and Nasdaq closes. Every row in `data/*.csv` carries its URL, page and date. Anything that can't be verified stays blank, with a flag saying why.
- **No hard-coded outputs:** every number in the workbook is a formula on the sourced inputs. The tests confirm that the Excel results match an independent Python calculation to 1e-9, cell by cell.
- **16 tests on every push** (GitHub Actions). They check that:
  - every row is sourced, and the sources are SEC or Nasdaq only;
  - share counts reconcile to the prospectus;
  - proceeds reconcile to the 8-K ($119.5bn);
  - LTM revenue equals the sum of the four quarters;
  - the multiples and analytics recompute;
  - the tearsheet is one page.

  CI also rebuilds the results file and the source register and fails if either drifts from what is committed.
- **Consistent definitions.** Fully diluted shares count the Amazon notes as the shares they become, plus unvested RSUs and options (treasury method). Net cash is the pro forma $244.6bn. Peers are priced at Nasdaq closes on 10 November 2026, the day the price range was set. Details are in the [write-up](docs/ipo_case.md#method).

## Scope

- **Facts plus one labelled view.** Everything except the analyst view is a reconstruction from filings. The view lives in the [write-up](docs/ipo_case.md#how-i-would-have-priced-it-analyst-view); the deck, tearsheet and workbook remain facts-only.
- **Peers.** Alphabet is the only listed competitor the S-1 names. Microsoft and Meta are a stated selection, and two of the three peers bought in the private placement.
- **Still to come.** The +30-day (21 December 2026), +90-day and +180-day aftermarket checkpoints have not happened yet and are flagged as blank.
- **Sources.** Every figure comes from SEC filings and Nasdaq data.

## Presentation design

`design/` adds a presentation layer in the same navy and blue palette as the deck, tearsheet and workbook.
`python design/build_design.py` regenerates all of it from `output/results.json` and `data/financials.csv`:

- `design/slides/project/`: a 10-slide web deck (one HTML file per slide plus a shared `deck.css`)
- `design/canvas/project/`: a deal one-pager (`Main.dc.html`) and a dashboard concept for the case (`Dashboard.dc.html`)

Like the deck and tearsheet, it reports facts only; the analyst view stays in the write-up.

| One-pager | Deck |
|---|---|
| ![Deal one-pager](design/preview/one_pager.png) | ![Deck slides](design/preview/deck_slides_1.png) |

## Rebuild

```powershell
pip install -r requirements.txt
npm install
powershell -ExecutionPolicy Bypass -File build.ps1
```

`build.ps1` runs the whole pipeline:

1. Compute the results from the CSVs (`src/ipo_case.py`).
2. Build the workbook and recalculate it in desktop Excel.
3. Build the deck (`pptxgenjs`), the tearsheet (`reportlab`) and the web design layer (`design/build_design.py`).
4. Regenerate the source register.
5. Export the README images.
6. Run the tests.

The Excel recalculation and the image export need Excel and PowerPoint on Windows. Everything else runs anywhere, and CI runs it on Linux.

```
data/        ipo_terms, financials, peers, demand, post_listing (.csv): the sourced inputs
src/         ipo_case.py: valuation, peers, proceeds, demand, aftermarket, analytics
tests/       test_ipo_case.py
docs/        ipo_case.md (write-up), sources.md (register), img/ (README images)
scripts/     apply_theme.js, make_sources.py, export_images.ps1
output/      workbook, deck, tearsheet, results.json, cell_map.json
design/      build_design.py, slides/ (web deck), canvas/ (one-pager, dashboard concept), preview/
```
