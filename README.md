# Tenant spread: what data-centre bonds really pay you for

AI data centres are being built with bonds that rely on one tenant each. This project prices 23 of them, about $107bn, across Nvidia, Microsoft, Google, Amazon, Meta, Oracle and CoreWeave.

## The answer: lateness, more than the tenant

Three numbers explain 78% of the differences between 17 of these bonds on 21 December 2026:

**spread = 133bp + 0.32 × the tenant's own spread + 300bp for each year until the building is finished**

| Number | Value | 90% range |
|---|---|---|
| Base | 133bp | 81 to 191 |
| Share of the tenant's spread | 0.32 | 0.24 to 0.39 |
| Each year unfinished | 300bp | 193 to 381 |

- **A year of delay costs as much as a tenant with 950bp more credit risk.**
- **The market changed its mind in the autumn.** The two Nvidia-leased bonds fell to about 81 while Nvidia's own credit barely moved. Their buildings finish in 2028 and full power comes later.
- **CoreWeave's landlords are priced to do better than its own creditors.** If a CoreWeave default were the only risk, holders of its four landlord bonds in `study/breakeven.csv` would be pricing in a loss of at most 23% to 52%, against the usual 60% for unsecured debt.

Pricing each bond from the other 16 misses by 2.8 points on average. Guessing the average spread misses by 5.5.

## How the model got here

Versions 2 and 3 were tested on prices they had not seen, with the rules written first in [PREREGISTRATION.md](PREREGISTRATION.md). The rival "peer rule" moves a bond's spread by the average move of the others.

| Test, average miss in points | Model | Peer rule | No change | BB move |
|---|---|---|---|---|
| Version 2, ten bonds, autumn | **1.03** | – | 1.41 | 1.21 |
| Version 2, five new bonds | **1.90** | – | 1.93 | 1.94 |
| Version 3, six untouched bonds | **1.26** | 1.50 | 1.77 | 2.32 |
| Version 3, five newer bonds, December | 5.17 | **5.06** | 7.34 | 5.12 |
| Version 4, 21 bonds, not a clean test | **1.25** | 1.71 | 2.14 | 2.11 |

**What is proven:** version 3 passed its clean test, winning 95% of resamples, on 11 prices. **What failed:** the December check. The misses followed how late each building was, which led to version 4. **What is not proven:** version 4 was built after seeing every price here. Its own tests are fixed and running in `live/`.

## The trade

**Buy Nvidia-leased Peru Ridge, sell CoreWeave-leased Galaxy.** Both finish in 2028, but the market pays only 109bp for the difference in tenant. It is a fairly priced bet on CoreWeave trouble, not free money. [TRADES.md](TRADES.md) has the numbers, and the earlier trade this model proved wrong.

## What it leaves out

- power dates, which can fall well after the buildings are finished
- the issuer's right to repay early, and differences between guarantees
- tenants with no traded credit, such as Anthropic and Jane Street
- 2042 to 2049 bonds are priced off five-year tenant risk

## Data

- **Prices:** medians of fund valuations filed with the SEC, then one fund's published holdings. These are valuations, not trades.
- **Tenant risk:** five-year default swaps from public trade reports, or the tenant's own bonds where swaps were missing. CoreWeave uses its own bonds throughout.
- **Terms:** `data/bonds*.json` link each source and mark every estimate. Several completion dates are estimates, and the delay number depends on them.

## Run it

```
pip install numpy pandas scipy pytest openpyxl
for f in run select_model autumn_test sector_model clean_test december_new delay_model today breakeven trades page_data; do python study/$f.py; done
python -m pytest
```

Student research, not investment advice.
