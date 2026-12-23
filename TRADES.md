# Trades

Draft of 22 December 2026, on 21 December prices. Results are points per 100 of the bond bought, over six months, after assumed costs: 1 point per bond round trip and 0.25 to borrow a bond.

## The call: no trade yet

I tested six ideas. None makes money on average once trading costs are paid. One is close, and there is a price at which I would do it.

The model's own record argues for patience too. Ranked on each earlier date, the bonds it called cheap did worse than the ones it called expensive in three of four periods (`study/ranking.py`).

## First on the list: Oracle's landlord against CoreWeave's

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

## Limits

Prices are fund valuations, not quotes. Trading costs, borrowing and values after a default are assumptions. Not investment advice.

Sources: [Oracle's rating and force majeure](https://www.therhodiehouse.com/p/oracle-orcl-credit-structure-and), [Nvidia's Nevada leases](https://measuredai.substack.com/p/nvidia-nevada-data-centers), [S&P on Galaxy's lease](https://www.spglobal.com/ratings/en/regulatory/article/-/view/type/HTML/id/3599839), [Louisiana docket](https://signaldata.org/la/data-centers/projects/applied-digital-delta-forge-1/).
