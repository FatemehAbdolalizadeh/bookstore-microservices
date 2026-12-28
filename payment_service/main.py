
from sqlalchemy.orm import Session
from payment_service.models import Payment


def find_payment(db: Session, payment_id: int):
    return db.query(Payment).filter(Payment.id == payment_id).first()


def get_all_payments(db: Session):
    return db.query(Payment).all()


def create_payment(
    db: Session,
    payment_id: int,
    order_id: int,
    amount: float,
    status: str
):
    new_payment = Payment(
        id=payment_id,
        order_id=order_id,
        amount=amount,
        status=status
    )

    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return new_payment
