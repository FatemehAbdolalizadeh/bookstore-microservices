from sqlalchemy.orm import Session

from user_service.models import User


def find_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def find_user_by_email(db: Session, email: str):
    return db.query(User).filter(
        User.email == email.lower()
    ).first()


def get_all_users(db: Session):
    return db.query(User).all()


def create_user(
    db: Session,
    name: str,
    email: str,
    password_hash: str
):
    new_user = User(
        name=name,
        email=email.lower(),
        password_hash=password_hash
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user