# Wholesale sales model

**Question:** how do you turn a normalised database into something a dashboard can use quickly?

The data is **made up** by `make_data.py`: two years of orders for a wholesale business.

## How it works

1. **Normalised:** `sql/1_normalised.sql` creates nine tables in third normal form. Each fact is stored once, and primary keys, foreign keys and checks keep bad data out.
2. **Star schema:** `sql/2_star.sql` reshapes them into one fact table and four dimensions. City and province move into the customer. Category and supplier move into the product.
3. **Check:** `build.py` asks both models the same question and stops if the answers differ.
4. **Export:** the five star tables are saved in `star/`, as CSV files and one Excel workbook, ready for a reporting tool.

Compare `sql/question_normalised.sql` (6 joins) with `sql/question_star.sql` (2 joins). They return the same result.

## Run it

```
pip install -r requirements.txt
python build.py
pytest
```

## Result

Sales grew 17% in 2026, but profit grew only 8%. Dry goods is the reason: its margin fell from 15.0% to 9.3%.

## Choices

- **The grain is one product on one order.** It is the lowest level of detail, so any total can be built from it.
- **Price and cost are stored on the order line,** because they change over time and old orders must not change with them.
- **Dimensions hold only the latest customer details.** If a customer moves city, their old sales move too. To keep history I would add start and end dates to the row (a type 2 dimension).
