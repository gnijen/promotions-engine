# Cart Pricing & Promotions Engine

A pricing service for an online pet store: it takes a cart and works out what the customer pays, showing which promotions were applied and why the others were not. Built to learn the promotions domain (evaluation, stacking rules, money handling) the way a real e-commerce promotions team handles it.

**Status:** backend complete and tested; React page in progress.

## What it does

`POST /cart/price` takes product IDs and quantities (never prices: the server owns prices) and returns a receipt:

```json
{
  "subtotal_cents": 13394,
  "applied": [
    {"promotion": "20% off dog food", "saved_cents": 2200},
    {"promotion": "Buy 3, get 4th free on toys", "saved_cents": 599}
  ],
  "not_applied": [
    {"promotion": "Black Friday: 30% off cat food", "reason": "Expired on 2026-11-30"}
  ],
  "total_cents": 10595
}
```

## Promotion rules

| Type | Example | Rule |
|---|---|---|
| Percent off a category | 20% off dog food | Applies to every item in the category |
| Buy X get Y | Buy 3, get 4th free on toys | Counts units across the category; the cheapest units are free |
| Fixed off with minimum spend | $10 off orders of $49+ | Minimum is checked after item-level discounts |

- **Dates:** each promotion has optional start and end dates (inclusive). Outside them it is skipped, with a reason.
- **Stackable vs exclusive:** promotions stack by default. At most one exclusive promotion applies; each candidate is tried with all stackable ones, and the lowest total wins.

## Design decisions

- **Money in integer cents**, rounded half up with `Decimal`. Floats can't represent money exactly, and Python's `round()` uses banker's rounding.
- **Item-level discounts always run before order-level ones**, whatever order promotions are stored in. A regression test proves the order can't change the price.
- **The server owns prices.** The cart sends only product IDs and quantities, so a client can't change what it pays.
- **Pricing is a pure function.** `price_cart(items, products, promotions, today)` has no web code, no database and no clock inside, so any scenario (including any date) is easy to test. Only `main.py` reads the real date.
- **Honest explanations.** Every promotion that didn't apply says why: no qualifying items, how much more to spend, expired, or a better exclusive offer won.
- **Validation at the edge.** Quantities must be 1–100 and products must exist, otherwise the API returns 422.

## Running it

```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Interactive API docs: http://127.0.0.1:8000/docs

## Tests

```
pytest -v
```

18 tests covering each promotion type, rounding, date boundaries (including the last day), empty categories, promotion order and exclusive offers.

## Next

- React page: choose quantities, price the cart, show the receipt
- API tests and CI with GitHub Actions
- Coupon codes, Postgres storage, an admin endpoint for creating promotions
