"""Create sample data for a wholesale business, already split into normalised tables."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(11)
DATA = Path(__file__).parent / "data"

CITIES = {  # province: cities
    "Gauteng": ["Johannesburg", "Pretoria", "Soweto"],
    "KwaZulu-Natal": ["Durban", "Pietermaritzburg"],
    "Western Cape": ["Cape Town", "George"],
    "Limpopo": ["Polokwane", "Tzaneen"],
    "Eastern Cape": ["Gqeberha", "East London"],
}
PROVINCE_WEIGHT = {"Gauteng": 5, "KwaZulu-Natal": 3, "Western Cape": 3, "Limpopo": 2, "Eastern Cape": 1.5}
# category: (margin in 2025, products with their 2025 price per case in rand)
PRODUCTS = {
    "Dry goods": (0.15, [("Maize meal 10 kg", 420), ("Rice 10 kg", 610), ("Cake flour 10 kg", 480), ("Sugar 10 kg", 560)]),
    "Canned food": (0.18, [("Baked beans 410 g", 210), ("Pilchards 400 g", 380), ("Chopped tomato 410 g", 230)]),
    "Beverages": (0.20, [("Cola 2 L", 165), ("Orange juice 1 L", 240), ("Still water 500 ml", 120)]),
    "Snacks": (0.24, [("Potato chips 120 g", 260), ("Biscuits 200 g", 290), ("Peanuts 100 g", 230)]),
    "Cleaning": (0.29, [("Dishwashing liquid 750 ml", 340), ("Washing powder 2 kg", 620), ("Bleach 750 ml", 210)]),
    "Toiletries": (0.27, [("Bath soap 175 g", 390), ("Toothpaste 100 ml", 450), ("Toilet paper 9 rolls", 520)]),
}
PRICE_RISE_2026 = 1.05
COST_RISE_2026 = {"Dry goods": 1.12}  # other categories: 1.05, the same as prices


def write(name, header, rows):
    with open(DATA / f"{name}.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    DATA.mkdir(exist_ok=True)
    provinces, cities, city_weight = [], [], {}
    for p, (province, names) in enumerate(CITIES.items(), 1):
        provinces.append([p, province])
        for name in names:
            cities.append([len(cities) + 1, name, p])
            city_weight[len(cities)] = PROVINCE_WEIGHT[province] / len(names)

    customers = []
    for c in range(1, 41):
        city = random.choices(list(city_weight), list(city_weight.values()))[0]
        customers.append([c, f"Customer {c:02}", random.choice(["Supermarket", "Spaza shop", "Restaurant"]), city])

    categories, products, price = [], [], {}
    for k, (category, (margin, items)) in enumerate(PRODUCTS.items(), 1):
        categories.append([k, category])
        for name, amount in items:
            products.append([len(products) + 1, name, k, random.randint(1, 6)])
            price[len(products)] = (amount, amount * (1 - margin), COST_RISE_2026.get(category, 1.05))

    orders, lines = [], []
    size = {"Supermarket": 30, "Restaurant": 12, "Spaza shop": 8}
    day = date(2025, 1, 1)
    while day <= date(2026, 12, 31):
        busy = {11: 1.35, 12: 1.6}.get(day.month, 1) * (1.12 if day.year == 2026 else 1)
        if day.weekday() < 6:  # closed on Sundays
            for _ in range(int(busy * 2 + random.random())):
                customer = random.choice(customers)
                orders.append([len(orders) + 1, day.isoformat(), customer[0], random.randint(1, 5)])
                for n, product in enumerate(random.sample(sorted(price), random.randint(1, 5)), 1):
                    amount, cost, cost_rise = price[product]
                    rise = PRICE_RISE_2026 if day.year == 2026 else 1
                    cost_rise = cost_rise if day.year == 2026 else 1
                    quantity = max(1, round(size[customer[2]] * random.uniform(0.4, 1.6)))
                    lines.append([len(orders), n, product, quantity,
                                  round(amount * rise, 2), round(cost * cost_rise, 2)])
        day += timedelta(days=1)

    write("province", ["province_id", "province_name"], provinces)
    write("city", ["city_id", "city_name", "province_id"], cities)
    write("customer", ["customer_id", "customer_name", "segment", "city_id"], customers)
    write("sales_rep", ["rep_id", "rep_name"], [[r, f"Rep {r}"] for r in range(1, 6)])
    write("category", ["category_id", "category_name"], categories)
    write("supplier", ["supplier_id", "supplier_name"], [[s, f"Supplier {s}"] for s in range(1, 7)])
    write("product", ["product_id", "product_name", "category_id", "supplier_id"], products)
    write("customer_order", ["order_id", "order_date", "customer_id", "rep_id"], orders)
    write("order_line", ["order_id", "line_no", "product_id", "quantity", "unit_price", "unit_cost"], lines)


if __name__ == "__main__":
    main()
