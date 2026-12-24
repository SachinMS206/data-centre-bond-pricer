# Trades

Updated 24 December 2026, on 21 December prices. Results are points per 100 of the bond bought, over six months, after assumed costs: 1 point per bond round trip and 0.25 to borrow a bond.

## 1. Best against worst, by pay for expected loss

The bonds that pay most for each 1bp of loss the simulation expects, against those that pay least. **It won in 8 months of 8 before costs and 5 of 8 after, making 6.7 points in all** ([how, and why it may not last](README.md#a-trade-that-has-worked-so-far)).

| | Buy | Sell |
|---|---|---|
| Bonds | Core Scientific, ComputeCo, ComputeCo 4, Flash, Cipher, ComputeCo 2, Raylan | South Valley, Peru Ridge, Galaxy, Yondr, WULF, SE Cosmos, CSDC |
| Average pay | 403bp | 571bp |
| Price move for each 100bp | 3.4% | 3.6% |

The averages leave out Yondr, which my main price source did not hold that day.

- **To make money by June it must gain more than about 3 points:** 0.8 of lost interest and 2.25 of costs.
- **It loses if** the weakest bonds bounce hardest, as they often do when a sell-off ends.
- **Watch Flash.** Google's promise to stand behind its tenant [starts only when the lease does](https://investors.terawulf.com/sec-filings/all-sec-filings/content/0001104659-25-102858/0001104659-25-102858.pdf). The site is due on 31 December, and until it opens, holders do not have Google behind them.

## 2. A landlord against its own tenant

**Buy APLD ComputeCo. Sell 0.4 as much of CoreWeave's own bonds.** ComputeCo is finished, and its building backs the bond. CoreWeave's bonds are backed by CoreWeave alone.

Over 12 months to 21 December it made 13.7 points before costs and won in 9 months. I picked the 0.4 after seeing the results, but any ratio from 0.2 to 0.6 made 13.2 to 14.1.

**Most of that is gone.** ComputeCo's spread fell from 639 to 376bp. Today the two sides pay about the same, so it is a bet on CoreWeave failing that costs almost nothing to hold. If CoreWeave defaulted and its bonds fell to about 25, ComputeCo would need to be worth more than about 75 for the trade to win after costs.

## The six pair trades that did not work

None makes money on average once trading costs are paid. One is close, and there is a price at which I would do it.

The simpler model's record argues for patience too. Ranked on each earlier date, the bonds it called cheap did worse than the ones it called expensive in three of four periods (`study/ranking.py`).

## The closest: Oracle's landlord against CoreWeave's

![The closest trade](charts/07_trade.png)

**Buy $10m of APLD ComputeCo 2 at 91.7. Sell $9.3m of APLD ComputeCo 3 at 91.5.**

This is the cleanest pair in the market, because almost everything matches except the tenant.

| | ComputeCo 2 | ComputeCo 3 |
|---|---|---|
| Landlord | Applied Digital | Applied Digital |
| Tenant | Oracle, 374bp | CoreWeave, 965bp |
| Price | 91.7 | 91.5 |
| Coupon, maturity | 6.75%, March 2031 | 7.00%, June 2031 |
| Finish | Early 2027 (estimate) | June 2027 (estimate) |
| Debt per megawatt | $10.8m | $10.6m |
| Rent cover on a new loan at today's yield | 1.6x | 1.6x |
| Pays over risk-free | 459bp | 471bp |

**The market charges 12bp for CoreWeave over Oracle.** The model suggests about 150bp. The gap was 75bp at the end of October.

| What happens by June 2027 | Points |
|---|---|
| CoreWeave defaults, its landlord's bond worth 60, Oracle's 88 | +23.3 |
| CoreWeave defaults, its landlord's bond worth 75, Oracle's 88 | +9.4 |
| Gap widens to 150bp | +1.9 |
| Oracle's site finishes, its bond tightens 100bp | +0.8 |
| Gap returns to 75bp | -0.3 |
| Nothing changes | -2.0 |
| Gap reverses to -100bp | -5.2 |
| Oracle defaults, its landlord's bond worth 60, CoreWeave's 88 | -30.6 |

**Why not do it now.** Market spreads imply about an 8% chance that CoreWeave defaults within six months and 3% for Oracle. Weighting the outcomes by those odds, the trade loses 0.6 points on average if CoreWeave's site would sell for $6m a megawatt, and 2.0 at $8m. Trading costs are about 2.0 points, so it is roughly fair before costs.

**What if trading is cheaper than I assumed?** Average result in points:

| Cost per bond, round trip | Borrowing cost a year | Site sells for $6m a megawatt | $8m |
|---|---|---|---|
| 1 point (used above) | 0.5% | -0.6 | -2.0 |
| 0.5 points | 0.5% | +0.3 | -1.1 |
| 0.25 points | 0.5% | +0.8 | -0.6 |
| 0.5 points | 1.5% | -0.1 | -1.5 |
| 0.5 points | 5% | -1.8 | -3.2 |

Cheaper trading helps, but the answer still turns on what the site would sell for. In August, funds had lent out 34% of their ComputeCo 3 ($60m), the highest of any bond here. So it can be borrowed, but others may already be short.

- **Do it if:** Oracle's landlord pays about 50bp more than CoreWeave's. That is about 60bp better than today, enough to cover the higher costs above.
- **Risk:** each 1bp change in the gap is worth about $3,200 on $10m.
- **Get out:** gap below -100bp, or Oracle disputes this lease.
- **Take profit:** gap above 150bp.
- **What could make 12bp right:** Oracle is one notch above junk at S&P, and has sent another landlord a force majeure notice, which can delay when rent starts. A cut to junk could force funds to sell.

## Withdrawn

**Peru Ridge (Nvidia) against Galaxy (CoreWeave).** It looked like a strong tenant for almost no extra cost. But Peru Ridge owes $23.0m a megawatt, about twice most others, and its rent would not cover interest on a new loan at today's yield. The strong tenant came with the weakest repayment plan.

**Galaxy against APLD ComputeCo 3.** It looked cheap until delay was priced. Then it was close to fair.

`live/track.csv` still follows both, so the mistakes stay visible.

## Looked at and passed

- **Prime Elk Grove against APLD ComputeCo.** Both CoreWeave, 163bp apart. I first called both finished, but Elk Grove still has halls to complete, which may explain part of the gap. If the gap goes back to August's 82bp, it makes only 0.6 points.
- **Applied Digital's Meta bond against CleanSpark's.** Needs a 91% chance that Louisiana approves a power deal by June. Look again after the vote, due by March 2027.
- **ComputeCo 2 plus Oracle default protection.** Held flat through the sell-off, but standing still now loses 0.8 points.

## A payout that is not there

These bonds let holders sell at 101 if the parent company is taken over. With many of them at 80 to 95, a takeover looks like a free win. I read all twelve public contracts, and it mostly is not.

**In eleven of the twelve, a normal full buyout does not count.** A company that buys the whole parent, and is not controlled by one holder itself, is let off. Galaxy's test is different: it needs a loss of control over running the site, and a rating cut. So if CoreWeave bought Core Scientific outright, holders should not expect 101. This is my reading, not legal advice (`data/takeovers.json`).

## Limits

Prices are fund valuations, not quotes. Trading costs, borrowing and values after a default are assumptions. Not investment advice.

Sources: [Oracle's rating and force majeure](https://www.therhodiehouse.com/p/oracle-orcl-credit-structure-and), [Nvidia's Nevada leases](https://measuredai.substack.com/p/nvidia-nevada-data-centers), [S&P on Galaxy's lease](https://www.spglobal.com/ratings/en/regulatory/article/-/view/type/HTML/id/3599839), [Louisiana docket](https://signaldata.org/la/data-centers/projects/applied-digital-delta-forge-1/).
