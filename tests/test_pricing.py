from pricing import price_cart
from catalog import PRODUCTS
import pytest


def test_subtotal_with_no_promotions():
    items = [
        {"product_id": 1, "quantity": 2},
        {"product_id": 4, "quantity": 4},
    ]
    result = price_cart(items, PRODUCTS)
    assert result["subtotal_cents"] == 13394
    assert result["total_cents"] == 13394

def test_unknown_product_raises():
    items = [{"product_id": 99, "quantity": 1}]
    with pytest.raises(ValueError):
        price_cart(items, PRODUCTS)