from decimal import Decimal, ROUND_HALF_UP


def percent_of(amount_cents, percent):
    exact = Decimal(amount_cents) * Decimal(percent) / Decimal(100)
    return int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def price_cart(items, products, promotions=()):
    subtotal = 0
    lines = []

    for item in items:
        product_id = item["product_id"]
        quantity = item["quantity"]

        if product_id not in products:
            raise ValueError(f"Unknown product {product_id}")

        price = products[product_id]["price_cents"]
        line_total = price * quantity
        subtotal = subtotal + line_total
        lines.append({
            "category": products[product_id]["category"],
            "line_total": line_total,
            "price": price,
            "quantity": quantity,
        })

    applied = []
    not_applied = []
    total = subtotal

    for promo in promotions:
        if promo["type"] == "percent_off_category":
            category_total = 0
            for line in lines:
                if line["category"] == promo["category"]:
                    category_total = category_total + line["line_total"]

            if category_total == 0:
                not_applied.append({"promotion": promo["name"], "reason": "No qualifying items in cart"})
            else:
                saved = percent_of(category_total, promo["percent"])
                applied.append({"promotion": promo["name"], "saved_cents": saved})
                total = total - saved

        elif promo["type"] == "buy_x_get_y_category":
            unit_prices = []
            for line in lines:
                if line["category"] == promo["category"]:
                    unit_prices.extend([line["price"]] * line["quantity"])

            group_size = promo["buy_qty"] + promo["get_qty"]
            free_count = (len(unit_prices) // group_size) * promo["get_qty"]

            if free_count == 0:
                needed = group_size - len(unit_prices) % group_size
                not_applied.append({
                    "promotion": promo["name"],
                    "reason": f"Add {needed} more qualifying item(s) to get one free",
                })
            else:
                unit_prices.sort()
                saved = sum(unit_prices[:free_count])
                applied.append({"promotion": promo["name"], "saved_cents": saved})
                total = total - saved

    return {
        "subtotal_cents": subtotal,
        "applied": applied,
        "not_applied": not_applied,
        "total_cents": total,
    }