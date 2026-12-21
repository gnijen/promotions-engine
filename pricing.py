def price_cart(items, products):
    subtotal = 0

    for item in items:
        product_id = item["product_id"]
        quantity = item["quantity"]

        if product_id not in products:
            raise ValueError(f"Unknown product {product_id}")

        price = products[product_id]["price_cents"]
        subtotal = subtotal + price * quantity

    return {
        "subtotal_cents": subtotal,
        "applied": [],
        "not_applied": [],
        "total_cents": subtotal,
    }