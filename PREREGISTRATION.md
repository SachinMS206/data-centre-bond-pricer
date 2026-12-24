# Test set before the autumn prices were opened

Written 22 December 2026. The form and numbers in `study/frozen.json` were chosen by `study/select_model.py` from 47 prices up to 31 August 2026. They will not be changed for this test.

**Model:** yearly loss = tenant default rate × (keep + extra while unfinished) + a flat premium. The reason: an unfinished building is worth little to anyone but its tenant, so a weak tenant should hurt it more.

**Test prices:** every price dated September to November 2026 found in SEC fund filings or archived fund holdings. For each bond and date, the median is used.

**How it is scored:** start from each bond's 31 August price. Give the model the new tenant spreads and keep the August mispricing. Measure the average miss in points across all bonds and dates.

**It must beat both:** (1) no change in the bond's spread, and (2) August spread plus the move in BB spreads.

**It passes clearly** only if it also wins in at least 90% of resamples of the bonds. Otherwise the result is reported as a lead that is not proven.

**Already seen:** 21 December prices were used to judge the first model, and the flat-premium idea was added after that. December is reported, but it is not a clean test of this version. The clean ones are this test and `live/`.

# Second test: companies the model has never priced

Written 22 December 2026, after the autumn test and before collecting these bonds' August to October fund prices.

**Same frozen form and numbers.** Five more bonds: two leased to Nvidia, one to Microsoft, one backed by Google and one leased to Meta. Terms are in `data/bonds_new.json`.

**Same score:** start from the 31 August fund median, then price September and October. The model must beat no change and the BB move.

**Known weaknesses, stated first:** River Bend (2042) and Beignet (2049) run far past five years, the longest tenant swap used. Two press reports read while collecting terms gave rough autumn prices for the Nvidia bonds, about 90 falling to 85, and one for Beignet, about 91. I also saw July prices for all five.

# Third version frozen, with its own clean test

Written 22 December 2026. The third version (`study/sector_model.py`) was designed after the two tests above, so its win on those prices is encouraging but not clean. Its three numbers were fitted only on prices to 31 August.

**Frozen:** the form, and keep 0.0435, extra 0.5141, tilt 0.4145.

**Clean test:** other single-tenant data-centre bonds that none of the versions has priced, on their September and October fund prices. Which bonds count is decided from their terms, before their price changes are looked at: issued by 31 August 2026, one main tenant with traded default swaps or bonds, and at least 3 fund prices. The premium move comes from the 15 earlier bonds only.

**It must beat** the peer rule (August spread plus the average move of those 15), no change, and the BB move.

**Bonds chosen for the clean test** (before looking at any price change): Meridian Arc (Google), Related Digital Saline (Oracle), Prime Elk Grove (CoreWeave), Sopaipilla (Meta), QTS Odyssey (Microsoft) and Edged (mostly CoreWeave). Terms and estimates are in `data/bonds_clean.json`. Left out: Jane Street and SoftBank-affiliate deals (no usable tenant credit here), Beacon Point (tenant not named) and Digital Drive (issued after August). I had seen one mid-autumn median each for Odyssey (97.6) and Edged (91.5), and no changes.

# Last test: December for the newer bonds

Written after the clean test above and before these prices were pulled. Same frozen third version. Targets are every bond in `bonds_new.json` and `bonds_clean.json` held by the JNK fund on its latest file. The premium move from 31 August comes only from the ten original bonds. Same rivals. This is the hardest case, because the original ten moved in very different directions.

**Result:** the December check failed (5.17 against 5.06 for the peer rule). The misses lined up with how late each building was, which led to the fourth version.

# Fourth version: what would prove it

`study/delay_model.py` was designed after seeing every price here, so its scores are not proof. Fixed on 22 December 2026:

1. **Daily, from 22 December:** the five bonds `study/today.csv` ranks cheapest should beat the five it ranks dearest (`live/track.csv`). Judged on 30 June 2027.
2. **Fund filings for November 2026 to January 2027:** version four, unchanged, must beat the peer rule, no change and the BB move, and win at least 90% of resamples.

**Correction, same day:** the ranking first used Edged's old finish date. Its delay to Q2 2028 was announced on 25 November, so the December fit now uses the new date. That swapped one name on each side of the list: Galaxy for Flash, and Edged for Meridian. No price after 21 December had been collected.

3. **Implied finish dates:** `study/implied_dates.csv` lists the sites the market prices as latest against guidance on 21 December: Peru Ridge, South Valley and Galaxy among the unfinished ones. If the reading means anything, more of these than of the others should announce a delay by 30 June 2027.

**Audit, 22 December, before any later price was collected:** two finish dates now use the end of the company's stated window (Core Scientific to June 2027, Flash to December 2026), and two repayment rates use the ones the contracts imply. The delay number moved from 267bp to 257bp. The five cheap and five dear bonds in prediction 1 stay exactly as first written, even though the corrected ranking would swap Flash for ComputeCo 2 and Cipher for ComputeCo. Earlier test scores are unchanged.

**A warning against my own prediction 1:** on past dates, ranked with same-day prices only, the cheap third did worse than the dear third in three of four periods, by 4.3 points in total. I am leaving the prediction in place, but I now expect it could fail.

**Contract dates, 22 December, found after the results:** the builder's targets for the two Nvidia sites are earlier than their contract deadlines. With contract deadlines the delay number is 161bp, not 257bp, and the fit is 84%, not 74%. The live predictions keep the original dates.

# Fifth version: adding debt

Found on 22 December 2026 after seeing every price here, by testing whether debt per megawatt, not lateness, explained version 4. Frozen numbers: base -19.7, tenant 0.293, delay 148.8bp a year, debt 21.64bp per $1m per megawatt (`study/attack.json`).

**What would prove it:** on the first fund prices dated 30 June 2027 or later, version 5 with these numbers must miss by less on average than version 4 with its own (175.5, 0.2562, 256.9), after moving every spread by the average change since 21 December. Finish dates are updated only for announced changes. Version 4's predictions above still stand.

# Three bonds no version has priced

Written on 22 December 2026, before collecting their terms or pricing them. I had already seen their prices on 21 December (Zenith Arc 86.88, SE Cosmos 93.32, Raylan 99.75), their sizes and their megawatts, but no version of the model had been run on them.

**Bonds:** every single-site data-centre bond in the 21 December holdings file that the 17-bond fit leaves out. They were left out earlier because the tenant had no traded credit that I had found.

**Frozen:** version 5 (-19.7, 0.293, 148.8, 21.64) and version 4 (175.5, 0.2562, 256.9), as fitted on the 17 bonds.

**Tenant's spread, in this order:** a five-year default swap; the tenant's or its parent's own bonds nearest five years on or near 21 December; for a lease backed by Google, Google's spread, as for the other Google-backed bonds.

**Finish date:** the company's stated date for the whole site, using the end of any window. Repayments as stated, or none if unknown.

**Rivals:** the average spread of the 17 bonds, and tenant's spread alone fitted on the 17.

**Pass:** version 5 has the smallest average miss in bp. Three bonds cannot prove much either way, so the result is reported whatever it is, and the 17-bond fit is not changed to suit it.

**Result, same day:** version 5 failed. Average misses were 28bp for version 4, 101bp for version 5, 189bp for the average spread and 208bp for the tenant alone. Both versions with delay beat both rivals without it. Adding debt made the test worse, mainly on SE Cosmos. Jane Street's spread came from its August bond sale because I found no December price. No fit was changed.

# Two bonds I missed

Written on 22 December 2026, before running any version of the model on them.

**Correction:** the section above says the three bonds were every unused single-site data-centre bond in the holdings file. That was wrong. DDC 01 (CoreWeave) and Yondr JK 1 (Oracle) were in the same file, and my name search missed them. I have now read every secured bond due in 2030 or later in the seven files by eye and found no others.

**Already seen:** both prices on 21 December (DDC 01 86.50, Yondr 85.61). A bond's rough yield can be worked out from its price, so this test is less blind than it should be.

**Frozen:** the same two versions, the same rules for tenant spread, finish date and repayments, and the same rivals. Inputs are in `data/bonds_missed.json`, committed with this note.

**Weak inputs, named before the result:** Yondr's finish date is known only as 2028, so the rule gives 31 December 2028. I will also show 30 June 2028. DDC 01 uses May 2027, and I will also show three months later.

**Reported whatever happens:** the average miss on these two, and on all five unseen bonds together. The five-bond figure replaces the three-bond one as the headline test.

**Result, same day:** on these two bonds, version 4 missed by 218bp, version 5 by 123bp, the tenant alone by 196bp and the average by 254bp. On all five, version 4 missed by 104bp, version 5 by 110bp, the tenant alone by 203bp and the average by 215bp. The 28bp headline and "adding debt failed" are both withdrawn. What stands is that including delay roughly halved the miss. No frozen number was changed.

**Two corrections after the first run:** I had entered CoreWeave's 1,194bp swap for DDC 01, but every CoreWeave bond in the fit uses 965bp, so I changed it. That made the five-bond misses worse (92 to 104bp, and 97 to 110bp). I also found that an earlier version had priced DDC 01's September sale, listed as Digital Drive with a finish of December 2027. So these are bonds the frozen versions were not fitted on, not bonds the project had never touched. The finish date committed above stays; the later one would have shrunk the miss.

# What should happen next: the forward test

Written on 23 December 2026. Prices used: 21 December. No later price had been collected.

**Prediction:** as time passes, bonds whose sites open or stay on schedule should tighten against bonds whose sites slip, by about 149 to 257bp for each year of difference (the two frozen numbers). `study/forecast.json` holds a price for each of the 22 bonds on 30 June 2027 if its site is on schedule and if it slips six months, with rates and everything else unchanged.

**How it is judged,** on the first fund prices dated 30 June 2027 or later:
1. For each bond, take its spread change since 21 December, less 0.293 of its tenant's spread change.
2. Take the change in years left until its site is finished, using the latest date the company or a rating agency has given by then. A finished site counts as zero.
3. Fit a line through the two. **Pass:** the slope is above zero and shuffled dates match it less than 10% of the time. **Right direction, not proof:** above zero only. **Fail:** zero or below.

**Fixed in advance:** a site is finished when the company says all the space the bond pays for is delivered or in service. Bonds repaid early are dropped. If fewer than 15 remain, the result is reported as too small to judge. `python study/forecast.py score` does the sums.

**Chance of passing:** in simulations where half the unfinished sites slip three to nine months, the test passes 79% to 100% of the time if the finding is true, and 8% to 12% if delay has no effect. Companies can be slow to admit a slip, which would make passing harder.

# Which sites will slip

Written on 23 December 2026, before any of these dates had passed.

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

**Rule for the numbers:** (the developer's slips + 3 × 39%) ÷ (the developer's promises + 3), from `data/promises.json`. A developer with no record gets 39%.

**How it is judged, on 31 July 2027:** a site slipped if the company had not said that all the space the bond pays for was delivered or in service within 30 days of the date above. Score the nine chances with the Brier score (the average squared miss). **Pass:** they score better than giving every site 39%, and better than assuming every site opens on time. Nine sites is a small test, and one owner's sites tend to slip together.

**A warning on the forward test above:** three past slips did not widen spreads as the model says (`study/slips.json`). I found this after fixing that test. It makes me less confident it will pass, and nothing in it has been changed.

**Correction:** Elk Grove was treated as finished, but still has halls to complete. The frozen forecast keeps it as finished.

# What the next bond sales should pay

Written on 23 December 2026. The last sale I know of is Raylan, 16 December.

**Which bonds:** the next five US bonds sold after today that fund a single data-centre project, mature in four to eight years, are at least $500m, and have a published price and finish date. In order of sale, no skipping.

**Two rules, both already fitted to 21 December prices:**
- **With lateness:** 175.5bp + 0.2562 × the tenant's spread + 256.9bp × years until finished
- **Tenant only:** 398.8bp + 0.2371 × the tenant's spread

**How it is judged:** spread is the five-year yield at the sale price less the five-year Treasury that day. Take each rule's five misses, remove that rule's average miss (so a general market move does not decide it), and compare the average size of what is left. **Pass:** the rule with lateness is closer. **Fail:** it is not. If fewer than five have sold by 31 December 2027, it is reported as too small to judge.

**What I expect:** lateness should now be paid for. If new long builds sell at the same spread as short ones again, as they did in spring 2026, this fails, and it would say the market has forgotten.

# How late do sites really run?

Written on 23 December 2026. My simulation says a year of delay should cost 111bp if sites slip like the industry estimate, and 16bp if they slip like the 79 promises in my records. On 31 July 2027, count how many of the nine sites above slipped by 30 days or more. **Seven or more** supports the industry estimate, so today's price is close to fair. **Four or fewer** supports my records, so lateness is overpaid. **Five or six** settles nothing.

**Correction, 24 December 2026:** the simulation let one thing from each bond's price in, its own yield when it comes to refinance. With one yield for every site, a year of delay should cost 114bp, not 111bp. The rule above is unchanged.

# The simulation's trade

Written on 24 December 2026. The newest prices I had seen were 22 December. The lists use 21 December's.

**Buy, equal amounts:** Core Scientific, APLD ComputeCo, APLD ComputeCo 4, Flash Compute, Cipher Compute, APLD ComputeCo 2, Raylan.

**Sell, equal amounts:** Fleet South Valley, Fleet Peru Ridge, Galaxy Helios II, Yondr JK 1, WULF Compute, SE Cosmos, CSDC Finance I.

**Where the lists come from:** each bond's spread divided by the spread the simulation says would cover its losses, taking 20bp as the lowest. The top third against the bottom third of 22 bonds (`study/strategy.py`).

**How it is judged,** on the first fund prices dated 30 June 2027 or later:
1. Start from each bond's first price dated 24 December 2026 or later. Add interest. Nothing is swapped in or out. A bond that is repaid or stops being priced keeps its last price.
2. **Pass:** the bonds bought beat the bonds sold by more than 2.25 points, which is what trading and borrowing would cost, and random lists of the same size do as well less than 10% of the time. **Right direction, not proof:** ahead, but by less. **Fail:** level or behind.

**What is against it:** the bonds sold pay about 168bp a year more than the bonds bought, so if nothing moves it loses about 0.8 points by June. If these bonds rally hard, the ones sold could bounce most.

**The second trade:** APLD ComputeCo against 0.4 of the same amount in CoreWeave's own 2030 and 2031 bonds, from and to the same dates. **Pass:** ahead by more than 1.6 points, its costs. **Right direction:** ahead by less. **Fail:** level or behind.

`live/track.csv` follows both every weekday.
