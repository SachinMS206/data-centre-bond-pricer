# Tenant spread: pricing data-centre bonds

The twelve high-yield bonds here raised about $26bn, each for one AI data-centre project or a small group of sites. Each has one main tenant, so each bond is partly a bet on that tenant. This project splits their prices into tenant risk, market risk and building risk.

## What it found (21 December 2026)

**1. CoreWeave's landlords are priced to do better than CoreWeave's own creditors.** If a bond's whole spread were pay for a CoreWeave default, holders would be expecting to lose at most:

| Bond | Most they could lose |
|---|---|
| APLD ComputeCo (buildings finished) | 23% |
| APLD ComputeCo 3 | 29% |
| Core Scientific | 33% |
| Galaxy Helios II (finishes 2028) | 52% |
| CoreWeave's own unsecured bonds (assumed) | 60% |

A bankrupt tenant may keep its lease, and a building can be re-let. This table uses no fitted numbers.

**2. The autumn sell-off followed the tenant.** From 31 August, spreads on CoreWeave-tenant bonds rose 131bp on average and the Oracle one 108bp. Google-backed bonds rose 15bp and Amazon ones fell 5bp. That is ten bonds and only four tenants, so it is a pattern, not proof.

**3. Bonds with the same tenant still trade far apart.** Galaxy pays 459bp more than APLD ComputeCo with the same tenant. The market is charging for unfinished buildings and CoreWeave's right to leave if they are late.

## The trade

**Buy Galaxy Helios II, sell APLD ComputeCo 3.** Same tenant, both unfinished, yet Galaxy pays 364bp more, up from 205bp in August. If the first halls arrive on time and the gap halves by June 2027, it makes 5.1 points. If CoreWeave leaves, it loses about 39, so it needs that chance to be under 12%. [TRADES.md](TRADES.md) has the full case, the exits, and two ideas I tested and turned down.

## The model

Losses build up each year at `keep × tenant default rate + market × BB spread + build (while unfinished)`. Every promised payment, including scheduled repayments from each bond contract, is discounted at risk-free rates and that loss rate. See `tenant_spread/model.py`.

| Fitted number | Value | 90% range |
|---|---|---|
| keep: loss when a tenant defaults | 16% | 7% to 23% |
| market: share of the BB spread charged | 69% | 3% to 144% |
| build: yearly cost while unfinished | 6.0% | 0% to 12% |

The market and building numbers are poorly pinned down.

## Does it work?

It was fitted on prices to 31 August, then given December's tenant and market spreads and asked for December prices. That tests how it explains a move, not whether it can forecast one.

| Average miss, points | Ten bonds |
|---|---|
| Model, keeping each bond's August gap | 1.6 |
| August spread plus the move in BB spreads | 2.0 |
| Model alone | 2.3 |
| August spread unchanged | 2.4 |

**The lead over the simple rule is not reliable.** The model was closer on 5 of 10 bonds. Leave out Galaxy and it loses, 1.95 to 1.48. In resamples it won 58% of the time. On August prices for bonds it had not seen, it missed by 2.6 points against 3.6 for using the average spread.

## What it leaves out

- CoreWeave's right to end the Galaxy lease after long delays, probably the main reason Galaxy is missed by 8 points
- the issuer's right to repay early, which caps bonds above par
- differences between the building companies' guarantees
- the Raylan bond, whose tenant, Anthropic, has no traded credit

## Data

- **Prices:** medians of fund valuations filed with the SEC to July 2026, then one fund's published holdings. These are valuations, not trades.
- **Tenant risk:** five-year credit default swaps from public trade reports. CoreWeave's can only be read from October 2026, so its own bonds are used throughout.
- **Contracts:** `data/bonds.json` links each bond's indenture and marks every estimated input.

## Run it

```
pip install numpy pandas scipy pytest openpyxl
python study/run.py && python study/robustness.py && python study/breakeven.py && python study/trades.py && python study/page_data.py
python -m pytest
```

Student research, not investment advice.
