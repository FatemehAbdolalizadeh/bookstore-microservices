from prometheus_fastapi_instrumentator import Instrumentator
from pybreaker import CircuitBreakerError
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import httpx
import pybreaker
import asyncio
import os
from tenacity import retry, stop_after_attempt, wait_fixed, retry_if_exception_type
from order_service.database import SessionLocal, create_tables
from order_service.models import Order as OrderModel

app = FastAPI()
@app.on_event("startup")
def startup_event():
    create_tables()
PRODUCT_SERVICE_URL = os.getenv(
    "PRODUCT_SERVICE_URL",
    "http://127.0.0.1:8000"
)

USER_SERVICE_URL = os.getenv(
    "USER_SERVICE_URL",
    "http://127.0.0.1:8001"
)

PAYMENT_SERVICE_URL = os.getenv(
    "PAYMENT_SERVICE_URL",
    "http://127.0.0.1:8003"
)
payment_breaker = pybreaker.CircuitBreaker(
    fail_max=3,
    reset_timeout=30
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class OrderCreate(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    status: str = "pending"


class OrderUpdate(BaseModel):
    status: str


@app.get("/")
def home():
    return {"message": "Welcome to Order Service!"}


@app.get("/orders")
def get_orders(db: Session = Depends(get_db)):
    return db.query(OrderModel).all()


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{PRODUCT_SERVICE_URL}/products/{product_id}"
            )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Product Service is unavailable"
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")

    response.raise_for_status()
    return response.json()


@app.get("/orders/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(OrderModel).filter(
        OrderModel.id == order_id
    ).first()

    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    return order

   
def send_payment_sync(payment_amount, order_id):
    print(f"Trying to send payment for order {order_id}...")
    with httpx.Client() as client:
        response = client.post(
            f"{PAYMENT_SERVICE_URL}/payments",
            json={
                "id": order_id,
                "order_id": order_id,
                "amount": payment_amount,
                "simulate_failure": False
            }
        )
        response.raise_for_status()
        return response


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(2),
    retry=retry_if_exception_type((
        httpx.RequestError,
        httpx.HTTPStatusError
    )),
    reraise=True
)

async def create_payment_request(payment_amount, order_id):
    print(f"Starting payment request for order {order_id}")

    return await asyncio.to_thread(
        payment_breaker.call,
        send_payment_sync,
        payment_amount,
        order_id
    )
@app.post("/orders")
async def create_order(order: OrderCreate, db: Session = Depends(get_db)):

    if order.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )

    existing_order = db.query(OrderModel).filter(
        OrderModel.id == order.id
    ).first()

    if existing_order is not None:
        raise HTTPException(
            status_code=400,
            detail="Order ID already exists"
        )

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{PRODUCT_SERVICE_URL}/products/{order.product_id}"
            )

            user_response = await client.get(
                f"{USER_SERVICE_URL}/users/{order.user_id}"
            )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="User or Product Service is unavailable"
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Product not found")

    if user_response.status_code == 404:
        raise HTTPException(status_code=404, detail="User not found")

    response.raise_for_status()
    user_response.raise_for_status()
    product_data = response.json()
    payment_amount = product_data["price"] * order.quantity

    new_order = OrderModel(
        id=order.id,
        user_id=order.user_id,
        product_id=order.product_id,
        quantity=order.quantity,
        status=order.status
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    try:
        await create_payment_request(
            payment_amount,
            order.id
        )

    except CircuitBreakerError:
        raise HTTPException(
            status_code=503,
            detail="Payment Service circuit is open. Try again later."
        )

    except (httpx.RequestError, httpx.HTTPStatusError):
        raise HTTPException(
            status_code=502,
            detail="Payment Service failed after 3 attempts"
        )

    return {
        "message": "Order created successfully!",
        "order": new_order
    }

@app.put("/orders/{order_id}")
def update_order(
    order_id: int,
    order_update: OrderUpdate,
    db: Session = Depends(get_db)
):

    order = db.query(OrderModel).filter(
        OrderModel.id == order_id
    ).first()

    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    if order_update.status not in [
        "pending",
        "processing",
        "completed",
        "cancelled"
    ]:
        raise HTTPException(status_code=400, detail="Invalid order status")

    order.status = order_update.status

    db.commit()
    db.refresh(order)

    return {
        "message": "Order status updated successfully!",
        "order": order
    }



Instrumentator().instrument(app).expose(app)
