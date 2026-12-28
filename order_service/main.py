
from sqlalchemy.orm import Session
from order_service.models import Order


def find_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()


def get_all_orders(db: Session):
    return db.query(Order).all()


def create_order(
    db: Session,
    order_id: int,
    user_id: int,
    product_id: int,
    quantity: int,
    status: str = "pending"
):
    new_order = Order(
        id=order_id,
        user_id=user_id,
        product_id=product_id,
        quantity=quantity,
        status=status
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order


def update_order_status(db: Session, order: Order, status: str):
    order.status = status
    db.commit()
    db.refresh(order)

    return order
