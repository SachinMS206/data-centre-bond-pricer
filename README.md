# Tenant spread: what data-centre bonds really pay you for

[![tests](https://github.com/SachinMS206/tenant-spread/actions/workflows/tests.yml/badge.svg)](https://github.com/SachinMS206/tenant-spread/actions/workflows/tests.yml)

AI data centres are being built with bonds that rely on one tenant each. I priced 23 of them, about $107bn, to find out what investors are really being paid for. **The answer is lateness, not just the tenant.**

```mermaid
flowchart LR
    I[Bond investors] -->|lend money| L[Landlord]
    L -->|builds| S[Data centre]
    S -->|leased to| T["One tenant<br/>Nvidia, Oracle, CoreWeave..."]
    T -->|pays rent once it opens| L
    L -->|interest, then repayment| I
    D[Late building or power] -.->|delays the rent| S
```

## The result

**A year of delay costs roughly 150 to 260bp**, as much as a tenant with 500 to 1,000bp more credit risk. Two versions of the model set that range:

| Version | Spread equals | Fits 17 bonds | Miss on 3 unseen bonds |
|---|---|---|---|
| **Tenant and delay** | 176bp + 0.26 × tenant's spread + 257bp × years late | 74% | **28bp** |
| Tenant, delay and debt | 213bp + 0.29 × tenant's spread + 149bp × years late + 22bp × extra debt | 84% | 101bp |
| Average of other bonds | – | – | 189bp |

Years late means years until the building is finished. Extra debt is each $1m per megawatt above a typical site.

## The test on bonds it had never seen

I published the rules, then priced the only three data-centre bonds in the fund files that I had never used. **The delay model missed by 28bp on average. Ignoring delay missed by 189bp or more.** The version with debt failed. Three bonds is a small test, and Jane Street's own spread dates from August.

![Three unseen bonds](charts/11_unseen_bonds.png)

## I tried to break it

- **Is it debt?** Partly, perhaps. Late sites also carry the most debt. With both in the model, delay falls to 149bp, with a 90% range of 26 to 237bp. That fits the 17 bonds better but failed on the three new ones, so debt is a maybe.
- **Is it the credit rating?** No. Ratings alone explain 4% of the differences, and the wrong way round: better-rated bonds pay slightly more.
- **Is it the dates I chose?** With debt included, builders' targets give 149bp and contract deadlines give 135bp.
- **Did I pick a lucky version?** I ran 280. Delay costs money in 277 of them, and more than 100bp a year in 260.
- **What did not survive:** my claim that the price of delay had tripled since August. Allowing for debt, it rose from 79bp to 149bp.

![Every version of the model](charts/09_every_version.png)

![Credit ratings against yield](charts/10_ratings.png)

![What each bond pays for](charts/01_what_you_are_paid_for.png)

![Price of delay](charts/02_price_of_delay.png)

## What makes lateness dangerous

If a site is late enough, the tenant can walk away. For three of the five bonds with public terms, that takes about six to eight months. Nvidia's exits come only after the bonds are due, so the danger there is refinancing, not losing the tenant early.

![When tenants can leave](charts/08_when_tenants_can_leave.png)

## The warning

Bonds the model called cheap did worse than the ones it called dear in three of four periods. When a bond pays more than the model says, the market has usually known something. I use the gap to decide what to investigate, not what to buy.

![Cheap against dear](charts/03_cheap_against_dear.png)

## What a trader would ask

**Who was short?** Probably not in the bonds that crashed. The four that fell most had none lent out by the US funds that reported. Lending is a proxy, because dealers also borrow bonds to settle trades.

![Short sellers](charts/04_short_sellers.png)

**Didn't the high income protect holders?** No. Spreads on four bonds rose further in seven weeks than six months of income could cover.

![Cushion](charts/05_cushion.png)

**How fast could you sell?** Data-centre high-yield bonds traded about $92bn in the first nine months of 2026, twice the amount outstanding. At a tenth of average daily volume, $10m of the bonds in my closest trade would take four to six days.

**Why does an Nvidia-backed bond trade near 82?** Its sites open last and owe about twice as much per megawatt as most others. At today's yields, the rent would not cover a new loan.

![Refinancing](charts/06_refinancing.png)

## The trade: none yet

I tested six ideas and none makes money on average after costs. The closest is Oracle's landlord against CoreWeave's. I would do it if the gap moved about 60bp in its favour. [TRADES.md](TRADES.md) has the numbers and the two trades I withdrew.

![The closest trade](charts/07_trade.png)

## How it was tested

```mermaid
flowchart LR
    A[Version 2<br/>beat simple rules<br/>on ten bonds] --> B[Version 3<br/>passed a clean test<br/>on six unseen bonds]
    B --> C[Failed on<br/>December prices]
    C --> E[Misses followed<br/>how late sites were]
    E --> F[Version 4<br/>adds delay] --> H[Priced three<br/>unseen bonds<br/>28bp average miss]
    H --> G[Live test<br/>to 30 June 2027]
```

- **Rules first:** the clean tests were written down before the results, in [PREREGISTRATION.md](PREREGISTRATION.md).
- **Not yet proven:** both versions were built after seeing the 17 prices. The three-bond test is the only clean one for delay so far.
- **Biggest weakness:** prices are fund valuations, not trades. Several finish dates are also estimates.

[DETAILS.md](DETAILS.md) has every check, the full results, the data sources and how to run it.

Student research, not investment advice.
