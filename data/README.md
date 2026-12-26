# Data

`store_data.zip` is a smaller version of the **Retailrocket recommender system dataset** from [Kaggle](https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset).

- **Author:** Retailrocket
- **Licence:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). You may share and adapt it for non-commercial use, with credit and under the same licence.
- **What changed:** every event is kept. From the product details, only the "available" records are kept, because the full files are too large for GitHub. `prepare_data.py` made this file.

You do not need to unzip it. `load_data.py` reads it straight from the zip.

| File | One row is |
|---|---|
| `events.csv` | a visitor viewing a product, adding it to the cart, or buying it |
| `availability.csv` | the stock status of a product at one moment (1 = available, 0 = not) |
