
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from notification_service.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    payment_id = Column(Integer, nullable=False)
    message = Column(String(500), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
