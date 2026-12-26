# Case study: what should the store fix first?

## The problem
Of 1.40 million visitors who viewed a product, only 2.1% added one they viewed to the cart. The biggest loss is before the cart, not at the checkout.

## Who is affected
623,070 visitors, or 44% of everyone who viewed a product, saw at least one product that was out of stock.

## Evidence
1. **Stock:** a third of viewed products were out of stock. The same products were added to carts 1.7% of the time when out of stock, compared with 3.5% when in stock.
2. **Timing:** 90% of purchases happen within an hour of adding to the cart. After that, a sale is unlikely without a push.
3. **Return visits:** visitors who come back on another day are over six times as likely to buy (3.5% against 0.5%). They may simply be more interested, so this is a clue and not proof.

## Possible fixes
Impact and effort run from 1 to 5. They are my judgement, based on the evidence.

| Fix | Evidence | Impact | Effort | Impact ÷ effort |
|---|---|---|---|---|
| Show similar in-stock products on out-of-stock pages, and list in-stock products first | 1 | 5 | 2 | **2.5** |
| Send a cart reminder after about one hour | 2 | 3 | 2 | 1.5 |
| Offer an alert when a product is back in stock | 1 and 3 | 3 | 3 | 1.0 |
| Study the checkout to find what stops people | 69% of carted products are never bought, but the data does not show why | 4 | 4 | 1.0 |

## My pick
**In-stock suggestions.** They reach about 4,700 new visitors a day, while a cart reminder reaches about 270. They also tackle the step where most shoppers are lost.

## A/B test plan

| | First test: in-stock suggestions | Second test: cart reminder |
|---|---|---|
| Who is in it | Visitors who land on an out-of-stock product | Visitors who add a product to the cart |
| Group A | Page as it is today | No reminder |
| Group B | Page shows similar products that are in stock | Reminder after one hour |
| Main measure | Share who add anything to the cart afterwards | Share who buy |
| Rate now | 0.98% | 27.7% |
| Smallest gain worth finding | 20% more, to 1.17% | 2 points more, to 29.7% |
| Visitors per group | 43,800 | 8,035 |
| Length | About 19 days, so run it for 3 full weeks | About 60 days |

- **Must not get worse:** purchases per visitor. More carts are no use if fewer people buy.
- **When to stop:** at the planned number of visitors, not as soon as the result looks good. Stopping early makes chance results look real.
- **Settings:** 5% significance and 80% power.

## If the test fails
- If more visitors click the suggestions but do not add to the cart, the suggestions are probably poor. Improve how similar products are chosen and test again.
- If nobody clicks, try a clearer position on the page once.
- If it still does not work, move on to the cart reminder.
