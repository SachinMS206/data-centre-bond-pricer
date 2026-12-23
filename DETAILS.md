# Tenant spread: the full results

The short version is in [README.md](README.md). This page has every check, result and limit.

AI data centres are being built with bonds that rely on one tenant each. This project prices 28 of them, about $118bn, across Nvidia, Microsoft, Google, Amazon, Meta, Oracle and CoreWeave.

## The test on five bonds it was not fitted on

Rules first, in [PREREGISTRATION.md](PREREGISTRATION.md). The test came in two rounds. I first said Zenith Arc, SE Cosmos and Raylan were the only unused single-site bonds in seven State Street funds. That was wrong: my name search missed DDC 01 and Yondr. I corrected the list and fixed their inputs before running the model on them, then read every secured bond in those files due in 2030 or later by eye. I had already seen all five prices, though not what the model made of them.

| Bond | Tenant | Pays | Tenant and delay | With debt | Average of others |
|---|---|---|---|---|---|
| Zenith Arc | Jane Street | 773bp | 710bp | 661bp | 451bp |
| SE Cosmos | SoftBank | 596bp | 593bp | 741bp | 451bp |
| Raylan | Anthropic, Google-backed | 552bp | 569bp | 505bp | 451bp |
| DDC 01 | CoreWeave | 795bp | 536bp | 648bp | 451bp |
| Yondr JK 1 | Oracle | 616bp | 793bp | 714bp | 451bp |
| **Average miss, all five** | | | **104bp** | **110bp** | **215bp** |
| First three only | | | 28bp | 101bp | 189bp |
| Last two only | | | 218bp | 123bp | 254bp |

Using the tenant alone missed by 203bp on all five, and beat the tenant-and-delay version on the last two (196bp against 218bp). The debt version did worst on SE Cosmos, which has heavy debt but whose rent starts on a fixed date even if the site is late. Counting that as no delay would bring the debt version to 589bp, but I only noticed it while collecting the terms, so it does not count.

**Weak inputs.** Yondr's finish date is known only as 2028, so the rule used the end of the year. With mid-2028, tenant and delay gives 663bp, much closer to the 616bp it pays. Finishing DDC 01 three months later gives 601bp, and using a developer's late-2027 date gives 686bp. Both are still well short of 795bp. An earlier version of the model had already priced DDC 01's September sale (listed there as Digital Drive), so it was not wholly new to the project. I first entered CoreWeave's 1,194bp swap for it, then corrected that to the 965bp used for every other CoreWeave bond. The correction made the miss larger. Yondr's tenant comes from a press summary, and Jane Street's own spread dates from August.

**Fitted to all 22 bonds**, reported only:

| Model | A year of delay (90% range) | $1m more debt per MW (90% range) | Fit | Miss on a bond left out |
|---|---|---|---|---|
| Average only | – | – | – | 178bp |
| Tenant only | – | – | 22% | 168bp |
| Tenant and delay | 229bp (168 to 300) | – | 70% | 106bp |
| Tenant and debt | – | 33bp (24 to 47) | 68% | 113bp |
| Tenant, delay and debt | 148bp (80 to 223) | 20bp (9 to 31) | 81% | 91bp |

**Does the tenant matter more when a site is further from opening?** Press reports of Morgan Stanley's research say so. I could not confirm it: the effect could be positive or negative, and adding it made misses on left-out bonds worse (98bp against 91bp).

## Harder tests on all 22 bonds

These use the model with debt, fitted to all 22 bonds (`study/late.py`). They were run after seeing the results above.

| Test | A year of delay |
|---|---|
| Main result | 148bp (90% range 80 to 223) |
| Resampling whole owners, not single bonds | 90% range 75 to 218 |
| ComputeCo 3 finishing in December 2027 | 132bp |
| ComputeCo 2 in November 2027 | 155bp |
| ComputeCo 4 in March 2028 | 145bp |
| Meridian in March 2028 | 144bp |
| DDC 01 in December 2027 | 166bp |
| **All five of those late dates together** | **153bp** |
| Leaving out any one of 15 owners | 129 to 173bp |
| Leaving out any one of 8 tenants | 129 to 182bp |

- **Why those dates:** these are the five sites where I found a source later than the date I use. Each is linked in `data/late_dates.json`. My rule takes the end of the company's stated window, so ComputeCo 3 should arguably be December 2027: the latest filing says only "calendar year 2027". I left it at mid-2027, from the earlier filing, because the frozen tests use it.
- **Pricing owners and tenants the model has not seen:** it misses by 99bp for a new owner and 102bp for a new tenant. Guessing the average misses by 185bp and 192bp.
- **Debt adds little for a new tenant:** the version without it misses by 103bp.
- **Each year costs about the same.** Letting the cost bend with time did not improve the fit.

**Other managers' prices.** My December prices come from State Street funds. First Trust and Capital Group publish holdings for the same day, 21 December, covering 14 of the 22 bonds (`data/second_prices.csv`, `study/second_look.py`). Their prices are typically 0.12 points from mine and never more than 0.19. Using them, a year of delay costs 147bp. Funds often buy prices from the same suppliers, so this rules out a mistake at one fund, not a shared mistake.

**Satellite-based dates.** [Epoch AI](https://epoch.ai/data/ai-data-centers) tracks five of the sites using satellite images, permits and company statements. Its dates are within two months of mine, and using them gives 147bp. For three of the five it mostly follows the company's own schedule. For Lake Mariner and Barber Lake it judged progress from images and moved the date about three months later than the company's first target. It has ComputeCo 3 finishing in June 2027, which supports the date I kept. Data: Epoch AI, "AI data centers", CC BY 4.0.

**Is the price fair?** The average unfinished site has 0.9 years to go. With debt included, lateness takes 4.6 points off its bond, or 7.3 points without. At Moody's 70% recovery, that pays for 15 or 24 failures in every 100 sites. JLL found 57% of data-centre projects delayed by three months or more in 2025, so 27% or 43% of late sites would have to fail. Sightline Climate counted 26% of 2025 projects delayed, which would need 60% or 94% of late sites to fail. Recovery is the weak point. S&P's own estimate for DDC 01 is 75%, but [one analyst](https://www.groundbrkr.com/p/mark-to-swap-how-the-market-is-mispricing) says S&P assumes 35% to 55% for data centres in general. At 45%, the price covers 8 or 13 failures in 100. Some of the price is also pay for bonds that are hard to sell.

**An outside check on size.** On 8 October Barclays, quoted in an [industry primer](https://www.crefc.org/common/uploaded%20files/Research/CREFC_Data_Center_Primer_Second_Edition_Nov2026.pdf), put ComputeCo 2 about 140bp above a loan on a finished site and called that generous pay for construction risk. Spread over the time left, that is about 120bp a year if the site finishes in November 2027, or about 290bp if it finishes in March. My range sits inside that. It is a rough check, because the tenants and structures differ.

**An outside check on the prices.** Reuters, using LSEG data, [found](https://privateequitywire.com/news/ai-debt-selloff-hits-data-centre-bonds-harder-than-cloud-and-chipmaker-debt) data-centre project spreads had widened by a median of 118bp in the three months to early December. Mine widened by a median of 88bp from 31 August to 21 December, on 15 bonds. The direction agrees, but the bonds and dates differ.

## When sites slip

**Three announced slips** (`study/slips.py`). For each, I took the bond's spread change over the month-ends around the news, then removed what the other bonds' moves say it should have done, given its tenant and years left. The leftover was −30bp for WULF, −21bp for Cipher and −54bp for Edged. The model says they should have widened. Cipher's tenant had asked for the changes and its lease was later extended to 20 years, so that slip may not have been bad news. For Cipher, WULF and Black Pearl, the earlier results use the later dates throughout, so their summer delay numbers know more than the market did. The December results are not affected.

**Developers' record.** Ten promises with a clear original date:

| Developer | What | Promised | Delivered |
|---|---|---|---|
| Galaxy | Helios first phase, 133 MW | June 2026 | June 2026 |
| Applied Digital | Ellendale first building, 100 MW | Q4 2025 | November 2025 |
| Applied Digital | Ellendale second building, 150 MW | June 2026 | 1 October 2026 |
| TeraWulf | Lake Mariner CB-3, 42 MW | mid-May 2026 | July 2026 |
| TeraWulf | Lake Mariner CB-4, 168 MW | Q3 2026 | 16 December 2026 |
| TeraWulf | Lake Mariner CB-5, 168 MW | Q4 2026 | Q1 2027 (now targeted) |
| Cipher | Barber Lake, 300 MW gross | September 2026 | Q1 2027 (now targeted) |
| Cipher | Black Pearl, first halls | October 2026 | August 2026 |
| Core Scientific | 250 MW billing for CoreWeave | December 2025 | after 2 March 2026 |
| Edged | Chicago site, 72 MW | late 2027 | Q2 2028 (now targeted) |

Seven slipped by 30 days or more, by about 90 days in the typical case. This is my own list and may miss promises that were kept. A larger count by [Delivery Dates Report](https://deliverydates.substack.com/p/79-promises-whose-dates-have-already) covers 79 dates at bitcoin miners and AI data centres: 31 slipped, and those delivered late were typically 62 days late.

**Chance of slipping,** fixed on 23 December 2026. Each mixes the developer's own record with the outside 39% rate, which counts as three promises:

| Site | Due | Chance it slips 30 days or more |
|---|---|---|
| Flash Compute | 31 December 2026 | 70% |
| WULF Compute | 31 March 2027 | 70% |
| Core Scientific | 30 June 2027 | 54% |
| Cipher Compute | 31 March 2027 | 44% |
| Black Pearl Compute | 31 March 2027 | 44% |
| Stingray Compute | 1 May 2027 | 44% |
| APLD ComputeCo 2 | 31 March 2027 | 44% |
| APLD ComputeCo 3 | 30 June 2027 | 44% |
| DDC 01 | 31 May 2027 | 39% |

These use track record only, not building progress, so Flash's 70% leans on TeraWulf, which has since sold its share.

**Elk Grove is not finished.** I had it done in August 2026. [Trade press](https://www.lowvoltagenation.com/datacenters/prime-ord01-01-coreweave-ai-data-center-3ec00a) citing S&P says only three of six halls were running in May, the last two were due in December 2026, and full power depends on a substation due in mid-2027. Using December leaves the cost of delay at 149bp, and mid-2027 gives 153bp. The frozen tests keep the old date.

## The forward test: prices for 30 June 2027

Fixed on 23 December 2026 from 21 December prices (`study/forecast.py`). Each range uses the two frozen costs of delay, 149bp and 257bp a year. Rates and everything else are held still, so these are conditional prices, not a market forecast.

| Bond | Site due | Price now | On schedule | Slips six months |
|---|---|---|---|---|
| Flash Compute (Abernathy) | 2026-12-31 | 98.3 | 98.5 to 98.6 | 98.5 to 98.5 |
| APLD ComputeCo 2 | 2027-03-31 | 91.7 | 93.8 to 94.6 | 92.5 to 92.6 |
| Black Pearl Compute | 2027-03-31 | 99.2 | 100.4 to 101.3 | 99.3 to 99.3 |
| Cipher Compute (Barber Lake) | 2027-03-31 | 100.9 | 101.8 to 102.6 | 100.8 to 100.9 |
| WULF Compute (Lake Mariner) | 2027-03-31 | 101.5 | 102.4 to 103.2 | 101.4 to 101.5 |
| Stingray Compute | 2027-05-01 | 96.3 | 98.3 to 99.5 | 96.7 to 96.7 |
| DDC 01 (Virginia) | 2027-05-31 | 86.5 | 89.7 to 91.1 | 87.6 to 87.7 |
| APLD ComputeCo 3 | 2027-06-30 | 91.5 | 94.7 to 96.6 | 92.3 to 92.4 |
| Core Scientific Finance I | 2027-06-30 | 93.4 | 96.3 to 97.8 | 94.0 to 94.0 |
| APLD ComputeCo 4 | 2027-09-30 | 99.3 | 102.2 to 104.3 | 99.4 to 99.5 |
| Meridian Arc (Indiana) | 2027-12-31 | 91.1 | 94.4 to 96.2 | 92.0 to 92.0 |
| SE Cosmos (Austin) | 2027-12-31 | 93.3 | 96.4 to 98.3 | 94.0 to 94.1 |
| Galaxy Helios II | 2028-02-29 | 88.7 | 92.0 to 93.7 | 89.7 to 89.8 |
| CSDC Finance I (Sandersville) | 2028-03-31 | 99.5 | 102.4 to 104.5 | 99.6 to 99.7 |
| Fleet Peru Ridge | 2028-04-30 | 81.7 | 85.7 to 87.3 | 83.4 to 83.5 |
| Raylan (Kentucky) | 2028-05-31 | 99.8 | 102.7 to 104.8 | 99.8 to 99.9 |
| Edged Compute (Chicago and Atlanta) | 2028-06-30 | 84.8 | 88.5 to 90.1 | 86.2 to 86.3 |
| Fleet South Valley | 2028-06-30 | 81.3 | 85.3 to 86.9 | 83.2 to 83.2 |
| Zenith Arc (Oklahoma) | 2028-09-30 | 86.9 | 90.4 to 92.2 | 88.0 to 88.1 |
| Yondr JK 1 (Virginia) | 2028-12-31 | 85.6 | 89.3 to 91.1 | 87.0 to 87.1 |

Most prices rise even with a slip, because bonds bought below 100 move towards it. Flash barely changes, since a six-month slip would still have it finished by about 30 June. ComputeCo 4 can also be repaid at about 95.9 if Louisiana has not approved its power by then. The rule for judging this is in [PREREGISTRATION.md](PREREGISTRATION.md).

## With debt added


**spread = 213bp + 0.29 × the tenant's own spread + 149bp × years until finished + 22bp × debt per megawatt above $10.75m**

| Model, 21 December, 17 bonds | A year of delay | $1m more debt per MW | Fit | Average miss on a bond left out |
|---|---|---|---|---|
| Average spread only | – | – | – | 170bp |
| Tenant and delay | 257bp | – | 74% | 106bp |
| Tenant and debt | – | 35bp | 75% | 102bp |
| **Tenant, delay and debt** | **149bp** | **22bp** | **84%** | **81bp** |
| The same, with contract dates for the Nvidia sites | 135bp | 7bp | 84% | 82bp |

- **Lateness and debt overlap.** Their correlation is 0.67, so 17 bonds cannot separate them cleanly. The 90% ranges are 26 to 237bp for delay and 8 to 33bp for debt.
- **Debt became important only in December.** On the four earlier dates, tenant and delay together beat tenant and debt together. Allowing for debt, a year of delay cost 123, 79, 98 and 161bp on those dates, then 149bp. So it has risen since August but has not tripled.
- **Without the two Nvidia bonds** the full version gives 154bp for delay and 11bp for debt.
- **280 versions:** builder or contract dates, five sets of bonds, five controls, two spread measures, two weightings and two ways of fitting. Delay costs money in 277 and more than 100bp in 260. The middle result is 221bp. The three that fail all use contract dates and debt, and give outliers less weight.
- **Credit ratings do not explain it.** The 17 bonds sit between BB+ and BB-. Ratings alone explain 4% of the differences and miss by 176bp, worse than guessing the average. The two Nvidia bonds average between BB+ and BB and pay 707bp, while the other 15 average about BB- and pay 417bp. Added to the full model, ratings cut the cost of delay only to 143bp and make the average miss slightly worse, 84bp against 81bp. Some ratings are from the sale and may have changed (`data/ratings.json`).
- **Above the historical record.** Moody's found that about 1.4% of project loans defaulted in each of their first three years, and those failing during construction recovered 70%. At that recovery, 149bp fits about one site in 20 failing every year, close to four times the record. Investors always charge more than average losses, so this shows fear in the price. It does not prove the price is wrong.

This is version 5. It was found on 22 December, after seeing every price here, and it roughly tied with the simpler version on the five test bonds.

## The simpler version, which won the test

Most of the work below was done first, with three numbers and no debt:

**spread = 176bp + 0.26 × the tenant's own spread + 257bp × years until finished**

The 90% ranges are 104 to 242, 0.17 to 0.36 and 161 to 352. It counts some of the effect of debt as delay, so read its delay figures as delay and debt together. That affects the implied finish dates, the split of losses and the dollar shocks. A six-month slip costs $1.6bn on this version and about $0.9bn on the fuller one. I kept it because the live predictions were fixed on it.

Pricing each bond from the other 16 misses by 3.5 points on average. Guessing the average spread misses by 5.5.

## The most important warning

**The bonds this model calls cheap have not been good buys.** I ranked the bonds on each earlier date, using only that day's prices, and measured what happened next.

| Period | Cheapest third returned | Dearest third returned |
|---|---|---|
| August | -0.6% | -0.3% |
| September | -1.6% | -1.2% |
| October | -0.2% | -0.4% |
| 1 November to 21 December | -3.0% | +0.7% |

Cheap lost in three of four periods. Adding debt to the ranking does not rescue it: cheap still fell short in three of four, once by a hair. When a bond pays more than the model says, the market has usually known something. So I use the gap as a question to investigate, not a signal to buy. That is a large part of why there is no trade below.

## When can the tenant walk away?

Most leases let the tenant leave if the building is late enough. Usually the date is blacked out or the lease is not filed. These are the five I could find.

| Bond | Tenant | Builder's target | Date the price implies | Tenant may leave | Bond matures |
|---|---|---|---|---|---|
| Peru Ridge | Nvidia | Apr 2028 | May 2029 | 26 Apr 2032 | May 2031 |
| South Valley | Nvidia | Jun 2028 | Jan 2029 | 31 Mar 2031 | Mar 2031 |
| Galaxy | CoreWeave | Feb 2028 | Sep 2028 | about Aug 2028 | Aug 2031 |
| Edged | CoreWeave | Jun 2028 | Jan 2028 | about Dec 2028 | Apr 2031 |
| WULF | Fluidstack, backed by Google | Mar 2027 | Feb 2027 | about Sep 2027 | Oct 2030 |

- **Two different risks share one price.** At Galaxy, six months of delay could cost the tenant itself. Nvidia's exits fall 30 days and almost a year after its bonds mature, so whoever refinances them takes on that risk.
- **Galaxy is priced close to its exit date.** The gap is one month, and the reading is off by about six months on average, so I would not lean on it.
- **Builders' targets run ahead of the contracts.** S&P gives 26 April 2029 for Peru Ridge's first 100 MW, close to the May 2029 its price implies. Using contract deadlines for full delivery at both Nvidia sites, a year of delay costs 161bp instead of 257bp, and the fit improves from 74% to 84%. The rise survives: 51bp on 31 August, 87bp on 31 October, 161bp on 21 December. At 161bp, the historical comparison is about one site in 18 failing each year, not one in 12.
- **Once debt is included, the choice of dates barely matters:** 149bp with builders' targets, 135bp with contract deadlines. I found contract dates for only two of the 17 bonds, and Peru Ridge's is the earliest it could be.

`data/exits.json` has each source and marks every estimate. The S&P page would only load as a search extract, so check it before quoting it.

## What finish date is the market expecting?

Turned around, a bond's price implies when its site will open. On 21 December the market priced Peru Ridge about 12 months behind its April 2028 guidance, and South Valley and Galaxy about 7.

On 31 October it priced Edged about 12 months late, the most of any bond. On 25 November rating agencies confirmed its Chicago site had slipped. That is one case, and the news may have reached bondholders earlier. The reading is typically off by about six months, because it treats everything the model misses as lateness.

## The desk view

- **Where the losses came from.** Fifteen bonds lost $2.2bn between 31 August and 21 December. About $1.4bn was the price of delay, $0.4bn tenants' credit and $0.4bn rates and time. The base premium gave back $0.3bn, and $0.2bn is unexplained.
- **Who owns them.** 585 US funds report $9.7bn, about a quarter of the bonds. 327 of them own five or more, and 90% of the Nvidia bonds they hold sit with funds that also own CoreWeave landlords. Trouble at CoreWeave can reach Nvidia's bonds through selling alone.
- **Short sellers were in the wrong bonds.** Funds must report bonds they have lent, usually to someone selling short. At the end of August, the four bonds that later fell most (Peru Ridge, South Valley, Edged and Galaxy) had none lent out by the funds that reported, though the biggest lenders owned $456m of them. Black Pearl, Cipher and Stingray were heavily lent and barely moved or tightened. Dealers also borrow bonds to settle trades, so this is a proxy.
- **No sign of forced selling up to September.** The 402 funds reporting for September took in $10.3bn over three months. Among 332 funds that reported in both June and September, holdings of Peru Ridge rose 6%, while Meridian and ComputeCo 2 were cut by 21%. Most of the price fall came after September, and those filings are not out yet.
- **How long the cash lasts.** Once a site is finished, its reserve usually covers six months of payments. The six Applied Digital, Core Scientific and Galaxy contracts also give six months to replace a lost tenant. The money and the deadline run out together.
- **The 2030 and 2031 wall.** All 17 bonds come due between October 2030 and December 2031, with 83% of the debt still owed: $35.0bn, of which $15.4bn falls in one quarter, Q2 2031.
- **Who could refinance.** At today's yields, rent after costs would cover interest on the debt left at 12 of the 14 sites with known rent. **The two that fail are Nvidia's**, at 0.89 and 0.92 times. That is the best reason I have found for an Nvidia-backed bond trading near 82. It is close: with no running costs at all, they would sit at about 0.99 and 1.02.
- **What you would get back.** Peru Ridge owes $23.0m for each megawatt and South Valley $19.0m, against $5.6m to $13.5m elsewhere. At a sale value of $10m a megawatt, Peru Ridge returns 43 and Galaxy 74.
- **Power may be the next thing priced.** On 21 December, missing grid power added 91bp a year (90% range 21 to 125) on top of the building date. Before that it added little. Without the two Nevada bonds it is 42bp, so this is a lead, not a finding.

Rent is assumed to rise 3% a year and leave 90% after costs (80% for Core Scientific).

## The run sheet

`study/sheet.csv` lists each bond the way a desk would see it: yield, spread, dollars lost per 1bp, six-month carry and cushion. Cushion is how far the spread can rise in six months before the income stops covering the loss.

**Four bonds used up more than six months of cushion in seven weeks.** Between 31 October and 21 December, spreads rose 228bp at Peru Ridge against a cushion of 114bp, 179bp at South Valley against 109bp, 115bp at APLD ComputeCo 2 against 77bp, and 102bp at Elk Grove against 80bp. High income did not protect holders from delay.

## What could go wrong, in dollars

The 17 bonds have a face value of $42bn. If the three numbers are right:

| Shock | Holders lose |
|---|---|
| Every unfinished site slips six months | $1.6bn |
| A year of delay costs twice as much | $2.6bn |
| CoreWeave's spread rises 500bp | $0.5bn |
| All three, and other tenants +50bp | $5.9bn |
| CoreWeave defaults and its six landlord bonds fall to 60 | $4.2bn |

If delay went back to its August price, they would gain $2.0bn.

## How fast could you sell?

Data-centre high-yield bonds traded about $92bn from January to September 2026, against $46bn outstanding (Barclays and TRACE figures in the CREFC Data Center Primer, November 2026). That is about 1.1% of the bonds a day. At a tenth of average volume, $10m would take 4 days in ComputeCo 2, 6 in ComputeCo 3 and 2 in Peru Ridge. This is an average across the market in a busy year, not a count for each bond, and volume can vanish under stress.

## The trade: none yet

I tested six ideas, and none makes money on average after trading costs. The closest is Oracle's landlord against CoreWeave's: two Applied Digital bonds that match on almost everything except the tenant, 12bp apart. It can probably be done: funds had lent out 34% of their ComputeCo 3 in August, so the bond can be borrowed. At half my assumed trading costs, the average result runs from +0.3 to -1.1 points, depending on what the site would sell for. That is still not a trade. I would act only if the gap moved about 60bp in its favour. [TRADES.md](TRADES.md) has the numbers, the two trades I withdrew and why.

## How hard I tried to break the simpler version

| Check | Cost of a year's delay |
|---|---|
| As reported, using builders' target dates | 257bp |
| Contract deadlines for the two Nvidia sites | 161bp |
| Only bonds with confirmed dates (10) | 320bp |
| Dates wrong by about three months at random | 189 to 276bp |
| Leaving out any one bond | 225 to 286bp |
| Without CoreWeave's bonds | 292bp |
| Without Nvidia's bonds | 180bp |
| CoreWeave's risk from default swaps, not its bonds | 255bp |
| Assuming the issuer repays early when that hurts holders | 262bp |
| Counting bigger bonds more | 308bp |
| Also allowing for deal size, coupon, life or a Texas site | 232 to 268bp |
| Finish dates shuffled at random | matched 6 times in 10,000 |

Eight of the spreads were also compared with an outside table from 8 December. They differ by 22bp on average.

## Can the prices be trusted?

They are fund valuations, not trades, so I tested what that could do to the answer.

- **Funds agree, but that proves less than it seems.** At the end of September, about 100 funds held a typical bond, and most of their prices sat within 0.13 points of each other. But they used only about three different prices, because funds buy them from the same few suppliers.
- **The December source is in line.** Prices since October come from one State Street fund. In June and September, its valuations and those of its sister funds were 0.05 points from the typical fund, on average.
- **Random errors barely matter.** If every price were wrong by about 1 point at random, a year of delay would still cost 233 to 281bp.
- **What would break it:** halving the cost of delay needs the unfinished bonds to be marked 3.1 points too low on average, with the latest ones furthest out. That is possible in a thin market, and only real trades would settle it.

## How the model got here

Versions 2 and 3 were tested on prices they had not seen, with the rules written first in [PREREGISTRATION.md](PREREGISTRATION.md). The rival "peer rule" moves a bond's spread by the average move of the others.

| Test, average miss in points | Model | Peer rule | No change | BB move |
|---|---|---|---|---|
| Version 2, ten bonds, autumn | **1.03** | – | 1.41 | 1.21 |
| Version 2, five new bonds | **1.90** | – | 1.93 | 1.94 |
| Version 3, six untouched bonds | **1.26** | 1.50 | 1.77 | 2.32 |
| Version 3, five newer bonds, December | 5.17 | **5.06** | 7.34 | 5.12 |
| Version 4, 21 bonds, not a clean test | **1.25** | 1.71 | 2.14 | 2.11 |

**What is proven:** version 3 passed its clean test, winning 95% of resamples, on 11 prices. **What failed:** the December check. The misses followed how late each building was, which led to version 4. **What is not proven:** versions 4 and 5 were built after seeing every price here. Its own tests are fixed and running in `live/`.

**New deals:** on four bonds priced since July, it missed the launch spread by 83bp on average, against 89bp for the plain average of other bonds. That is a tie.

## What it leaves out

- differences between guarantees
- tenants with no traded credit, such as Anthropic and Jane Street
- 2042 to 2049 bonds are priced off five-year tenant risk
- trading costs and quotes: prices are fund valuations, not trades

## Data

- **Prices:** medians of fund valuations filed with the SEC, then State Street's published holdings, checked against First Trust and Capital Group.
- **Tenant risk:** five-year default swaps from public trade reports, or the tenant's own bonds where swaps were missing.
- **Lending and fund flows:** `data/lending.csv`, from the same SEC filings, May to October 2026. Which funds report changes from month to month.
- **BB index spread:** only versions 2 and 3 use it. ICE does not allow it to be republished, so it is not here. `data/get_market.py` fetches it with your own free FRED key. Without it, the eight scripts for old versions skip themselves and everything else rebuilds.
- **Terms:** `data/bonds*.json` link each source and mark every estimate. Several finish dates are estimates, and the delay number depends on them.
- **Corrections:** an audit on 22 December fixed two finish dates and two repayment rates (`data/corrections.json`). The delay number moved from 267bp to 257bp.

## Run it

```
pip install -r requirements.txt
for f in run robustness select_model autumn_test sector_model clean_test december_new delay_model implied_dates today power new_deals stress breakeven trades desk cash holders audit ranking record sheet lending prices exits attack rating unseen late second_look forecast slips page_data charts; do python study/$f.py; done
python -m pytest
```

Student research, not investment advice. Default history: [Moody's, 1983 to 2015](https://www.almendron.com/tribuna/wp-content/uploads/2019/03/moodys-project-finance-default-study-1983-2015.pdf).
