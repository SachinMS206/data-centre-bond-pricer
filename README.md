# Tenant spread: what data-centre bonds really pay you for

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)

AI data centres are being built with bonds that rely on one tenant each. I priced 28 of them, about $118bn, to find out what investors are really being paid for. **The answer is lateness, not just the tenant.**

## In one minute

- **The finding:** a year of delay costs roughly 150 to 260bp, as much as a tenant with 500 to 1,000bp more credit risk.
- **The test:** on five bonds the model was not fitted on, counting delay roughly halved the error, from 215bp to 104bp.
- **Buyers were not paid for it at first:** when 16 of these bonds were sold, up to June 2026, later sites paid nothing extra. By December, each year left to build cost 140 to 226bp on the same bonds.
- **What it should cost:** a simulation that never looks at bond prices says about 114bp a year. So buyers were paid too little in spring, and are probably paid more than enough now.
- **What that cost:** each extra year of building at launch meant about 10 points less return by December.
- **A trade that has worked so far:** each month, buy the bonds that pay most for the losses that simulation expects, and sell those that pay least. It won in 8 months out of 8 before costs and 5 after them, making 6.7 points in all. It is not proven: the real test runs to June 2027.
- **What fails:** when a site slips, its bond has not fallen the way the model says.
- **From space:** monthly satellite pictures of ten sites date each roof. A roof is not a finished building: Barber Lake had one by the end of May and is still not fully open.
- **Who pays if it is late:** three parent companies have promised to finish eight of these projects. TeraWulf's cash alone would not cover an overrun like Barber Lake's at both of its unfinished sites.
- **What happens next:** prices for 22 bonds, slip chances for nine sites and two trades were fixed in December 2026. They get scored in summer 2027.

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

**Try it on any bond:**

```
python price.py --tenant 965 --finish 2027-06-30 --coupon 7 --maturity 2031-06-15 --debt 10.6 --repay 7
```

It prints the spread and price from both versions, and what a six-month slip would do.

![What each bond pays for](charts/01_what_you_are_paid_for.png)

## The test on bonds it was not fitted on

I froze both versions, saved the rules, then priced five bonds that neither had been fitted on. **With delay, the average miss was 104 to 110bp. Without it, 203 to 215bp.** So counting lateness roughly halved the error.

**A correction:** I first tested three bonds, got a 28bp miss, and said they were the only ones left. They were not. My search had missed two, and the simpler model did badly on both (218bp). The five-bond result is the one that counts.

![Five other bonds](charts/11_unseen_bonds.png)

Fitted to all 22 bonds, a year of delay costs 148bp with debt included (90% range 80 to 223bp) and 229bp without it.

## Lateness was free, until it wasn't

![Launch against December](charts/15_launch.png)

This uses the prices investors paid when each bond was first sold, so it does not rest on fund valuations alone.

- **At launch, no charge.** Across 16 bonds sold from October 2025 to June 2026, each extra year of building changed the spread by -37bp (90% range -85 to 15). Buyers were paid for the tenant, not the wait.
- **By December, a clear charge.** The same bonds paid 226bp more for each year left, or 140bp with debt counted.
- **The bill:** the five quickest sites had returned +3.7% by 21 December, and the five slowest -10.7%, interest included. Each extra year of building at launch cost about 10 points. It still cost 5.8 points after allowing for the tenant, debt, time held and starting spread together.

**It started before the autumn.** By 31 August, each year of building had already cost 5.7 points, and shuffled dates matched that less than 1 time in 500.

**What I take from it:** ask what a new bond pays for its building time before buying it. In spring, the answer was nothing.

**Limits.** I found this after seeing the prices, and most of the loss came in one sell-off. For five of the 16, no launch price was published, so I assumed 100. Trying every mix of prices from 97 to 101 changes little: launch pay stays between -55 and 18bp a year, and each year of building still cost 8.7 to 11.2 points. Using only the other 11, the pattern points the same way but is not conclusive.

**The autumn move was partly ordinary risk.** On fund prices, each year left added about 114bp between August and December. Riskier bonds always move more in a sell-off, and allowing for that cuts it to 71bp (39 to 93bp leaving out any one bond). An earlier version of this page gave only the 114bp.

## What should lateness cost?

![Should pay against does pay](charts/16_should_pay.png)

I built a second model that never sees a bond's price. It runs 20,000 futures for each site: the tenant fails, the building fails, the tenant walks away because the site is late, or nobody will refinance the bond. Then it asks what spread would just cover the losses.

- **A year of delay should cost about 114bp** if sites run as late as [one industry estimate](https://www.fierce-network.com/cloud/optimism-could-kill-data-center-boom): nine in ten late, by 34% on average.
- **Only 16bp** if they slip like the 79 developer promises in my records.
- **The range is wide:** 36 to 267bp across 32 mixes of my assumptions.
- **It explains prices it never saw.** Its answers have a 0.75 correlation with what bonds pay, against 0.47 for the tenant's credit alone.

**So how late sites really run decides whether today's price is a bargain.** The nine slip forecasts below are the first test of that.

**The two Nvidia bonds pay for refinancing, not lateness.** They fail to cover a new loan in about a third of the futures, and expected losses use up about 60% of their spread. Most others pay well above their losses.

**A correction.** Until 24 December the simulation let in one thing from each bond's price: its own yield, when it came to refinance. Every site now gets the same yield. That moved the answer from 111 to 114bp.

## One number instead of two

Weighing all eight mixes of tenant, delay and debt by how well they fit, a year of delay costs **149bp**, with a 90% range of 69 to 229bp and a 98% chance of being above zero. Priced from the other 21, a bond lands inside its 80% range 17 times in 22, about as often as it should.

## I tried to break it

- **Is it debt?** Partly, perhaps. With both in the model, delay falls to 149bp, with a 90% range of 26 to 237bp.
- **Is it the credit rating?** No. Ratings alone explain 4% of the differences.
- **Is it my dates?** The latest dates any source gives five sites cost 153bp a year, against 148bp.
- **Is it one fund's prices?** No. Two other managers' prices for 14 of the bonds give 147bp.
- **Is it one owner or tenant?** No. Leaving any one out gives 129 to 182bp.
- **Is it luck?** Shuffling the finish dates matched the result 1 time in 10,000.
- **Is it the code?** No. QuantLib, a library banks use, gives the same spread on all 22 bonds to within 0.6bp.
- **Is it because I tried so many things?** Six of the eight results with a luck test survive a correction for that.
- **Did I pick a lucky version?** I ran 280. Delay costs money in 277 of them.

![Trying to break it](charts/12_stress_tests.png)

## Where could the edge be?

I tested eleven ideas. Most fail, and the failures are the useful part.

| Idea | Result |
|---|---|
| Buy the bonds that pay most for their expected losses, sell those that pay least | **Works so far.** +6.7 points in eight months, after costs |
| Avoid the longest builds when a bond is first sold | **Works so far.** Worth about 10 points a year of building, in one sell-off |
| Own late bonds and collect the extra yield | **Fails.** Lost 6.2 points in under five months |
| Sell when a slip is announced | **Fails.** Three slips, and none widened as predicted |
| Watch each bond as its own dates move | **Not shown.** The answer could be anything from -368 to +72bp a year |
| Follow the tenant's credit into its landlord's bonds | **Fails.** Last month's move says nothing about next month's |
| Buy recent winners, sell recent losers | **Fails after costs.** +2.4 points before, -3.6 after |
| Count only the megawatts still to come | **No clear gain.** Better in one version, worse in the other |
| Use the model on long-dated, investment-grade bonds | **Fails.** They pay 123 to 402bp less than it says |
| Compare promised build times with real ones | **Promising.** Few sites open as fast as some of these promise |
| Know about a slip three months early | **Small.** Worth 1.2 to 2.1 points, before about 1 point of costs |

**Three leads survive.** The first is the trade below. The second is refusing to buy long builds that pay nothing for the wait. The third is spotting slips early, which is thinner than it sounds. Even perfect warning of a three-month slip would leave about 0.2 to 1.1 points after costs. It would need to be a long slip, or a bond that is cheap to trade.

**Real building times are the best early warning I found.** At 13 months, about 1 in 4 landlord-built sites had power. Abernathy promised to have it by then, and is due on 31 December.

## Looking at the sites from space

Free [Sentinel-2](https://en.wikipedia.org/wiki/Sentinel-2) pictures show ten of the sites about once a month, at 10 metres a pixel. [Every picture is here](satellite/README.md), and a weekly job adds new ones.

![Lake Mariner's twin buildings](charts/20_lake_mariner.jpg)

*Lake Mariner, New York: CB-4 on the left, CB-5 on the right.*

**A roof is not a finished building.** The two finished buildings here opened 4.3 to 5.1 months after their roofs were on. The others are not all so quick: Harwood's first building has taken more than 8 months so far. Barber Lake had its main roof by the end of May, and its last hall is still due early next year.

![From roof to opening](charts/18_roofs.png)

- **Lake Mariner CB-5: tight.** It is CB-4's twin. At CB-4's pace it would open between 1 March and 26 April 2027, and the company says by the end of March. Its cooling units, the grey blocks on the roof, point to early April at the latest.
- **Abernathy: tight.** It is due on 31 December. To make it, it must match the quickest building here.
- **Ellendale building 3: on track** for June 2027.
- **Four sites had no roof yet** in the latest clear picture. Louisiana needs one by about late May 2027 to open on time, even at the quickest pace here.

**A correction.** These roofs were first dated by eye. Measuring them in code agreed on five of eight and disagreed on three. It was right about both Lake Mariner buildings, where strips along the edges were still open, so those dates were changed. Before that, CB-5 looked late. At Barber Lake it had counted a pale strip beside the building, so the first date was kept.

This rests on two finished buildings, so treat the dates as a first guess. Professional firms watch these sites with far sharper images.

## Who pays if a site runs late?

Cipher, TeraWulf and Applied Digital have each promised bondholders to fund a building if its own money runs out. Between them they have made eight of these promises. One parent's cash stands behind several buildings at once, so I asked what would happen if every unfinished site overran like Barber Lake, where Cipher took on $359m of extra cost.

![Could the parent pay](charts/19_guarantees.png)

- **TeraWulf** would owe about $1.0bn against roughly $0.8bn of usable cash. Its credit line and the sale of its Abernathy share would cover the gap.
- **Cipher** would use about 69% of its cash, and **Applied Digital** about 28%.

It is a stress test, not a forecast. Much of Barber Lake's extra cost was changes the tenant asked for, and Cipher got a lease twice as long in return.

## The result that cuts against me

If lateness costs money, a bond should fall when its site slips. In the three cases I can test, none did: WULF, Cipher and Edged tightened 21 to 54bp against other bonds, when the model said 37 to 128bp wider. So the model explains why bonds differ from each other, not how a price reacts to a new date.

Edged widened 249bp in the two months *before* its delay was announced. That is one case, but it is why I looked at early warning.

## What should happen next

I fixed a price forecast for every bond on 23 December, before collecting any later price. **By 30 June 2027, a site that slips six months should typically cost its bond 2.3 to 3.9 points against one that stays on schedule.**

![What should happen next](charts/13_forecast.png)

The [pass or fail rule](PREREGISTRATION.md) is already written. If the finding is right, the test should pass about 8 times in 10 or more. If lateness does not matter, it should pass about 1 time in 10.

**The lateness index** is refitted every weekday from fund prices: what the market charges for one more year of building. It started at 149bp on 21 December. [Latest reading](live/latest.md), [history](live/index.csv).

**The next bond sales are a test too.** For the next five data-centre bonds sold, I have fixed what each should pay with and without counting lateness, and [how it will be judged](PREREGISTRATION.md).

## A trade that has worked so far

**The idea:** the simulation says what spread would just cover each bond's losses. So each month, buy the third of bonds that pay most for every 1bp of expected loss, and sell the third that pay least.

![Best third against worst third](charts/21_simulation_trade.png)

**From 31 March to 21 December 2026 it made +11.6 points before costs, +6.7 after.** It won in all 8 months before costs and in 5 after them. I assumed 1 point for each round trip and 0.5% a year to borrow. It would break even at about 2.4 points a round trip.

- **It is not just a bet on falling prices.** It made 5.0 points in the three months when these bonds rose, and 6.6 in the five when they fell.
- **It is not stale prices.** Using a signal a month old, it won in 7 months out of 7.
- **It is not simply the luckiest of my tries.** I sorted the bonds nine ways. When I shuffled the bonds, the best of all nine did this well about 1 time in 700.
- **It works inside a tenant too.** The best bond of each tenant beat that tenant's worst in 7 months of 8.

![Trying to break the trade](charts/22_simulation_checks.png)

**Why it may not last:**

- **The simulation is new.** I built it in December, after this sell-off. It used only what was known each month, but I knew how the story ended.
- **It leans on refinancing.** Take away the chance that a bond cannot be repaid, and nothing is left after costs. Across 32 mixes of my assumptions it made between -1.1 and +9.0 points, or 4.2 on average.
- **Nvidia's two landlord bonds matter.** Without them it made 3.8 points, and 0.8 on average across the 32 mixes.
- **Waiting now costs money.** The bonds to sell pay about 168bp a year more than the bonds to buy.
- **It assumes you can borrow and sell these bonds,** and it uses fund valuations, not trades.

**What it says now:** buy Core Scientific, ComputeCo, ComputeCo 4, Flash, Cipher, ComputeCo 2 and Raylan. Sell South Valley, Peru Ridge, Galaxy, Yondr, WULF, SE Cosmos and CSDC. The lists and [the pass mark](PREREGISTRATION.md) were fixed on 24 December, and [the score is kept daily](live/track.csv).

[TRADES.md](TRADES.md) has a second trade, a landlord against its own tenant, and the six ideas that did not work.

## Who else has looked at this

I was not the first to link lateness to these spreads. Morgan Stanley's research, as reported in the press, points to weak tenants and long building times. [Charon's Ledger](https://creditinvesting.substack.com/p/how-to-trade-the-ai-boom-in-credit) scored project debt by judgement in December and found spreads tracked delivery more closely than the payer. What I add is a cost per year from actual dates, tested on bonds the model had not used. I have not found that elsewhere.

## Limits

- Prices are fund valuations, not trades, and several finish dates are estimates.
- Both versions were built after seeing 17 of the prices. The five-bond test is the only one on other bonds.
- Autumn 2026 is one sell-off.
- Satellite dates come from pictures at 10 metres a pixel, about once a month, so each could be weeks out.

[DETAILS.md](DETAILS.md) has every check, the full results, the data sources and how to run it. [PREREGISTRATION.md](PREREGISTRATION.md) has the rules I fixed in advance.

Code under the [MIT License](LICENSE). Student research, not investment advice.
