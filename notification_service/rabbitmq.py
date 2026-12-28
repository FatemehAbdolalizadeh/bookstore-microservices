import os
import json
import aio_pika

from notification_service.database import SessionLocal
from notification_service.models import Notification as NotificationModel


RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    "amqp://guest:guest@localhost:5672/"
)
QUEUE_NAME = "payment_notifications"


async def consume_notifications():
    connection = await aio_pika.connect_robust(RABBITMQ_URL)
    print("Notification Consumer connected to RabbitMQ!", flush=True)

    channel = await connection.channel()
    await channel.set_qos(prefetch_count=10)

    queue = await channel.declare_queue(
        QUEUE_NAME,
        durable=True
    )
    print("Waiting for payment notifications...", flush=True)
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body.decode())

                db = SessionLocal()

                try:
                    existing = (
                        db.query(NotificationModel)
                        .filter(
                            NotificationModel.payment_id == data["payment_id"]
                        )
                        .first()
                    )

                    if existing is None:
                        notification = NotificationModel(
                            user_id=data["user_id"],
                            payment_id=data["payment_id"],
                            message=data["message"],
                            status="pending"
                        )

                        db.add(notification)
                        db.commit()

                        print("Notification received and saved!", flush=True)

                except Exception as e:
                    db.rollback()
                    print(f"Notification save failed: {e}", flush=True)
                    raise

                finally:
                    db.close()