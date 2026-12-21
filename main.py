from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from catalog import PRODUCTS, PROMOTIONS      
from pricing import price_cart
from datetime import date

app = FastAPI()


class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=100)


class Cart(BaseModel):
    items: list[CartItem]


@app.get("/products")
def list_products():
    return [{"id": pid, **product} for pid, product in PRODUCTS.items()]


@app.post("/cart/price")
def price(cart: Cart):
    items = [item.model_dump() for item in cart.items]
    try:
        return price_cart(items, PRODUCTS, PROMOTIONS, date.today())
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))