# Anthropic IPO | ECM case study (facts only)

**A sourced reconstruction of how Anthropic, PBC's IPO (Nasdaq: ANT, first trade 19 November 2026) was priced, sized and received.** It is built only from SEC filings (S-1/A, pricing FWP, 424B4 and 8-K, plus the peers' 10-Qs) and Nasdaq data.

**What happened.** Anthropic launched at $70–78, upsized the primary offering by 19% and priced at **$83**. It raised **$119.5bn**, including a $26.0bn private placement to seven strategic investors. At $83, EV was **34.7x LTM revenue**, against **7.2x** for the peer median (Alphabet, Microsoft, Meta). The stock closed day one at $97.17 (+17.1%) and was at $82.79 on 25 November.

**What the numbers show.**
- At peer-median multiples, the $83 price implies **$170bn of revenue**, 2.5x Anthropic's Q3 run-rate.
- The headline multiple swings from **25.6x to 34.7x** depending only on share-count and note definitions. Even the low end is 3.6x the peer median.
- The $16.0bn left on the table on day one had **reversed to −$0.2bn** by day six.

> **Facts only:** the pricing view is left for you to write. **Disclosure:** produced with Claude, a model built by Anthropic.

| Open | What it is |
|---|---|
| [Deck](output/Anthropic_IPO_Case.pptx) | 8 slides: transaction, valuation vs peers, what the numbers show, proceeds and dilution, demand, aftermarket, method and limitations |
| [Workbook](output/Anthropic_IPO_Case.xlsx) | Terms, Financials, Peers, Valuation, Proceeds & Dilution, Demand, Aftermarket, Checks; every output is a live formula |
| [Case write-up](docs/ipo_case.md) | Method, peer selection, limitations, needs-manual-entry list, five interview questions |
| [Data](data/) | One CSV per topic, with source URL, page and date on every row |

## Headline numbers

| | |
|---|---:|
| Price range → IPO price | $70–78 → $83.00 |
| Shares sold in the IPO: primary + greenshoe + secondary | 956.4m + 147.0m + 23.6m |
| Concurrent private placement | $26.0bn (313.3m Class N) |
| Gross raise / net proceeds | $119.5bn / ≈$117.0bn |
| Market cap at $83: basic / fully diluted | $1.11tn / $1.47tn |
| EV / LTM revenue (peer median) | 34.7x (7.2x) |
| Listing-day close / gain | $97.17 / +17.1% |
| Money left on the table (IPO shares) | $16.0bn |
| Return to 25 Nov (Nasdaq Composite / Nasdaq-100) | −0.3% (−3.5% / −3.9%) |

## Rebuild

```bash
pip install -r requirements.txt
npm install
python src/ipo_case.py
python build_workbook.py
powershell -ExecutionPolicy Bypass -File recalc.ps1
python -m pytest -q
node build_deck.js
```

`recalc.ps1` needs desktop Excel; it recalculates the workbook so the formula results are cached. The 15 tests check that every row is sourced, that the multiples and proceeds recompute, that share counts reconcile, and that Excel matches Python.
