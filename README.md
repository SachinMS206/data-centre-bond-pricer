# Tenant spread: what data-centre bonds really pay you for

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)

AI data centres are being built with bonds that rely on one tenant each. I priced 28 of them, about $118bn, to find out what investors are really being paid for. **The answer is lateness, not just the tenant.**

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

| Version | Spread equals | Fits 17 bonds | Miss on 5 other bonds |
|---|---|---|---|
| **Tenant and delay** | 176bp + 0.26 × tenant's spread + 257bp × years late | 74% | **104bp** |
| Tenant, delay and debt | 213bp + 0.29 × tenant's spread + 149bp × years late + 22bp × extra debt | 84% | 110bp |
| Average of other bonds | – | – | 215bp |

Years late means years until the building is finished. Extra debt is each $1m per megawatt above a typical site.

## The test on bonds it was not fitted on

I froze both versions, saved the rules, then priced five bonds that neither had been fitted on. **With delay, the average miss was 104 to 110bp. Without it, 203 to 215bp.** So counting lateness roughly halved the error.

**A correction:** I first tested three bonds, got a 28bp miss, and said they were the only ones left. They were not. My search had missed two, and the simpler model did badly on both (218bp). The five-bond result is the one that counts.

![Five other bonds](charts/11_unseen_bonds.png)

Fitted to all 22 bonds, a year of delay costs 148bp with debt included (90% range 80 to 223bp) and 229bp without it.

## I tried to break it

- **Is it debt?** Partly, perhaps. Late sites also carry the most debt. With both in the model, delay falls to 149bp, with a 90% range of 26 to 237bp. On the five test bonds the two versions roughly tied, so debt probably matters but I cannot say how much.
- **Is it the credit rating?** No. Ratings alone explain 4% of the differences, and the wrong way round: better-rated bonds pay slightly more.
- **Is it the dates I chose?** I moved five sites to the latest finish date any source gives. A year of delay then costs 153bp, against 148bp. On the first 17 bonds, contract deadlines give 135bp.
- **Is it one fund's prices?** No. First Trust and Capital Group hold 14 of the 22 bonds, and their prices for the same day are typically 0.12 points from mine. Using theirs gives 147bp.
- **Is it one owner or one tenant?** No. Leaving out every bond from any one owner gives 129 to 173bp, and any one tenant 129 to 182bp.
- **Is it luck?** Shuffling the finish dates at random matched the result 1 time in 10,000.
- **Did I pick a lucky version?** I ran 280. Delay costs money in 277 of them, and more than 100bp a year in 260.
- **What did not survive:** my claim that the price of delay had tripled since August. Allowing for debt, it rose from 79bp to 149bp.

![Every version of the model](charts/09_every_version.png)

![Credit ratings against yield](charts/10_ratings.png)

![What each bond pays for](charts/01_what_you_are_paid_for.png)

![Price of delay](charts/02_price_of_delay.png)

![Trying to break it](charts/12_stress_tests.png)

## The result that cuts against me

If lateness costs money, a bond should fall when its site slips. **In the three cases I can test, none fell the way the model says.**

| Bond | Slip | Model says | Actual move against other bonds |
|---|---|---|---|
| WULF Compute | about 3 months | 37 to 64bp wider | 30bp tighter |
| Cipher Compute | about 6 months | 74 to 128bp wider | 21bp tighter |
| Edged Compute | about 6 months | 74 to 128bp wider | 54bp tighter |

So the model explains why bonds differ from each other. It does not show that a price moves when a date does. Three cases with month-end prices prove little, but they all point the same way.

**Edged hints at where the edge is.** Its bond widened 249bp in the two months *before* the delay was announced, against 74bp for other CoreWeave sites, and nothing extra after. If that is common, the money is in spotting slips early, not in trading the news.

So I built a record of what developers promised and what they delivered. **Seven of the ten promises I could check slipped, typically by about three months.** From that, I set a chance of slipping for each of the nine sites due by June 2027, to be [scored on 31 July](PREREGISTRATION.md).

## Is the price fair?

**At normal recovery rates, investors are paid as if about 15 in 100 of these sites will fail.** With debt included, lateness takes about 4.6 points off the average unfinished bond. If a failed site loses 30 points, as Moody's found for construction loans, that covers 15 failures in 100. Leaving debt out makes it 7.3 points and 24 failures.

Sites do run late: [JLL](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf) found 57% of data-centre projects were delayed by three months or more in 2025. But late is not lost. More than one late site in four would have to fail to use up the price. That looks generous, but it is not proof. If a failed site were worth only 45, the price would cover just 8 failures in 100.

## Who else has looked at this

I was not the first to link lateness to these spreads. Morgan Stanley's research, as reported in the press, points to weak tenants and long building times. [Charon's Ledger](https://creditinvesting.substack.com/p/how-to-trade-the-ai-boom-in-credit) scored project debt by judgement in December and found spreads tracked delivery more closely than the payer. What I add is a cost per year from actual dates, tested on bonds the model had not used. I have not found that elsewhere.

## What makes lateness dangerous

If a site is late enough, the tenant can walk away. For three of the five bonds with public terms, that takes about six to eight months. Nvidia's exits come only after the bonds are due, so the danger there is refinancing, not losing the tenant early.

![When tenants can leave](charts/08_when_tenants_can_leave.png)

## What should happen next

I fixed a price forecast for every bond on 23 December, before collecting any later price. **By 30 June 2027, a site that slips six months should typically cost its bond 2.3 to 3.9 points against one that stays on schedule.**

![What should happen next](charts/13_forecast.png)

The [pass or fail rule](PREREGISTRATION.md) is already written. If the finding is right, the test should pass about 8 times in 10 or more. If lateness does not matter, it should pass about 1 time in 10.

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
    E --> F[Version 4<br/>adds delay] --> H[Five other bonds<br/>error roughly halved<br/>by counting delay]
    H --> G[Live test<br/>to 30 June 2027]
```

- **Rules first:** the clean tests were written down before the results, in [PREREGISTRATION.md](PREREGISTRATION.md).
- **Not yet proven:** both versions were built after seeing the 17 prices. The five-bond test is the only one on other bonds, and I had already seen their prices when I set its rules.
- **Biggest weakness:** prices are fund valuations, not trades. Several finish dates are also estimates.

[DETAILS.md](DETAILS.md) has every check, the full results, the data sources and how to run it.

Student research, not investment advice.
