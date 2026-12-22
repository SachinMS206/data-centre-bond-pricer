# Trades

Draft of 22 December 2026, on 21 December prices. Results are points per 100 of the bond bought, over six months, after assumed costs: 1 point per bond round trip and 0.25 to borrow a bond.

## The draft trade: buy Nvidia's landlord, sell CoreWeave's

**Buy 100 Fleet Peru Ridge at 81.7. Sell 93 Galaxy Helios II at 88.7.**

Both campuses finish in the first half of 2028, so delay risk largely cancels. What is left is the tenant: Nvidia against CoreWeave. The market pays only 109bp for that difference. It paid 156bp in August and 217bp in October. The tenants' own spreads differ by 891bp, and across 17 bonds the market charges a bit over a quarter of a tenant's spread, which would make about 250bp.

Exit rights point the same way. Nvidia cannot leave for lateness before April 2032, after the bond matures. CoreWeave can leave once delays pass 180 days.

| What happens by June 2027 | Points |
|---|---|
| CoreWeave defaults: Peru Ridge 75, Galaxy 45 | +30.5 |
| CoreWeave defaults: Peru Ridge 70, Galaxy 60 | +11.5 |
| Gap widens to 250bp | +1.3 |
| Gap widens to 200bp | -0.1 |
| Nothing changes | -2.6 |
| Gap closes to zero | -5.6 |
| Nevada power trouble, Peru Ridge 200bp wider | -8.0 |
| Nevada project fails, Peru Ridge worth 50 | -35.2 |

**What it really is:** a bet on CoreWeave trouble that costs about 2.6 points to hold for six months. It breaks even if the chance of a CoreWeave default in that time is about 8%, with the first default outcome above. CoreWeave's own bonds imply about 8%. So it is fairly priced on default alone. The edge has to come from the gap widening too.

- **Get out:** gap below 50bp, or Nevada's temporary power plan is dropped.
- **Take profit:** gap above 250bp.
- **First date to watch:** Nevada's regulator must rule on NV Energy's supply plan by 31 December 2026.
- **Biggest risk:** power. Full grid supply at Peru Ridge is not due until 2030, and that may be exactly what the market is charging for.

## Withdrawn: Galaxy against Applied Digital's third bond

An earlier draft said Galaxy was mispriced because it paid 364bp more than a bond with the same tenant. That was wrong. When I added a price for delay, read from the other bonds, Galaxy came within 0.6 points of fair value. The extra pay is what the market charges every late building. `live/track.csv` still follows it, so the mistake stays visible.

## Looked at and passed

- **Prime Elk Grove against APLD ComputeCo.** Both CoreWeave, both finished, yet Elk Grove pays 163bp more, up from 82bp in August. If the gap goes back, the trade makes only 0.6 points after costs.
- **Applied Digital's Meta bond against CleanSpark's.** Needs a 94% chance that Louisiana approves a power deal. A decision is due by March 2027: look again then.
- **Oracle-leased bond plus Oracle default protection.** Held flat while the bond alone lost 5.5 points, but the extra pay is now at its lowest month-end reading since March.

## Limits

Prices are fund valuations, not quotes. Trading costs, borrowing and values after a default are assumptions. Not investment advice.

Sources: [Nvidia's Nevada leases](https://measuredai.substack.com/p/nvidia-nevada-data-centers), [S&P on Galaxy's lease](https://www.spglobal.com/ratings/en/regulatory/article/-/view/type/HTML/id/3599839), [Louisiana docket](https://signaldata.org/la/data-centers/projects/applied-digital-delta-forge-1/).
