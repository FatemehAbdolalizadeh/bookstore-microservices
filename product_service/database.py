
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:admin@localhost:5433/product_db"
)

engine = create_engine(DATABASE_URL)

with engine.connect() as connection:
    print("Product Database Connected Successfully!")

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def create_tables():
    Base.metadata.create_all(bind=engine)
