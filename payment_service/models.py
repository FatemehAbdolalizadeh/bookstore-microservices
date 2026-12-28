
from sqlalchemy import Column, Integer, Numeric, String, DateTime, CheckConstraint
from sqlalchemy.sql import func

from payment_service.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(50), nullable=False, default="successful")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("amount > 0", name="check_payment_amount_positive"),
    )
