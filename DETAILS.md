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

**Three announced slips** (`study/slips.py`). For each, I took the bond's spread change over the month-ends around the news, then removed what the other bonds' moves say it should have done, given its tenant and years left. The leftover was −30bp for WULF, −21bp for Cipher and −54bp for Edged. The model says they should have widened. Cipher's tenant had asked for the changes and its lease was later extended to 20 years, so that slip may not have been bad news. For Cipher, WULF and Black Pearl, the earlier results use the later dates throughout, so their summer delay numbers know more than the market did. The next section fixes that. The December results are not affected.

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

## Reading the sites from space

**Pictures.** `live/satellite.py` keeps the clearest Sentinel-2 picture of each month if cloud, shadow and snow cover less than 3% of the site. That gave 200 pictures of ten sites from January 2025 to December 2026. Winter snow and cloud leave gaps. Positions are in `data/site_locations.json`. I could not find Cipher's Stingray site, so it is not there.

**Readings.** `data/roofs.json` gives the last clear picture without a full roof and the first with one. The truth lies in between, and `study/roofs.py` carries both ends through.

| Building | Roof on | Opened or due | View |
|---|---|---|---|
| Ellendale building 2 | 29 April to 24 May 2026 | Opened 1 October 2026 | 4.3 to 5.1 months |
| Lake Mariner CB-4 | 13 July to 5 August 2026 | Opened 16 December 2026 | 4.4 to 5.1 months |
| Lake Mariner CB-5 | 19 October to 21 November 2026 | 31 March 2027 | Tight: 1 March to 26 April by its roof, by 3 April by its cooling units |
| Barber Lake | 6 April to 31 May 2026 | 31 March 2027 | Already slower than the finished buildings |
| Harwood building 1 | 5 November 2025 to 21 April 2026 | 31 March 2027 | Already slower than the finished buildings |
| Harwood building 2 | 5 July to 27 August 2026 | 31 March 2027 | Tight |
| Abernathy main building | 10 July to 9 August 2026 | 31 December 2026 | Tight |
| Ellendale building 3 | 8 September to 1 October 2026 | 30 June 2027 | On track |

**The check.** `study/roof_check.py` counts how much of each final roof is white in every picture, and calls it finished at 90%. It was written after the readings by eye, with that rule kept the same for every building.

| Building | By eye | Measured | What I did |
|---|---|---|---|
| Five others | – | Same dates | Kept |
| Lake Mariner CB-4 | 22 April to 25 May | 13 July to 5 August | Changed. Strips along two edges were open until August |
| Lake Mariner CB-5 | 24 September to 19 October | 19 October to 21 November | Changed, for the same reason |
| Barber Lake | 6 April to 31 May | 8 October to 12 November | Kept. The code counts a pale strip beside the building |

With the first dates, CB-5 looked likely to open between 17 April and 14 June, after the company's date. That version was on this page for a short time on 23 December.

**No roof yet.** The latest date for one at the quickest pace here, 4.3 months:

| Site | Last clear picture | Due | Roof needed by |
|---|---|---|---|
| Louisiana | 13 November 2026 | 30 September 2027 | 23 May 2027 |
| Helios phase two | 7 December 2026 | 29 February 2028 | 22 October 2027 |
| Sandersville | 11 December 2026 | 31 March 2028 | 22 November 2027 |
| Hawesville | 2 December 2026 | 31 May 2028 | 22 January 2028 |

**Limits.** Only two buildings are finished. A 10-metre picture can hide unfinished edges. Nothing inside can be seen, and nor can power. Company dates are the ones the model already used. None of this changes the slip chances fixed on 23 December.

## Can the parent keep its promise?

A completion guarantee means the parent pays if the building company runs out of money. `data/guarantees.json` links each one, and `study/guarantees.py` adds up the bill if every unfinished megawatt overran by what Cipher absorbed at Barber Lake: $359m over 207 MW, or $1.7m a megawatt.

| Parent | Promises | Unfinished MW | Bill | Its cash | Share |
|---|---|---|---|---|---|
| TeraWulf | 2 | 569 | $988m | $800m | 123% |
| Cipher Digital | 3 | 286 | $496m | $724m | 69% |
| Applied Digital | 3 | 475 | $824m | $2,950m | 28% |

- **TeraWulf's backup:** $400m of credit lines and about $530m due from selling its Abernathy share. With both, the bill is 57% of what it could raise.
- **The cash figures are not alike.** Cipher's is after paying for Barber Lake. TeraWulf's is my estimate: about $1.1bn at the parent, less $300m tied up elsewhere. Applied Digital's covers the whole group, so it is a ceiling.
- **It ignores money already set aside** inside each project, which would be used first. It also assumes every site goes wrong at once.
- **Left out:** Galaxy and SB Energy have each made one such promise, but I did not find comparable cash for the parent.

## Was lateness paid for when the bonds were sold?

`study/launch.py`, on `data/launches.csv`: 23 sales from 16 October 2025 to 16 December 2026. Spread is the five-year yield at the sale price less the five-year Treasury that day. Tenant credit is the month-end nearest the sale. Finish dates are the ones guided at the time.

**The 16 bonds sold before July 2026:**

| Test | A year of building | 90% range | Shuffled dates match |
|---|---|---|---|
| At launch, allowing for the tenant | -37bp | -85 to 15 | 36% |
| At launch, tenant and market level (CDX HY) | -47bp | -156 to -4 | 21% |
| At launch, tenant and debt | -14bp | -96 to 83 | 74% |
| Same bonds on 21 December, tenant | 226bp | 158 to 330 | under 1 in 1,000 |
| Same bonds on 21 December, tenant and debt | 140bp | 73 to 219 | under 1 in 1,000 |

**Return from launch to 21 December, interest included, for each extra year of building:**

| Allowing for | Points | 90% range | Shuffled dates match |
|---|---|---|---|
| Nothing | -10.6 | -15.4 to -6.2 | 0.2% |
| The move in the tenant's credit | -12.7 | -18.7 to -8.7 | under 1 in 1,000 |
| Tenant and debt | -8.0 | -14.8 to -3.8 | 0.1% |
| Time held | -8.0 | -12.0 to -4.0 | under 1 in 1,000 |
| Starting spread | -8.6 | -13.1 to -4.5 | 0.6% |
| All four | -5.8 | -9.7 to -2.6 | 0.2% |

- **Quickest five:** Elk Grove, ComputeCo, Stingray, Cipher and Core Scientific, 0.8 years to build on average, +3.7%. **Slowest five:** Meridian, Edged, Peru Ridge, South Valley and Yondr, 2.1 years, -10.7%.
- **Without the two Nvidia bonds,** a year of building was worth -29bp at launch and cost 10.2 points of return since.
- **Assumed prices.** South Valley, Edged, Peru Ridge, SE Cosmos and Yondr were reported with a coupon but no price, so I used 100. Trying all 3,125 mixes of 97, 98, 99, 100 and 101, a year of building was worth -55 to 18bp at launch, cost 8.7 to 11.2 points of return, and left the slowest five at -11.4% to -8.5%. On the 11 with published prices, launch pay was -41bp a year with a range too wide to say anything (-232 to 316), and the later cost was 13.8 points (shuffled dates match 5% of the time).
- **Corrected dates.** My first version used closing days for five sales. I replaced them with pricing days from company releases. Nothing changed by more than a few bp.
- **Seven sales since July** are too few to test alone. They ran from 285bp to 618bp, against 188bp to 635bp before.
- **It does not clash with the July figures above.** Those are fund valuations at the end of the month, on nine or ten bonds, and show the charge starting to appear.
- **CDX HY** comes from public swap trade reports, which start on 9 December 2025 in my data. Earlier sales use that first day's level.
- **Prices checked against** [American Compute's list](https://www.amcompute.com/gpu-debt/data-center-bonds) of 11 sales. Every row in the file has its source.

**Tenants have started paying for it.** On the last sale, Raylan, Anthropic [agreed to pay](https://investinglive.com/stocks/anthropic-to-help-pay-interest-on-5-25-billion-data-centre-bond-as-yield-nears-11/) 1.69 points of the 10.25% interest. Its site opens in 2028.

**When the cost appeared** (`study/timeline.py`), allowing for time held:

![Since launch](charts/17_since_launch.png)

| Month-end | Bonds | Points lost per extra year of building | Shuffled dates match |
|---|---|---|---|
| 2026-04-30 | 7 | 3.8 | 18% |
| 2026-05-31 | 7 | 4.8 | 7% |
| 2026-06-30 | 8 | 4.3 | 9% |
| 2026-07-31 | 8 | 6.6 | 1.9% |
| 2026-08-31 | 14 | 5.7 | 0.2% |
| 2026-09-30 | 14 | 6.5 | under 1 in 1,000 |
| 2026-10-31 | 14 | 8.1 | under 1 in 1,000 |
| 2026-12-21 | 16 | 8.0 | under 1 in 1,000 |

So the cost was clear by the end of August, before most of the autumn fall. The early months have only two slow bonds, both Nvidia's, so read them lightly.

**What the free wait was worth.** The 16 bonds have a face value of $36bn. At the 114bp a year the simulation says covers losses, buyers went without about $2.4bn of value at launch. At December's price of delay it is $3.1bn.

**Why it matters next year.** JPMorgan [expects](https://en.sedaily.com/world/2026/12/22/ai-data-center-bond-sales-set-to-jump-fivefold-in-2027) sales of data-centre and chip bonds to rise from $43bn in 2026 to $225bn in 2027.

## What should lateness cost?

`study/theory.py` simulates each site 20,000 times without looking at its bond's price. On each path:

1. **The tenant defaults** at the rate its own swaps imply. Half the time the lease is lost.
2. **The building fails** before it is finished, at 1.4% a year, Moody's record for project loans, recovering at least 70%.
3. **The tenant leaves** once the site is late enough. I use the real limit where it is public and 270 days elsewhere. Half the time it goes and is not replaced.
4. **The bond comes due** before the site is finished.
5. **Nobody refinances it,** because rent would not cover a new loan. Every site gets the same yield: the five-year Treasury plus the average spread these bonds had been sold at by that day.

A lost site is worth $10m a megawatt finished and half that for work in progress, plus building money not yet spent. Everything is discounted at risk-free rates, so the answer is the extra coupon that covers expected losses, with nothing added for taking risk.

| Changing one assumption | Fair cost of a year's delay |
|---|---|
| **As built** | **114bp** |
| A megawatt sells for $7m, or $13m | 128bp, 96bp |
| Work in progress sells for a quarter, or three quarters | 168bp, 66bp |
| Tenants always leave when allowed, or never | 160bp, 76bp |
| Buildings fail three times as often, or never | 125bp, 109bp |
| A defaulting tenant keeps its lease 75% of the time, or 25% | 115bp, 113bp |
| **Sites slip like the 79 promises in my records** | **16bp** |
| 32 mixes of the first five | 36 to 267bp |

- **The slip record matters most.** The industry figure (nine in ten late, by 34% on average) comes from [Foresight](https://www.fierce-network.com/cloud/optimism-could-kill-data-center-boom), which sells scheduling software and gave no sample size. My own records say 39% slip, typically by 62 days. Those are dates promised close to delivery, so they should slip less.
- **Pay above expected losses:** bonds pay 500bp on average. The simulation says 225bp covers losses, or 125bp on my records. The rest is pay for risk, for bonds that are hard to sell, or for something I have missed.
- **It does not prove these bonds are cheap.** Earlier "cheap" signals here failed. This one has worked on past prices so far (next section).
- **Three mistakes I caught:** until 24 December the refinancing step used each bond's own yield, so the simulation did see something of its price. One yield for every site moved the answer from 111 to 114bp. My first version also forgot that unspent building money is still there when a site fails, which gave 171bp instead of 111bp. And it counted being repaid early in full as a loss. A test that a site worth plenty should lose nothing found that one.

## A trade from the simulation

`study/strategy.py`. On each month-end the simulation is rerun with what was known that day: finish dates, tenant swaps, Treasury yields and past sale spreads. Each bond's spread is divided by the spread that covers its expected losses. Buy the top third, sell the bottom third, in equal amounts, and hold to the next month-end. Returns are measured above a riskless bond with the same payments, so interest rates do not decide the result. Prices are in `data/history.csv`, mostly the median of many funds.

| From | To | Bonds | Before costs | After costs |
|---|---|---|---|---|
| 31 March | 30 April | 7 | +3.6 | +2.5 |
| 30 April | 31 May | 10 | +0.1 | -0.9 |
| 31 May | 30 June | 10 | +0.8 | +0.7 |
| 30 June | 31 July | 14 | +2.3 | +1.7 |
| 31 July | 31 August | 16 | +0.1 | -0.5 |
| 31 August | 30 September | 17 | +1.3 | +1.3 |
| 30 September | 31 October | 18 | +0.2 | -0.4 |
| 31 October | 21 December | 18 | +3.2 | +2.2 |
| **All** | | | **+11.6** | **+6.7** |

| Check | Won | Before costs | After costs |
|---|---|---|---|
| Keep a bond until it crosses the middle of the list | 6 of 8 | +9.9 | +5.7 |
| Top and bottom quarter, or half | 6, 7 of 8 | +13.1, +9.1 | +7.8, +4.5 |
| Signal a month old | 7 of 7 | +10.0 | +5.1 |
| Without Nvidia's landlords | 7 of 8 | +9.5 | +3.8 |
| Without CoreWeave's landlords | 8 of 8 | +9.8 | +5.4 |
| Without Google's landlords | 6 of 7 | +7.8 | +3.5 |
| Without any one bond, worst case | | +8.6 | +3.7 |
| Sites slip like the 79 promises | 8 of 8 | +13.2 | +7.0 |
| No refinancing risk | 5 of 8 | +4.8 | 0.0 |
| 32 mixes of assumptions, average (range) | | +9.5 (3.9 to 15.0) | +4.2 (-1.1 to 9.0) |
| The same 32 without Nvidia, average (range) | | +6.7 (-0.9 to 10.4) | +0.8 (-6.8 to 5.2) |

- **How sure is it?** Eight months is short. The average month is 2.9 times its standard error before costs and 1.8 times after, so after costs it is not firm.
- **Luck.** I sorted the bonds nine ways: by expected loss, pay per loss, extra pay, lateness, debt, tenant, spread, price and last month's move. I then gave bonds each other's returns 20,000 times. The best of the nine matched this trade 0.13% of the time. That does not cover choices I made inside the simulation.
- **Simpler sorts did well too.** Selling the latest sites made 11.2 points before costs and selling the most indebted 11.9. Without Nvidia, both were close to zero after costs. Sorting by expected loss alone made 13.5.
- **It does not follow the market.** For each point the average bond moved, the trade moved 0.04.
- **Shares do not help.** A landlord's share price moves with its bonds in the same month, but last month's share move said almost nothing about the next month's bond return (my own check, with share prices I cannot republish). That makes shares a possible hedge, not a warning.
- **Buying at launch and selling at month-end** made about 0.7 points on average over 19 sales, or 0.2 after paying half a point to sell. That is too small and too uncertain to count on, and it needs an allocation.

**Early repayment is a small extra.** At 21 December prices, ComputeCo 2 would earn about 17% a year if it were repaid on its first possible date in March 2028, and ComputeCo 3 about 16% in June 2028. But that needs a new loan costing less than their coupons of 6.75% and 7%, and recent sales have cost far more.

## One estimate from eight models

`study/bayes.py` fits every mix of tenant, delay and debt to the 22 bonds and weighs each by its BIC, which charges for extra inputs. All three together get 95% of the weight, tenant and delay 3%, tenant and debt 2%. Drawing from all eight, a year of delay costs 149bp (90% range 69 to 229), with a 98% chance of being above zero and 86% of being above 100bp. Leaving each bond out in turn, the average miss is 93bp, and 17 of 22 land inside their 80% range.

## Allowing for how much I tried

Eight results here have a luck test. Using the Benjamini and Hochberg method, which allows for trying many ideas, six survive (`study/scorecard.py`): the simulation's trade, late sites pay more in December, later sites widened more this autumn (two versions), and longer builds had returned less by August and by December. Momentum fails. So does any claim that late sites paid more at launch, which is the point.

## Is the pricing code right?

`study/crosscheck.py` hands the same payments and rates to QuantLib. Its spreads match mine on all 22 bonds to within 0.6bp, and the payment dates it builds from the terms match on all 22. The gap comes from rounding dates to whole days.

## Do riskier bonds simply fall more?

![Later sites widened more](charts/14_later_rose_more.png)

Partly. On the same 15 bonds, each year left added about 114bp between August and December after allowing for the tenant and debt. Leaving out any one bond gives 97 to 131bp, and leaving out both Nvidia bonds gives 107bp. Adding the bond's own spread on 31 August cuts that to 71bp (39 to 93bp leaving out any one bond, matched by shuffled dates 0.2% of the time). From 30 September the effect disappears once starting spread is counted, so most of the repricing I can pin on lateness came in September.

**Other things that could stand in for lateness** on 21 December, added to the version with debt on 22 bonds: average life takes a year of delay from 148bp to 142bp, coupon to 138bp, deal size to 140bp, and all three to 130bp.

**Completion guarantees do not explain it.** The owners of WULF, Applied Digital, Galaxy, SE Cosmos and Raylan all promise to fund the building if money runs short. They are close to standard, so they cannot separate these bonds, and at Raylan [the promise does not cover](https://files.media.anthropocenefii.org/dotorg/prod/media/documents/aff6bc6c41/AFII_TeraWulf.pdf) a tenant leaving over delay.

## Nine places an edge could be

Run on 23 December 2026 after seeing every price (`study/edges.py`). With nine tries, one good-looking result by luck would be normal.

1. **The same bonds over time, using only dates known then.** The earlier tables use some finish dates that were announced later. Here Cipher, WULF, Black Pearl and Elk Grove use the date known on each day (`data/known_dates.json`). Comparing each bond only with itself, a year of delay costs -96bp (90% range -368 to 72). That is no evidence either way: time passes at the same speed for every bond, so only a few date changes can answer it.
2. **The cost of delay without hindsight.** With debt counted, it was 118, 88, 109, 171 and 150bp on the five dates from 31 July to 21 December.
3. **Did the price of lateness rise on the same bonds?** Yes. From 31 August, each year left added 114bp on 15 bonds (97 to 131bp leaving out any one, 107bp without both Nvidia bonds, matched by shuffled dates 4 times in 10,000). From 31 July it added 128bp on 9 bonds. From 30 September it added 52bp, which shuffled dates match 10% of the time. Leaving debt out makes all three larger.
4. **A portfolio that owns only lateness.** Long $1 and short $1, no net tenant risk, rebuilt on each date. It lost 0.6, 0.7, 1.7 and 3.2 points in the four periods, 6.2 in all, before trading costs and including income.
5. **Counting only undelivered megawatts** (`data/delivered.json`). The miss on a left-out bond goes from 106 to 102bp without debt and from 91 to 97bp with it. No clear gain, so the simpler rule stays.
6. **Momentum.** A bond that widened 10bp more than the rest widened 5bp more the next month. Large studies do find [momentum in junk bonds](https://www.fdic.gov/analysis/cfr/working-papers/2010/2010-04.pdf). But shuffled moves match this 18% of the time, fund prices that lag would cause the same pattern, and buying the best third against the worst made 2.4 points before costs and lost 3.6 after.
7. **Tenant first, landlord later.** Last month's move in the tenant's credit added 0.07bp per 1bp to the landlord's next move (90% range -0.17 to 0.29). Nothing there.
8. **What early warning is worth.** Knowing about a three-month slip before anyone else is worth 1.2 to 2.1 points on the average unfinished bond, before about 1 point to trade. This assumes the price fully adjusts, which the three slips above did not.
9. **Real building times** (`data/build_times.csv`). First ground work to first power at 79 US sites, from Epoch AI, counting 18 unfinished sites as "at least this long". Half needed 29 months or more, or 21 at the 17 sites built by landlords. At about 13 months, 10% of all sites and 24% of landlord sites had power. Start dates come from satellite images, first power is not full delivery, and some landlord sites were converted from bitcoin mines, which is faster. I found this after fixing the slip chances, so they are unchanged.

**Real building times are the best early warning I found.** Across 79 US sites tracked by Epoch AI, half took 29 months or longer from first ground work to first power. At the 17 built by landlords it was 21. Barber Lake first promised about 12 months and has since slipped to early 2027. Abernathy, due on 31 December, promised 13. By that age, about 1 in 4 landlord sites had power.

**Bonds the model should not be used on.** Three long-dated, investment-grade bonds priced on 21 December from Capital Group and First Trust holdings:

| Bond | Pays | Tenant and delay says |
|---|---|---|
| River Bend | 265bp | 462bp |
| Saline | 476bp | 599bp |
| Sopaipilla | 298bp | 700bp |

They pay far less for lateness than the high-yield bonds. A different group of buyers and stronger tenants could explain it, but I have not tested why. [Pimco](https://www.fa-mag.com/news/pimco-sees-data-center-spreads-tightening-versus-tech-debt-89242.html) put investment-grade data-centre bonds about 146bp above their tenants' own debt on 10 November, before counting any lateness separately.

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

## The pair trades that did not work

I tested six pairs, and none makes money on average after trading costs. The closest is Oracle's landlord against CoreWeave's: two Applied Digital bonds that match on almost everything except the tenant, 12bp apart. It can probably be done: funds had lent out 34% of their ComputeCo 3 in August, so the bond can be borrowed. At half my assumed trading costs, the average result runs from +0.3 to -1.1 points, depending on what the site would sell for. That is still not a trade. I would act only if the gap moved about 60bp in its favour. [TRADES.md](TRADES.md) has the numbers, the two trades I withdrew and why.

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

# More from the desk

## Is the price fair, in short

**At normal recovery rates, investors are paid as if about 15 in 100 of these sites will fail.** [JLL](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf) found 57% of data-centre projects ran three months late or more in 2025, but late is not lost. That looks generous, not proven: if a failed site were worth only 45, the price would cover just 8 failures in 100.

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

## Slips: the result that cuts against me

If lateness costs money, a bond should fall when its site slips. **In the three cases I can test, none fell the way the model says.**

| Bond | Slip | Model says | Actual move against other bonds |
|---|---|---|---|
| WULF Compute | about 3 months | 37 to 64bp wider | 30bp tighter |
| Cipher Compute | about 6 months | 74 to 128bp wider | 21bp tighter |
| Edged Compute | about 6 months | 74 to 128bp wider | 54bp tighter |

So the model explains why bonds differ from each other. It does not show that a price moves when a date does. Three cases with month-end prices prove little, but they all point the same way.

**Edged hints at where the edge is.** Its bond widened 249bp in the two months *before* the delay was announced, against 74bp for other CoreWeave sites, and nothing extra after. If that is common, the money is in spotting slips early, not in trading the news.

So I built a record of what developers promised and what they delivered. **Seven of the ten promises I could check slipped, typically by about three months.** From that, I set a chance of slipping for each of the nine sites due by June 2027, to be [scored on 31 July](PREREGISTRATION.md).

## Is the price fair, in full

**At normal recovery rates, investors are paid as if about 15 in 100 of these sites will fail.** With debt included, lateness takes about 4.6 points off the average unfinished bond. If a failed site loses 30 points, as Moody's found for construction loans, that covers 15 failures in 100. Leaving debt out makes it 7.3 points and 24 failures.

Sites do run late: [JLL](https://www.jll.com/content/dam/jllcom/en/global/documents/reports/research-reports/26-research-global-data-center-outlook-new.pdf) found 57% of data-centre projects were delayed by three months or more in 2025. But late is not lost. More than one late site in four would have to fail to use up the price. That looks generous, but it is not proof. If a failed site were worth only 45, the price would cover just 8 failures in 100.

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
- **Longer price history:** `data/history.csv`, month-ends from November 2025, the median of the funds that reported each bond, then one fund's daily holdings on 21 December.
- **Satellite pictures:** contain modified Copernicus Sentinel data 2025 to 2026, found through the public [Earth Search](https://earth-search.aws.element84.com/v1) catalogue.
- **Terms:** `data/bonds*.json` link each source and mark every estimate. Several finish dates are estimates, and the delay number depends on them.
- **Corrections:** an audit on 22 December fixed two finish dates and two repayment rates (`data/corrections.json`). The delay number moved from 267bp to 257bp.

## Run it

`python price.py --help` prices one bond. To rebuild everything:

```
pip install -r requirements.txt
for f in run robustness select_model autumn_test sector_model clean_test december_new delay_model implied_dates today power new_deals stress breakeven trades desk cash holders audit ranking record sheet lending prices exits attack rating unseen late second_look forecast slips edges launch theory "strategy mixes" bayes timeline scorecard roof_check roofs guarantees page_data charts satellite_charts; do set -- $f; python study/$1.py $2; done
python -m pytest
pip install QuantLib && python study/crosscheck.py   # optional
```

Student research, not investment advice. Default history: [Moody's, 1983 to 2015](https://www.almendron.com/tribuna/wp-content/uploads/2019/03/moodys-project-finance-default-study-1983-2015.pdf).
