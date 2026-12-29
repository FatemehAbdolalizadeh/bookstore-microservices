from prometheus_fastapi_instrumentator import Instrumentator

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import httpx
import asyncio
from notification_service.rabbitmq import consume_notifications
from notification_service.database import SessionLocal, create_tables
from notification_service.models import Notification as NotificationModel
from contextlib import asynccontextmanager
PAYMENT_SERVICE_URL = "http://127.0.0.1:8003"


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    print("Starting Notification Consumer...", flush=True)

    consumer_task = asyncio.create_task(consume_notifications())

    yield

    consumer_task.cancel()
    try:
        await consumer_task
    except asyncio.CancelledError:
        print("Notification Consumer stopped.", flush=True)


app = FastAPI(lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class NotificationCreate(BaseModel):
    id: int
    user_id: int
    payment_id: int
    message: str
    status: str
class NotificationUpdate(BaseModel):
    status: str

@app.get("/")
def home():
    return {"message": "Welcome to Notification Service!"}


@app.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    return db.query(NotificationModel).all()


@app.get("/notifications/{notification_id}")
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    notification = (
        db.query(NotificationModel)
        .filter(NotificationModel.id == notification_id)
        .first()
    )

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return notification


@app.post("/notifications")
async def create_notification(
    notification: NotificationCreate,
    db: Session = Depends(get_db)
):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{PAYMENT_SERVICE_URL}/payments/{notification.payment_id}"
            )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Payment Service is unavailable"
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    response.raise_for_status()

    existing_notification = (
        db.query(NotificationModel)
        .filter(NotificationModel.id == notification.id)
        .first()
    )

    if existing_notification is not None:
        raise HTTPException(
            status_code=400,
            detail="Notification ID already exists"
        )

    if notification.status not in ["pending", "sent", "failed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid notification status"
        )

    new_notification = NotificationModel(
        id=notification.id,
        user_id=notification.user_id,
        payment_id=notification.payment_id,
        message=notification.message,
        status=notification.status
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return {
        "message": "Notification created successfully!",
        "notification": new_notification
    }
@app.put("/notifications/{notification_id}")
def update_notification(
    notification_id: int,
    notification_update: NotificationUpdate,
    db: Session = Depends(get_db)
):
    notification = (
        db.query(NotificationModel)
        .filter(NotificationModel.id == notification_id)
        .first()
    )

    if notification is None:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    if notification_update.status not in ["pending", "sent", "failed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid notification status"
        )

    notification.status = notification_update.status

    db.commit()
    db.refresh(notification)

    return {
        "message": "Notification status updated successfully!",
        "notification": notification
    }


Instrumentator().instrument(app).expose(app)
