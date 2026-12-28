
from sqlalchemy.orm import Session
from notification_service.models import Notification


def find_notification(db: Session, notification_id: int):
    return (
        db.query(Notification)
        .filter(Notification.id == notification_id)
        .first()
    )


def get_all_notifications(db: Session):
    return db.query(Notification).all()


def create_notification(
    db: Session,
    notification_id: int,
    user_id: int,
    payment_id: int,
    message: str,
    status: str
):
    new_notification = Notification(
        id=notification_id,
        user_id=user_id,
        payment_id=payment_id,
        message=message,
        status=status
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification
