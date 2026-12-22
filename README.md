# Tenant spread: what data-centre bonds really pay you for

AI data centres are being built with bonds that rely on one tenant each. This project prices 23 of them, about $107bn, across Nvidia, Microsoft, Google, Amazon, Meta, Oracle and CoreWeave.

## The answer: lateness, more than the tenant

Three numbers explain 76% of the differences between 17 of these bonds on 21 December 2026:

**spread = 159bp + 0.28 × the tenant's own spread + 267bp for each year until the building is finished**

| Number | Value | 90% range |
|---|---|---|
| Base | 159bp | 97 to 220 |
| Share of the tenant's spread | 0.28 | 0.19 to 0.38 |
| Each year unfinished | 267bp | 174 to 362 |

- **A year of delay costs as much as a tenant with 950bp more credit risk.**
- **The price of delay has more than tripled since August.** A year unfinished cost 80bp on 31 August, 147bp on 31 October and 267bp on 21 December. The same three numbers explain 73% to 77% of the differences on every date.
- **Power may be the next thing priced.** The two Nvidia-leased bonds in Nevada fell to about 81 while Nvidia's own credit barely moved. Until October, missing grid power added almost nothing once the building date was known. On 21 December it added 87bp a year (90% range 2 to 120) and lifted what is explained from 76% to 86%. Without the two Nevada bonds it is only 25bp, so this is a lead, not a finding.
- **CoreWeave's landlords are priced to do better than its own creditors.** If a CoreWeave default were the only risk, holders of its four landlord bonds in `study/breakeven.csv` would be pricing in a loss of at most 23% to 52%, against the usual 60% for unsecured debt.

Pricing each bond from the other 16 misses by 3.2 points on average. Guessing the average spread misses by 5.5.

## The desk view

- **Where the losses came from.** Fifteen bonds lost $2.2bn between 31 August and 21 December. About $1.5bn was the price of delay, $0.5bn tenants' credit and $0.4bn rates and time. The base premium gave back $0.4bn, and $0.2bn is unexplained.
- **Who owns them.** 585 US funds report $9.7bn. 327 of them own five or more of these bonds, and 90% of the Nvidia bonds they hold sit with funds that also own CoreWeave landlords. Trouble at CoreWeave can reach Nvidia's bonds through selling alone. Filings cover about a quarter of the bonds.
- **How long the cash lasts.** Fourteen contracts require a cash reserve. Once a site is finished, it covers 5 to 7.5 months of payments, usually six. The six Applied Digital, Core Scientific and Galaxy contracts give six months to replace a lost tenant before default. So the money and the deadline run out together.
- **The 2030 and 2031 wall.** All 17 bonds come due between October 2030 and December 2031, with 83% of the debt still owed: $34.9bn, of which $15.2bn falls in one quarter, Q2 2031.
- **Who could refinance.** At today's yields, rent after costs would cover interest on the debt left at 12 of the 14 sites with known rent. **The two that fail are Nvidia's**, at 0.89 and 0.92 times. That is the best reason I have found for an Nvidia-backed bond trading near 82.
- **What you would get back.** Peru Ridge owes $23.0m for each megawatt and South Valley $19.0m, against $5.6m to $13.5m elsewhere. At a sale value of $10m a megawatt, Peru Ridge returns 43 and Galaxy 74.
- **What to watch.** `data/calendar.json` lists the dates that could move each bond.

Rent is assumed to rise 3% a year and leave 90% after costs (80% for Core Scientific). None of this is fitted, so none of it adds to the risk of finding patterns by luck.

## What finish date is the market expecting?

Turned around, a bond's price implies when its site will open. `study/implied_dates.py` does this for every bond, using only the others.

On 21 December the market priced Peru Ridge about 11 months behind its April 2028 guidance, and South Valley about 6. On 31 October it priced Edged about 10 months late, the most of any bond. On 25 November rating agencies confirmed its Chicago site had slipped. One case is not proof, the news may have reached bondholders earlier, and the reading is typically off by about five months because it treats everything the model misses as lateness.

## How hard I tried to break the headline

| Check | Cost of a year's delay |
|---|---|
| As reported | 267bp |
| Only bonds with confirmed dates (9) | 310bp |
| Dates wrong by about three months at random | 192 to 282bp |
| Without CoreWeave's bonds | 322bp |
| Without Nvidia's bonds | 192bp |
| Also allowing for deal size, coupon, life or a Texas site | 239 to 277bp |
| Finish dates shuffled at random | matched 4 times in 10,000 |

## How the model got here

Versions 2 and 3 were tested on prices they had not seen, with the rules written first in [PREREGISTRATION.md](PREREGISTRATION.md). The rival "peer rule" moves a bond's spread by the average move of the others.

| Test, average miss in points | Model | Peer rule | No change | BB move |
|---|---|---|---|---|
| Version 2, ten bonds, autumn | **1.03** | – | 1.41 | 1.21 |
| Version 2, five new bonds | **1.90** | – | 1.93 | 1.94 |
| Version 3, six untouched bonds | **1.26** | 1.50 | 1.77 | 2.32 |
| Version 3, five newer bonds, December | 5.17 | **5.06** | 7.34 | 5.12 |
| Version 4, 21 bonds, not a clean test | **1.25** | 1.71 | 2.14 | 2.11 |

**What is proven:** version 3 passed its clean test, winning 95% of resamples, on 11 prices. **What failed:** the December check. The misses followed how late each building was, which led to version 4. **What is not proven:** version 4 was built after seeing every price here. Its own tests are fixed and running in `live/`.

## What could go wrong, in dollars

The 17 bonds have a face value of $42bn. If the three numbers are right:

| Shock | Holders lose |
|---|---|
| Every unfinished site slips six months | $1.6bn |
| A year of delay costs twice as much | $2.7bn |
| CoreWeave's spread rises 500bp | $0.6bn |
| All three, and other tenants +50bp | $6.1bn |
| CoreWeave defaults and its six landlord bonds fall to 60 | $4.2bn |

If delay went back to its August price, they would gain $2.1bn.

## Can it price a brand-new deal?

Not better than a guess, so far. For four bonds priced between July and December 2026, using the nearest fit without that bond, it missed the launch spread by 86bp on average. The plain average of other bonds missed by 89bp. Digital Drive's terms are partly estimated.

## The trade: none yet

I tested six ideas, and none makes money on average after trading costs. First on the list is Oracle's landlord against CoreWeave's: two Applied Digital bonds that match on almost everything except the tenant, 12bp apart. It is roughly fair before costs, so I would act only if the gap moved about 60bp in its favour. [TRADES.md](TRADES.md) has the numbers, the two trades I withdrew and why.

## What it leaves out

- power dates in the main fit, which uses building dates
- the issuer's right to repay early, and differences between guarantees
- tenants with no traded credit, such as Anthropic and Jane Street
- 2042 to 2049 bonds are priced off five-year tenant risk

## Data

- **Prices:** medians of fund valuations filed with the SEC, then one fund's published holdings. These are valuations, not trades.
- **Tenant risk:** five-year default swaps from public trade reports, or the tenant's own bonds where swaps were missing. CoreWeave uses its own bonds throughout.
- **Terms:** `data/bonds*.json` link each source and mark every estimate. Several completion dates are estimates, and the delay number depends on them.

## Run it

```
pip install numpy pandas scipy pytest openpyxl
for f in run select_model autumn_test sector_model clean_test december_new delay_model implied_dates today power new_deals stress breakeven trades desk cash holders page_data; do python study/$f.py; done
python -m pytest
```

Student research, not investment advice.
