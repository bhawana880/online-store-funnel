# Online Store Funnel & Product Case Study

**SQL · Python (Pandas) · Power BI · A/B test design**

![Funnel page of the Power BI dashboard](images/funnel.png)

## Problem statement

An online store gets plenty of visitors, but very few of them buy. The store cannot fix everything at once, so it needs to know where shoppers leave and which fix is worth trying first.

I wanted to answer three questions:

1. At which step do most shoppers drop off between viewing a product and buying it?
2. What do the shoppers who leave have in common?
3. Which fix should the store test first, and how long would that test take?

## My approach

1. **Loaded the data.** I put 2.76 million events from 1.41 million visitors into a SQLite database and removed 460 duplicate rows.
2. **Built one table of visitors and products.** Each row shows whether a visitor viewed a product, then added it to the cart, then bought it, in that order.
3. **Added stock status.** For every event, I looked up whether the product was in stock at that moment.
4. **Tested the main finding.** Out-of-stock products might simply be unpopular ones, so I also compared each product with itself, in and out of stock.
5. **Checked the results.** I worked out 55 of the numbers again in Pandas from the raw files. All 55 match.
6. **Planned the fix.** I ranked four fixes by impact and effort, and worked out how long the A/B tests would take.

## My results

| Question | Result |
|---|---|
| Where are shoppers lost? | Before the cart. Only **2.1%** of visitors add a product they viewed |
| How many buy after that? | **31.8%** of those visitors buy the product |
| How often is stock a problem? | **34%** of viewed products were out of stock |
| Does stock matter? | Yes. The same 896 products were added to carts **1.7%** of the time when out of stock, and **3.5%** when in stock |
| How fast do people buy? | 90% of purchases happen within an hour of adding to the cart |
| How many carts are lost? | 69% of products added to a cart are never bought |
| When are carts weakest? | Between 08:00 and 13:00 UTC, when 15% to 18% of carts are bought, against 37% to 39% from 15:00 to 19:00 |

### What I recommend

**Show similar in-stock products on out-of-stock pages, and list in-stock products first.** It affects the most visitors, it is backed by the strongest evidence, and it can be tested in about 19 days.

The full reasoning, the other three fixes and the test plan are in the [case study](CASE_STUDY.md).

![What to fix page of the Power BI dashboard](images/fixes.png)

### Limits

- The data shows what happened together, not what caused what. Only an A/B test can prove that a fix works.
- Across all products, those in stock are added to carts 10 times as often. Most of that gap is popularity, so I use the same-product comparison, which shows a gap of 2 times.
- Stock status is recorded from time to time, not live, so some of it is out of date. It is not known for 20% of viewed products.
- There are no prices, devices or traffic sources in the data, so I cannot check those reasons.
- The data is from 2015 and from one store.

## Project files

| File | What it does |
|---|---|
| `data/` | The data and its licence |
| `load_data.py` | Loads the data and builds the tables |
| `sql/` | Eight queries, one question each |
| `ab_test.py` | Works out the size and length of the A/B tests |
| `check_with_pandas.py` | Compares the SQL results with Pandas |
| `make_dashboard.py` | Prepares the Power BI tables and the web dashboard |
| `powerbi/Dashboard-1.pbix` | Power BI dashboard, opens with the data already loaded |
| `dashboard/index.html` | Web version, download it and open it in a browser |
| `CASE_STUDY.md` | The recommendation and test plan |

## How to run it

```
pip install -r requirements.txt
python run_all.py
```

This takes two to three minutes. To refresh the Power BI report, set its `DataFolder` parameter to the full path of your `powerbi/data` folder.

## Data source

[Retailrocket recommender system dataset](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset), licensed under CC BY-NC-SA 4.0. Visitors and products appear only as anonymous numbers.
