
from sqlalchemy.orm import Session

from product_service.models import Product


def find_product(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.id == product_id
    ).first()


def get_all_products(db: Session):
    return db.query(Product).all()


def add_product(
    db: Session,
    name: str,
    price: float,
    stock: int
):
    new_product = Product(
        name=name,
        price=price,
        stock=stock
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


def delete_product(db: Session, product_id: int):
    product = find_product(db, product_id)

    if product is None:
        return None

    db.delete(product)
    db.commit()

    return product
