from datetime import date

PRODUCTS = {
    1: {"name": "Pedigree Adult 30lb", "category": "dog-food", "price_cents": 5499},
    2: {"name": "Pedigree Adult 12lb", "category": "dog-food", "price_cents": 2499},
    3: {"name": "Friskies Cat Food", "category": "cat-food", "price_cents": 1499},
    4: {"name": "Play Rope", "category": "toys", "price_cents": 599},
    5: {"name": "Fetch Ball", "category": "toys", "price_cents": 899},
    6: {"name": "Xmas Toy", "category": "toys", "price_cents": 1299},
}

PROMOTIONS = [
    {
        "id": 1,
        "name": "20% off dog food",
        "type": "percent_off_category",
        "category": "dog-food",
        "percent": 20,
        "starts_on": date(2026, 12, 1),
        "ends_on": date(2027, 6, 30),
    },
    {
        "id": 2,
        "name": "Buy 3, get 4th free on toys",
        "type": "buy_x_get_y_category",
        "category": "toys",
        "buy_qty": 3,
        "get_qty": 1,
        "starts_on": date(2026, 12, 1),
        "ends_on": date(2027, 6, 30),
    },
    {
        "id": 3,
        "name": "$10 off orders of $49+",
        "type": "fixed_off_min_spend",
        "amount_cents": 1000,
        "min_spend_cents": 4900,
        "stackable": False,
        "starts_on": date(2026, 1, 1),
        "ends_on": date(2027, 12, 31),
    },
    {
        "id": 4,
        "name": "Black Friday: 30% off cat food",
        "type": "percent_off_category",
        "category": "cat-food",
        "percent": 30,
        "starts_on": date(2026, 11, 27),
        "ends_on": date(2026, 11, 30),
    },
    {
        "id": 5,
        "name": "$15 off orders of $75+",
        "type": "fixed_off_min_spend",
        "amount_cents": 1500,
        "min_spend_cents": 7500,
        "stackable": False,
        "starts_on": date(2026, 12, 1),
        "ends_on": date(2027, 6, 30),
    },
]