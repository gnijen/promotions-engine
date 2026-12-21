from pricing import price_cart
from catalog import PRODUCTS, PROMOTIONS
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

def test_percent_off_dog_food():
    items = [
        {"product_id": 1, "quantity": 2},
        {"product_id": 4, "quantity": 4},
    ]
    result = price_cart(items, PRODUCTS, PROMOTIONS)
    assert result["applied"] == [{"promotion": "20% off dog food", "saved_cents": 2200}]
    assert result["total_cents"] == 11194


def test_percent_off_not_applied_without_dog_food():
    items = [{"product_id": 4, "quantity": 2}]
    result = price_cart(items, PRODUCTS, PROMOTIONS)
    assert result["applied"] == []
    assert result["not_applied"][0]["reason"] == "No qualifying items in cart"
    assert result["total_cents"] == 1198