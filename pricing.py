from datetime import date
from decimal import Decimal, ROUND_HALF_UP

ITEM_LEVEL_TYPES = {"percent_off_category", "buy_x_get_y_category"}


def percent_of(amount_cents, percent):
    exact = Decimal(amount_cents) * Decimal(percent) / Decimal(100)
    return int(exact.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def format_dollars(cents):
    return f"${cents // 100}.{cents % 100:02d}"


def inactive_reason(promo, today):
    starts = promo.get("starts_on")
    ends = promo.get("ends_on")
    if starts and today < starts:
        return f"Starts on {starts.isoformat()}"
    if ends and today > ends:
        return f"Expired on {ends.isoformat()}"
    return None


def price_cart(items, products, promotions=(), today=None):
    if today is None:
        today = date.today()

    subtotal = 0          # ← was missing
    lines = []            # ← was missing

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

    # Item-level promotions always run before order-level ones,
    # whatever order they are stored in.
    item_level = [p for p in promotions if p["type"] in ITEM_LEVEL_TYPES]
    order_level = [p for p in promotions if p["type"] not in ITEM_LEVEL_TYPES]

    for promo in item_level + order_level:
        reason = inactive_reason(promo, today)                                  # ← NEW
        if reason:                                                              # ← NEW
            not_applied.append({"promotion": promo["name"], "reason": reason})  # ← NEW
            continue                                                            # ← NEW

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

            if len(unit_prices) == 0:
                not_applied.append({"promotion": promo["name"], "reason": "No qualifying items in cart"})
            elif free_count == 0:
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

        elif promo["type"] == "fixed_off_min_spend":
            if total >= promo["min_spend_cents"]:
                saved = min(promo["amount_cents"], total)
                applied.append({"promotion": promo["name"], "saved_cents": saved})
                total = total - saved
            else:
                short_by = promo["min_spend_cents"] - total
                not_applied.append({
                    "promotion": promo["name"],
                    "reason": f"Spend {format_dollars(short_by)} more to qualify",
                })

    return {
        "subtotal_cents": subtotal,
        "applied": applied,
        "not_applied": not_applied,
        "total_cents": total,
    }