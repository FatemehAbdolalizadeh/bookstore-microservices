from prometheus_fastapi_instrumentator import Instrumentator
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from product_service.database import SessionLocal, create_tables
from product_service.models import Product as ProductModel

app = FastAPI()
Instrumentator().instrument(app).expose(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
def startup_event():
    create_tables()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ProductCreate(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


class ProductUpdate(BaseModel):
    name: str = Field(min_length=2)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)


@app.get("/")
def home():
    return {"message": "Welcome to Product Service!"}


@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    return db.query(ProductModel).all()
@app.get("/products/search")
def search_products(
    name: str,
    db: Session = Depends(get_db)
):
    products = db.query(ProductModel).filter(
        ProductModel.name.ilike(f"%{name}%")
    ).all()

    return products

@app.get("/products/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(ProductModel).filter(
        ProductModel.id == product_id
    ).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@app.post("/products")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = ProductModel(
        name=product.name,
        price=product.price,
        stock=product.stock
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {
        "message": "Product added successfully!",
        "product": new_product
    }


@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
):
    existing_product = db.query(ProductModel).filter(
        ProductModel.id == product_id
    ).first()

    if existing_product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    existing_product.name = product.name
    existing_product.price = product.price
    existing_product.stock = product.stock

    db.commit()
    db.refresh(existing_product)

    return {
        "message": "Product updated successfully!",
        "product": existing_product
    }


@app.delete("/products/{product_id}")
def remove_product(product_id: int, db: Session = Depends(get_db)):
    deleted_product = db.query(ProductModel).filter(
        ProductModel.id == product_id
    ).first()

    if deleted_product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(deleted_product)
    db.commit()

    return {
        "message": "Product deleted successfully!",
        "product": deleted_product
    }

