from prometheus_fastapi_instrumentator import Instrumentator

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
import httpx
import json
import os
import aio_pika
from payment_service.database import SessionLocal, create_tables
from payment_service.models import Payment as PaymentModel

ORDER_SERVICE_URL = os.getenv(
    "ORDER_SERVICE_URL",
    "http://127.0.0.1:8002"
)

RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    "amqp://guest:guest@localhost:5672/"
)

app = FastAPI()
@app.on_event("startup")
def startup_event():
    create_tables()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
class PaymentCreate(BaseModel):
    id: int
    order_id: int
    amount: float = Field(gt=0)
    simulate_failure: bool = False
@app.get("/")
def home():
    return {"message": "Welcome to Payment Service!"}
@app.get("/payments")
def get_payments(db: Session = Depends(get_db)):
    return db.query(PaymentModel).all()
@app.get("/payments/{payment_id}")
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = (
        db.query(PaymentModel)
        .filter(PaymentModel.id == payment_id)
        .first()
    )
    if payment is None:
        raise HTTPException(status_code=404, detail="Payment not found")

    return payment
@app.post("/payments")
async def create_payment(
    payment: PaymentCreate,
    db: Session = Depends(get_db)
):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{ORDER_SERVICE_URL}/orders/{payment.order_id}"
            )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Order Service is unavailable"
        )

    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Order not found")

    response.raise_for_status()

    existing_payment = (
        db.query(PaymentModel)
        .filter(PaymentModel.id == payment.id)
        .first()
    )

    if existing_payment is not None:
        raise HTTPException(
            status_code=400,
            detail="Payment ID already exists"
        )

    status = "failed" if payment.simulate_failure else "successful"

    new_payment = PaymentModel(
        id=payment.id,
        order_id=payment.order_id,
        amount=payment.amount,
        status=status
    )

    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)
    
    order_data = response.json()

    notification_data = {
        "user_id": order_data["user_id"],
        "payment_id": new_payment.id,
        "message": f"Payment for order {payment.order_id} was {status}."
    }

    try:
        connection = await aio_pika.connect_robust(RABBITMQ_URL)

        async with connection:
            channel = await connection.channel()

            queue = await channel.declare_queue(
                "payment_notifications",
                durable=True
            )

            await channel.default_exchange.publish(
                aio_pika.Message(
                    body=json.dumps(notification_data).encode(),
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT
                ),
                routing_key=queue.name
            )

    except Exception as e:
        print(f"RabbitMQ publishing failed: {e}")
    return {
        "message": "Payment created successfully!",
        "payment": new_payment
    }


Instrumentator().instrument(app).expose(app)
