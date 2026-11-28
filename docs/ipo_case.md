# Anthropic IPO: how it was priced, sized and received

**Anthropic, PBC** priced its initial public offering on 18 November 2026. Its Class A shares began trading on the Nasdaq Global Select Market as **ANT** on 19 November 2026.

| | |
|---|---|
| Price range at launch (10 Nov) | $70–78 |
| IPO price | **$83.00**, 6.4% above the top of the range |
| Shares sold in the IPO | 1.127bn, including the full greenshoe |
| Concurrent private placement | $26.0bn of non-voting Class N stock |
| Total gross raise | $119.5bn |
| Listing-day close | $97.17 (+17.1%) |
| Close on 25 Nov | $82.79 (−0.3% vs IPO price) |

> **A reconstruction plus one labelled view.** Every reported figure is sourced row by row in `data/*.csv`, with URL, page and date. The only judgement is in [How I would have priced it](#how-i-would-have-priced-it-analyst-view), and it is labelled as such.
>
> **Disclosure:** this analysis, including the draft of the analyst view, was produced with Claude, a model built by Anthropic.

USD unless stated. Outputs are in USD billion.

## Method

**Sources.** Only primary documents were used:

| Document | Date | Used for |
|---|---|---|
| [S-1/A No. 2](https://www.sec.gov/Archives/edgar/data/2130357/000162828026072484/anthropicpbc-sx1ax2.htm) | 10 Nov 2026 | Price range and launch deal size (cover) |
| [Pricing free writing prospectus](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074937/anthropicpbc-fwppricing.htm) | 18 Nov 2026 | Price, final share counts, private placement, underwriting syndicate |
| [Final prospectus (424B4)](https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm) | 18 Nov 2026 | The offering (pp.20–21), summary and quarterly financials (pp.28, 31, 165), use of proceeds (p.129), capitalization (pp.131–133), dilution (p.135), competition (p.244), underwriting (pp.329–337) |
| [8-K](https://www.sec.gov/Archives/edgar/data/2130357/000162828026075973/ant-20261119.htm) | 25 Nov 2026 | Closing, full greenshoe exercise, gross proceeds |
| Peers' 10-Q filings and SEC XBRL company facts | Oct 2026 | Peer LTM financials, balance sheets, share counts |
| Nasdaq historical data | Nov 2026 | ANT, peer and index closes |

**Definitions.**

- **Basic shares:** 13.37bn, counting all classes after the IPO, the private placement and the greenshoe, as the prospectus does (p.21). This count includes 846.8m Class N shares held by a wholly owned subsidiary.
- **Fully diluted shares:** basic, plus 1.55bn Class N issuable on Amazon's remaining notes, plus 1.07bn unvested RSUs, plus 1.77bn options under the treasury method (weighted-average strike $2.91).
- **Net cash:** $244.6bn of pro forma as-adjusted cash and investments at 30 September 2026, with the greenshoe. The credit facility is undrawn. The $109.7bn of convertible notes is treated as shares, not debt.
- **Enterprise value (EV):** fully diluted market cap less net cash.
- **LTM revenue:** Q4-2025 to Q3-2026, $35.3bn. **Run-rate revenue:** Q3-2026 × 4, $67.8bn.
- **Peers:** EV is market cap plus debt, less cash and marketable securities, excluding leases. LTM periods end 30 September 2026. Prices are Nasdaq closes on 10 November 2026, the day the price range was set.

## Key results

| | |
|---|---|
| Market cap at $83: basic / fully diluted | $1.11tn / $1.47tn |
| EV at $83 | $1.22tn |
| EV / LTM revenue | 34.7x vs a peer median of 7.2x |
| EV / run-rate revenue | 18.1x |
| Fully diluted market cap at the range ($70–78) | $1.24–1.38tn |
| Fully diluted market cap at the listing-day close | $1.72tn |
| Revenue growth | Q3-2026 +1,127% y/y; FY2025 +1,088% |
| LTM GAAP operating income | −$4.1bn |
| LTM adjusted operating income | +$2.4bn |
| Gross raise | $119.5bn: $91.6bn primary IPO, $26.0bn private placement, $2.0bn secondary |
| Net proceeds | ≈$117.0bn, of which $4.3bn for RSU tax withholding; the rest for general corporate purposes, including compute |
| Underwriting spread | 0.68% of price, with no spread on the greenshoe or the placement |
| Dilution from new shares | 10.6% of post-IPO shares |
| Public float | 8.4% |
| Money left on the table | $16.0bn (IPO shares × $14.17 day-one gain), plus a $4.4bn paper gain on placement shares |

## What the numbers show (computed facts, no view)

These follow mechanically from the inputs. None is a judgement on whether $83 was the right price.

- **The price only works at peer multiples with $170bn of revenue.** EV at $83 ($1.22tn) divided by the peer-median EV/LTM revenue (7.2x) gives $170bn. That is 4.8x Anthropic's LTM revenue ($35.3bn) and 2.5x its Q3-2026 run-rate ($67.8bn).
- **The headline multiple depends heavily on definitions.** EV/LTM revenue ranges from **25.6x to 34.7x** depending on two choices:
  - whether the 846.8m subsidiary-held Class N shares are counted;
  - whether Amazon's $109.7bn of notes is treated as debt or as the 1.55bn shares it converts into.

  Even the narrowest definition is 3.6x the peer median.

  | Definition at $83 | Shares | EV | EV / LTM revenue | x peer median |
  |---|---:|---:|---:|---:|
  | Basic ex subsidiary-held Class N; notes as debt | 12.52bn | $0.90tn | 25.6x | 3.6x |
  | Basic (prospectus count); notes as debt | 13.37bn | $0.97tn | 27.6x | 3.8x |
  | Fully diluted ex subsidiary-held Class N; notes as shares | 16.85bn | $1.15tn | 32.7x | 4.5x |
  | Fully diluted; notes as shares (base case) | 17.70bn | $1.22tn | 34.7x | 4.8x |

- **The growth gap is two orders of magnitude.** Anthropic's 9M-2026 revenue grew 1,206% year on year. The peers' median LTM revenue growth was 22% (Alphabet 22%, Microsoft 18%, Meta 28%).
- **The day-one "money left on the table" reversed within a week.** It was $16.0bn at the listing-day close. At the 25-Nov close of $82.79 it was −$0.24bn: IPO buyers were slightly under water.

## Peer selection

The S-1's Competition section (p.244) names two frontier-model developers:

- **OpenAI:** private, so it has no market price.
- **Google:** listed as **Alphabet**, and the only named listed competitor.

The S-1 also describes, without naming them, "large, well-capitalized technology companies investing to reach the frontier." To get three peers I added **Microsoft** and **Meta**, both of which build frontier or open-weight models. That choice is mine, not the prospectus's. Review it, and replace them if you prefer another set.

Two caveats on the set:

- **Two of the three peers are also investors.** Google and Microsoft bought in the concurrent private placement.
- **The peers are a different kind of business.** They are mature and profitable, with LTM operating margins of 33–47%. Anthropic is barely past break-even on an adjusted basis and is growing more than 10x year on year. EV/Revenue is the only multiple that works for both, and even that compares very different businesses.

## How I would have priced it (analyst view)

> **This is my judgement, not reported fact.** Every figure comes from `output/results.json` or from `valuation(price)` in `src/ipo_case.py`. Values at $86 and $90 use the same function but are not in the workbook, which stays facts-only.

**View: $83 was about right. I would have marketed a higher range, about $76–84, and still priced at $83, not above it.**

**For pricing higher**
- Every disclosed demand lever pointed up: $83 was 6.4% above the top of the $70–78 range, primary shares were upsized 19.3%, the greenshoe was exercised in full, and seven strategic buyers took $26.0bn in the concurrent placement at the IPO price.
- The stock opened at $111.50 and closed day one at $97.17 (+17.1%), leaving $16.0bn "on the table" on the day-one measure.

**Against pricing higher**
- **The valuation is already stretched.** At $83, EV is 18.1x Q3-2026 run-rate revenue. To trade at the 7.2x peer-median EV/LTM revenue, revenue must reach $170bn, 2.5x the current run-rate. At $90 the hurdle rises to $187bn, or 2.76x (19.9x run-rate).
- **The market cleared near $83.** The 25-Nov close was $82.79, 0.3% below the IPO price, so the $16.0bn day-one gap had become −$0.24bn within a week. Pricing at $90 would have raised about $7.7bn more of primary money but left IPO buyers about $8.1bn down after one week. That is a poor trade for an issuer that wants a stable aftermarket.
- **The day-one pop overstates underpricing.** Only 8.4% of shares are in the float, so early trading reflected scarcity as much as value. Public Class A holders also have limited control: Class F carries 50.1% of the votes and Class T elects a majority of the board. Both argue for a discount, not a premium.

**Why a higher range, then?** The range was too low for the demand the filings disclose: the deal priced above it and was upsized. A $76–84 range would have priced inside the range at $83 and still met that demand.

**What would change my mind.** If the +30-day close (21 Dec 2026) is well above $83, the deal was priced too low. If it is below, $83 was a full price.

## Limitations

- **Peer comparability.** The selected peers grow far more slowly and are highly profitable. Alphabet's LTM net income includes large non-operating gains, which depresses its P/E.
- **No subscription data.** US IPOs do not publish book demand by investor category. The demand section instead uses what the filings disclose: price against the range, the upsizing, the greenshoe, the private placement and insiders' indications of interest.
- **Share-count choices change the multiples.** The basic count follows the prospectus, which includes the subsidiary-held Class N shares. Excluding them would cut basic shares by 6.3%. Fully diluted adds about 4.3bn shares to the 13.4bn basic count.
- **Short aftermarket.** Only listing day and the close six days later are available. The +30-day checkpoint (21 Dec 2026), +90 days and +180 days have not happened yet.
- **Timing mismatch.** Anthropic's balance sheet is pro forma at 30 September 2026. Prices are from November.

## Needs manual entry

| Item | Where to get it |
|---|---|
| +30-day close (21 Dec 2026), +90-day and +180-day closes for ANT, COMP and NDX | Nasdaq historical data, once the dates pass |
| Subscription by investor category | Not published for US IPOs, so it can't be filled in |

## Five questions an interviewer would ask

**1. Why does the deal look so large, and how much of it went to selling holders?**

Of the $119.5bn gross raise, only $2.0bn (1.6%) was secondary. The rest was new money:

- $91.6bn of primary IPO shares, including a 147m-share greenshoe that was all primary.
- A $26.0bn private placement to seven strategic buyers (Google, NVIDIA, AMD, Broadcom, Micron, Microsoft, TSMC) at the IPO price.

This was a capital raise much more than an exit.

**2. What do the demand signals in the filings tell you?**

- Price: $83, 6.4% above the top of the $70–78 range.
- Size: primary shares were upsized 19.3%, from 801.4m to 956.4m.
- Greenshoe: exercised in full.
- Insiders: directors and affiliates indicated interest in up to $305m.

There are no published subscription multiples, but every disclosed lever was pulled toward a bigger, higher-priced deal.

**3. What is "money left on the table" here, and is it the right measure?**

The listing-day close was $14.17 above the IPO price. Across 1.127bn IPO shares, that is $16.0bn. Placement buyers made a further $4.4bn on paper.

By 25 November the stock was at $82.79, slightly below the $83 IPO price. On a one-week view, no money was left on the table. The day-one figure measures demand from the first trade, not the price the stock settled at.

**4. Why is EV so different from market cap, and why are the convertible notes not in net debt?**

Two adjustments move in opposite directions:

- **Shares go up.** About 4.3bn extra fully diluted shares (Amazon note conversion, RSUs, options) lift market cap from $1.11tn to $1.47tn.
- **Cash comes off.** $244.6bn of pro forma cash brings EV down to $1.22tn.

The $109.7bn of notes held by Amazon converts automatically into 1.55bn Class N shares (p.122). Counting it as debt as well would double-count it.

**5. What makes the governance unusual, and why does it matter for valuation?**

- Anthropic is a public benefit corporation.
- Class F stock, held by the Founder LLC, carries 50.1% of the votes.
- Class T stock, held by the Long-Term Benefit Trust, elects a majority of the board.
- Public Class A holders own the economics but do not control the company.
- The 7.7bn Class A shares sit alongside 5.6bn non-voting Class N shares.

That structure, together with an 8.4% float, is part of what an investor is pricing.
