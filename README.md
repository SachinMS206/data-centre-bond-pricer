# Tenant spread: what data-centre bonds really pay you for

[![tests](https://github.com/SachinMS206/tenant-spread/actions/workflows/tests.yml/badge.svg)](https://github.com/SachinMS206/tenant-spread/actions/workflows/tests.yml)

AI data centres are being built with bonds that rely on one tenant each. I priced 23 of them, about $107bn, to find out what investors are really being paid for. **The answer is lateness and debt, not just the tenant.**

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

**spread = 213bp + 0.29 × the tenant's own spread + 149bp for each year until the building is finished + 22bp for each $1m of debt per megawatt above a typical site**

These explain 84% of the differences between 17 bonds on 21 December 2026. A year of delay costs as much as a tenant with about 500bp more credit risk.

![What each bond pays for](charts/01_what_you_are_paid_for.png)

**Why an Nvidia-backed bond pays 726bp:** at Peru Ridge, Nvidia's own credit explains 22bp, delay about 202bp and heavy debt about 265bp.

## I tried to break it

**My first headline was too high.** I started with 257bp for a year of delay. Then I tested a rival explanation: the late sites also carry the most debt. In December, debt explained the bonds as well as lateness did. With both in the model, delay costs 149bp, and its 90% range is wide: 26 to 237bp.

![Price of delay](charts/02_price_of_delay.png)

**What survived:**
- **The finish dates I used:** builders' targets give 149bp and contract deadlines give 135bp.
- **Every other reasonable choice:** I ran 280 versions, changing the dates, bonds, controls and method. Delay costs money in 277 of them, and more than 100bp a year in 260.
- **Luck:** with debt kept in, shuffled finish dates match the result about 14 times in 10,000.

![Every version of the model](charts/09_every_version.png)

**The credit rating is not the answer either.** Ratings alone explain 4% of the differences, and the wrong way round: better-rated bonds pay slightly more. With ratings added, a year of delay still costs 143bp.

![Credit ratings against yield](charts/10_ratings.png)

**What did not survive:** the claim that the price of delay had tripled since August. And lateness and debt overlap, so 17 bonds cannot say exactly how much belongs to each.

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
    E --> F[Version 4<br/>adds delay] --> H[Version 5<br/>adds debt<br/>not yet proven]
    H --> G[Live test<br/>to 30 June 2027]
```

- **Rules first:** the clean tests were written down before the results, in [PREREGISTRATION.md](PREREGISTRATION.md).
- **Not proven:** the current version was built after seeing these prices.
- **Biggest weakness:** prices are fund valuations, not trades. Several finish dates are also estimates.

[DETAILS.md](DETAILS.md) has every check, the full results, the data sources and how to run it.

Student research, not investment advice.
