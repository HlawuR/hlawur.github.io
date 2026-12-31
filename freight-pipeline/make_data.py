"""Create sample freight files. The data is made up, and messy on purpose."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)
DATA = Path(__file__).parent / "data"

# destination: (distance in km, usual days, chance of being late, price per km)
ROUTES = {
    "Durban": (570, 1, 0.10, 27),
    "Cape Town": (1400, 3, 0.24, 23),
    "Gqeberha": (1060, 2, 0.18, 21),
    "Bloemfontein": (400, 1, 0.07, 25),
    "Polokwane": (330, 1, 0.08, 29),
    "Mbombela": (330, 1, 0.12, 26),
}
SPELLINGS = {
    "Durban": ["Durban", "durban", "DBN"],
    "Cape Town": ["Cape Town", "CAPE TOWN", "CPT"],
    "Gqeberha": ["Gqeberha", "Port Elizabeth", "PE"],
    "Bloemfontein": ["Bloemfontein", "bloemfontein ", "BFN"],
    "Polokwane": ["Polokwane", "POLOKWANE"],
    "Mbombela": ["Mbombela", "Nelspruit"],
}
CUSTOMERS = [
    ("C01", "Sample Foods Wholesale", "Groceries"),
    ("C02", "Sample Hardware Supply", "Building"),
    ("C03", "Sample Drinks Depot", "Beverages"),
    ("C04", "Sample Farm Inputs", "Agriculture"),
    ("C05", "Sample Home Goods", "Household"),
]


def messy_date(day):
    """Write most dates as 2026-03-14 and some as 14/03/2026."""
    return day.strftime("%d/%m/%Y") if random.random() < 0.2 else day.isoformat()


def make_shipment(number):
    city = random.choice(list(ROUTES))
    km, days, late_chance, rate = ROUTES[city]
    picked_up = date(2026, 1, 1) + timedelta(days=random.randrange(181))
    promised = picked_up + timedelta(days=days)
    late_days = random.randint(1, 3) if random.random() < late_chance else 0
    weight = random.randrange(4000, 28000, 100)
    price = km * rate * random.uniform(0.92, 1.08)
    cost = km * 19.5 * random.uniform(0.92, 1.08) + 900
    return [
        f"S{number:05}", random.choice(CUSTOMERS)[0], random.choice(SPELLINGS[city]),
        messy_date(picked_up), messy_date(promised),
        messy_date(promised + timedelta(days=late_days)),
        f"{weight} kg" if random.random() < 0.15 else weight,
        round(price, 2), round(cost, 2),
    ]


def main():
    DATA.mkdir(exist_ok=True)
    rows = [make_shipment(n) for n in range(1, 2001)]
    for row in random.sample(rows, 25):
        row[6] = -500                                   # impossible weight
    for row in random.sample([r for r in rows if r[6] != -500], 15):
        row[1] = "C99"                                  # customer does not exist
    rows += [list(r) for r in random.sample(rows, 40)]  # same row sent twice
    random.shuffle(rows)

    with open(DATA / "shipments.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["shipment_id", "customer_id", "destination", "pickup_date",
                      "promised_date", "delivered_date", "weight", "price_zar", "cost_zar"])
        out.writerows(rows)
    with open(DATA / "customers.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["customer_id", "customer_name", "industry"])
        out.writerows(CUSTOMERS)
    with open(DATA / "cities.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["spelling", "city", "distance_km"])
        for city, names in SPELLINGS.items():
            for name in sorted({n.strip().lower() for n in names}):
                out.writerow([name, city, ROUTES[city][0]])
    print(f"Wrote {len(rows)} shipment rows to {DATA}")


if __name__ == "__main__":
    main()
