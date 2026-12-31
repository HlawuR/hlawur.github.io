# How has South Africa's electricity changed since 2000?

A data analysis in one notebook: [analysis.ipynb](analysis.ipynb). It uses **real data**.

## What I found

- **Coal** made 93% of our electricity in 2000 and 81% in 2025.
- **Solar and wind** grew from almost nothing in 2013 to about 13% in 2025.
- **Demand per person** is down 29% since its 2007 peak.

![Electricity demand per person](charts/demand_per_person.png)

The data shows what changed, not why. Load shedding, prices, efficiency and slower industry could all play a part.

## Run it

```
pip install -r requirements.txt
jupyter notebook analysis.ipynb
```

## Data

`data/south_africa_electricity.csv` holds the South Africa rows, 2000 to 2025, from the
[Our World in Data energy dataset](https://github.com/owid/energy-data) (CC BY 4.0).

## Choices

- **Yearly totals** are enough for a long-term view, but they hide what happens at peak hours.
- **pandas and Matplotlib** fit a file this small. I skipped a database because there is only one table.
