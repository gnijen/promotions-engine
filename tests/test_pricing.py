from datetime import date

import pytest

from catalog import PRODUCTS
from pricing import price_cart

DOG_FOOD_20 = {"id": 1, "name": "20% off dog food", "type": "percent_off_category",
               "category": "dog-food", "percent": 20}
TOYS_BUY3_GET1 = {"id": 2, "name": "Buy 3, get 4th free on toys", "type": "buy_x_get_y_category",
                  "category": "toys", "buy_qty": 3, "get_qty": 1}
TEN_OFF_49 = {"id": 3, "name": "$10 off orders of $49+", "type": "fixed_off_min_spend",
              "amount_cents": 1000, "min_spend_cents": 4900}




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
    result = price_cart(items, PRODUCTS, [DOG_FOOD_20])
    assert result["applied"] == [{"promotion": "20% off dog food", "saved_cents": 2200}]
    assert result["total_cents"] == 11194


def test_percent_off_not_applied_without_dog_food():
    items = [{"product_id": 4, "quantity": 2}]
    result = price_cart(items, PRODUCTS, [DOG_FOOD_20])
    assert result["applied"] == []
    assert result["not_applied"][0]["reason"] == "No qualifying items in cart"
    assert result["total_cents"] == 1198




def test_buy3_get1_cheapest_toy_free():
    items = [
        {"product_id": 4, "quantity": 1},   
        {"product_id": 5, "quantity": 2},   
        {"product_id": 6, "quantity": 1},   
    ]
    result = price_cart(items, PRODUCTS, [TOYS_BUY3_GET1])
    assert result["applied"] == [{"promotion": "Buy 3, get 4th free on toys", "saved_cents": 599}]
    assert result["total_cents"] == 3696 - 599


def test_buy3_get1_not_applied_with_three_toys():
    items = [{"product_id": 4, "quantity": 3}]
    result = price_cart(items, PRODUCTS, [TOYS_BUY3_GET1])
    assert result["applied"] == []
    assert result["not_applied"][0]["reason"] == "Add 1 more qualifying item(s) to get one free"


def test_buy3_get1_eight_toys_two_free():
    items = [{"product_id": 4, "quantity": 8}]
    result = price_cart(items, PRODUCTS, [TOYS_BUY3_GET1])
    assert result["applied"][0]["saved_cents"] == 599 * 2


def test_buy3_get1_no_toys_says_no_qualifying_items():
    items = [{"product_id": 3, "quantity": 1}]
    result = price_cart(items, PRODUCTS, [TOYS_BUY3_GET1])
    assert result["not_applied"][0]["reason"] == "No qualifying items in cart"




def test_ten_off_applies_at_49_or_more():
    items = [{"product_id": 2, "quantity": 2}]          
    result = price_cart(items, PRODUCTS, [TEN_OFF_49])
    assert result["applied"] == [{"promotion": "$10 off orders of $49+", "saved_cents": 1000}]
    assert result["total_cents"] == 3998


def test_ten_off_checks_total_after_item_discounts():
    items = [{"product_id": 1, "quantity": 1}]          
    result = price_cart(items, PRODUCTS, [DOG_FOOD_20, TEN_OFF_49])
    assert result["total_cents"] == 4399
    assert result["not_applied"][0]["reason"] == "Spend $5.01 more to qualify"


def test_promotion_order_in_list_does_not_change_price():
    items = [{"product_id": 1, "quantity": 1}]
    normal = price_cart(items, PRODUCTS, [DOG_FOOD_20, TEN_OFF_49])
    reversed_order = price_cart(items, PRODUCTS, [TEN_OFF_49, DOG_FOOD_20])
    assert reversed_order["total_cents"] == normal["total_cents"] == 4399




DATED_DOG_FOOD = {**DOG_FOOD_20, "starts_on": date(2026, 12, 1), "ends_on": date(2026, 12, 31)}
DOG_FOOD_CART = [{"product_id": 1, "quantity": 1}]          


def test_promotion_applies_inside_its_dates():
    result = price_cart(DOG_FOOD_CART, PRODUCTS, [DATED_DOG_FOOD], today=date(2026, 12, 15))
    assert result["applied"][0]["saved_cents"] == 1100


def test_promotion_applies_on_its_last_day():
    result = price_cart(DOG_FOOD_CART, PRODUCTS, [DATED_DOG_FOOD], today=date(2026, 12, 31))
    assert result["applied"][0]["saved_cents"] == 1100


def test_expired_promotion_not_applied():
    result = price_cart(DOG_FOOD_CART, PRODUCTS, [DATED_DOG_FOOD], today=date(2027, 1, 1))
    assert result["applied"] == []
    assert result["not_applied"][0]["reason"] == "Expired on 2026-12-31"
    assert result["total_cents"] == 5499


def test_future_promotion_not_applied():
    result = price_cart(DOG_FOOD_CART, PRODUCTS, [DATED_DOG_FOOD], today=date(2026, 11, 30))
    assert result["not_applied"][0]["reason"] == "Starts on 2026-12-01"




TEN_OFF_49_EXCL = {**TEN_OFF_49, "stackable": False}
FIFTEEN_OFF_75_EXCL = {"id": 5, "name": "$15 off orders of $75+", "type": "fixed_off_min_spend",
                       "amount_cents": 1500, "min_spend_cents": 7500, "stackable": False}


def test_best_exclusive_offer_wins():
    items = [{"product_id": 1, "quantity": 2}]          
    result = price_cart(items, PRODUCTS, [TEN_OFF_49_EXCL, FIFTEEN_OFF_75_EXCL])
    assert result["applied"] == [{"promotion": "$15 off orders of $75+", "saved_cents": 1500}]
    assert result["total_cents"] == 9498
    assert {"promotion": "$10 off orders of $49+",
            "reason": "A better exclusive offer was applied"} in result["not_applied"]


def test_exclusive_still_combines_with_stackable():
    items = [{"product_id": 1, "quantity": 2}]          
    result = price_cart(items, PRODUCTS, [DOG_FOOD_20, FIFTEEN_OFF_75_EXCL])
    assert len(result["applied"]) == 2
    assert result["total_cents"] == 7298


def test_losing_exclusive_that_never_qualified_keeps_its_own_reason():
    items = [{"product_id": 2, "quantity": 2}]          
    result = price_cart(items, PRODUCTS, [TEN_OFF_49_EXCL, FIFTEEN_OFF_75_EXCL])
    assert result["total_cents"] == 3998
    assert {"promotion": "$15 off orders of $75+",
            "reason": "Spend $25.02 more to qualify"} in result["not_applied"]