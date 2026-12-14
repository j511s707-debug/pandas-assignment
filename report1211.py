from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

@app.get("/products")
def get_products(size:int | None = None):
    if size is None:
        return {
            "products": products,
            "count": len(products)
        }
    if size <=0:
        raise HTTPException(status_code=400, detail="size는 0보다 커야합니다.")
    result = products[:size]
    return {
            "products": result,
            "count": len(result)
        }
@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="상품을 찾을 수 없습니다.",
    )
class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def create_product(item: Product):
    name = item.name.strip()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="상품 이름은 빈 문자열 또는 공백일 수 없습니다."

        )
    if item.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="가격은 0보다 커야 합니다.",
        )
    if item.stock < 0:
        raise HTTPException(
            status_code=400,
            detail="재고는 0 이상이어야 합니다.",
        )
    for product in products:
        if product["name"] == name:
            raise HTTPException(
                status_code=409,
                detail="동일한 이름의 상품이 이미 존재합니다.",
            )
    new_product = {
        "id": len(products) + 1,
        "name": name,
        "price": item.price,
        "stock": item.stock,
    }
    products.append(new_product)
    return new_product

@app.post("/orders", status_code=201)
def order(
    product_id: int = Form(...),
    quantity: int = Form(...),
    customer: str = Form(...),
):
    clean_customer = customer.strip()
    if not clean_customer:
        raise HTTPException(
            status_code=400,
            detail="주문자 이름은 공백일 수 없습니다.",
        )

    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="주문 수량은 1 이상이어야 합니다.",
        )

    order_product = None
    for product in products:
        if product["id"] == product_id:
            order_product = product
            break

    if order_product is None:
        raise HTTPException(
            status_code=404,
            detail="해당 상품을 찾을 수 없습니다.",
        )

    if order_product["stock"] < quantity:
        raise HTTPException(
            status_code=400,
            detail="재고가 부족합니다.",
        )

    order_product["stock"] -= quantity
    total_price = order_product["price"] * quantity

    new_order = {
        "message": "주문이 완료되었습니다.",
        "customer": clean_customer,
        "product_id": product_id,
        "product_name": order_product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": order_product["stock"],
    }
    return new_order