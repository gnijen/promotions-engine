PRODUCTS = {
    1: {"name": "Pedigree Adult 30lb", "category":"dog-food", "price_cents": 5499},
    2: {"name": "Pedigree Adult 12lb", "category":"dog-food", "price_cents": 2499},
    3: {"name": "Friskies", "category":"cat-food", "price_cents": 1499},
    4: {"name": "Play Rope", "category":"toys", "price_cents": 599},
    5: {"name": "Fetch Ball", "category":"toys", "price_cents": 899},
    6: {"name": "Xmas toy", "category":"toys", "price_cents": 1299},
}

PROMOTIONS = [
    {
        "id": 1,
        "name": "20% off dog food",
        "type": "percent_off_category",
        "category": "dog-food",
        "percent": 20,
    },
    {
        "id": 2,
        "name": "Buy 3, get 4th free on toys",
        "type": "buy_x_get_y_category",
        "category": "toys",
        "buy_qty": 3,
        "get_qty": 1,
    },
    {
        "id": 3,
        "name": "$10 off orders of $49+",
        "type": "fixed_off_min_spend",
        "amount_cents": 1000,
        "min_spend_cents": 4900,
    },
]
