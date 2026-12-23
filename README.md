# Tenant spread: what data-centre bonds really pay you for

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)

AI data centres are being built with bonds that rely on one tenant each. I priced 28 of them, about $118bn, to find out what investors are really being paid for. **The answer is lateness, not just the tenant.**

## In one minute

- **The finding:** a year of delay costs roughly 150 to 260bp, as much as a tenant with 500 to 1,000bp more credit risk.
- **The test:** on five bonds the model was not fitted on, counting delay roughly halved the error, from 215bp to 104bp.
- **New this autumn:** the market put its price up. On the same 15 bonds, each extra year left to build added about 114bp between August and December, after allowing for the tenant and debt.
- **What fails:** when a site slips, its bond has not fallen the way the model says. And I have no trade that makes money after costs.
- **What happens next:** prices for 22 bonds and slip chances for nine sites were fixed on 23 December 2026. They get scored in summer 2027.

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

## What changed this autumn

![Later sites widened more](charts/14_later_rose_more.png)

From 31 August to 21 December, the bonds with the most building left widened most. Allowing for the tenant and debt, that is about 114bp for each year left. Leaving out any one bond gives 97 to 131bp, leaving out both Nvidia bonds gives 107bp, and shuffled dates did as well less than 1 time in 1,000. It is one sell-off, so it shows what happened, not what always will.

**This is why owning the late bonds lost money.** A portfolio that was long lateness and neutral on tenant risk lost 6.2 points per $100 on each side from July to December, even after its extra income. Lateness behaves like a risk whose price can jump, not like free yield.

## I tried to break it

- **Is it debt?** Partly, perhaps. With both in the model, delay falls to 149bp, with a 90% range of 26 to 237bp.
- **Is it the credit rating?** No. Ratings alone explain 4% of the differences.
- **Is it my dates?** The latest dates any source gives five sites cost 153bp a year, against 148bp.
- **Is it one fund's prices?** No. Two other managers' prices for 14 of the bonds give 147bp.
- **Is it one owner or tenant?** No. Leaving any one out gives 129 to 182bp.
- **Is it luck?** Shuffling the finish dates matched the result 1 time in 10,000.
- **Did I pick a lucky version?** I ran 280. Delay costs money in 277 of them.

![Trying to break it](charts/12_stress_tests.png)

## Where could the edge be?

I tested nine ideas. Most fail, and the failures are the useful part.

| Idea | Result |
|---|---|
| Own late bonds and collect the extra yield | **Fails.** Lost 6.2 points in under five months |
| Sell when a slip is announced | **Fails.** Three slips, and none widened as predicted |
| Watch each bond as its own dates move | **Not shown.** The answer could be anything from -368 to +72bp a year |
| Follow the tenant's credit into its landlord's bonds | **Fails.** Last month's move says nothing about next month's |
| Buy recent winners, sell recent losers | **Fails after costs.** +2.4 points before, -3.6 after |
| Count only the megawatts still to come | **No clear gain.** Better in one version, worse in the other |
| Use the model on long-dated, investment-grade bonds | **Fails.** They pay 123 to 402bp less than it says |
| Compare promised build times with real ones | **Promising.** Few sites open as fast as some of these promise |
| Know about a slip three months early | **Small.** Worth 1.2 to 2.1 points, before about 1 point of costs |

**So the best lead is spotting slips early, and it is thinner than it sounds.** Even perfect warning of a three-month slip would leave about 0.2 to 1.1 points after costs. It would need to be a long slip, or a bond that is cheap to trade.

**Real building times are the best early warning I found.** Across 79 US sites tracked by Epoch AI, half took 29 months or longer from first ground work to first power. At the 17 built by landlords it was 21. Barber Lake first promised about 12 months and has since slipped to early 2027. Abernathy, due on 31 December, promised 13. By that age, about 1 in 4 landlord sites had power.

## The result that cuts against me

If lateness costs money, a bond should fall when its site slips. In the three cases I can test, none did: WULF, Cipher and Edged tightened 21 to 54bp against other bonds, when the model said 37 to 128bp wider. So the model explains why bonds differ from each other, not how a price reacts to a new date.

Edged widened 249bp in the two months *before* its delay was announced. That is one case, but it is why I looked at early warning.

## Is the price fair?

**At normal recovery rates, investors are paid as if about 15 in 100 of these sites will fail.** [JLL](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf) found 57% of data-centre projects ran three months late or more in 2025, but late is not lost. That looks generous, not proven: if a failed site were worth only 45, the price would cover just 8 failures in 100.

## What should happen next

I fixed a price forecast for every bond on 23 December, before collecting any later price. **By 30 June 2027, a site that slips six months should typically cost its bond 2.3 to 3.9 points against one that stays on schedule.**

![What should happen next](charts/13_forecast.png)

The [pass or fail rule](PREREGISTRATION.md) is already written. If the finding is right, the test should pass about 8 times in 10 or more. If lateness does not matter, it should pass about 1 time in 10.

## The trade: none yet

I tested six ideas and none makes money on average after costs. The closest is Oracle's landlord against CoreWeave's. I would do it if the gap moved about 60bp in its favour. [TRADES.md](TRADES.md) has the numbers and the two trades I withdrew.

![The closest trade](charts/07_trade.png)

## Who else has looked at this

I was not the first to link lateness to these spreads. Morgan Stanley's research, as reported in the press, points to weak tenants and long building times. [Charon's Ledger](https://creditinvesting.substack.com/p/how-to-trade-the-ai-boom-in-credit) scored project debt by judgement in December and found spreads tracked delivery more closely than the payer. What I add is a cost per year from actual dates, tested on bonds the model had not used. I have not found that elsewhere.

## Limits

- Prices are fund valuations, not trades, and several finish dates are estimates.
- Both versions were built after seeing 17 of the prices. The five-bond test is the only one on other bonds.
- Autumn 2026 is one sell-off.

[DETAILS.md](DETAILS.md) has every check, the full results, the data sources and how to run it. [PREREGISTRATION.md](PREREGISTRATION.md) has the rules I fixed in advance.

Student research, not investment advice.
