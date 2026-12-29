from prometheus_fastapi_instrumentator import Instrumentator

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from user_service.database import SessionLocal, create_tables
from user_service.models import User as UserModel

from passlib.context import CryptContext
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

app = FastAPI()
@app.on_event("startup")
def startup_event():
    create_tables()
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

SECRET_KEY = "my-secret-key-change-later"
ALGORITHM = "HS256"
security = HTTPBearer()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_access_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        user_id = int(payload.get("sub"))

    except (JWTError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.query(UserModel).filter(
        UserModel.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return user
class UserCreate(BaseModel):
    id: int
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
class UserUpdate(BaseModel):
    name: str
    email: EmailStr

@app.get("/")
def home():
    return {"message": "Welcome to User Service!"}


@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(UserModel).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
        for user in users
    ]


@app.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(
        UserModel.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email
    }


@app.post("/users")
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(UserModel).filter(
        UserModel.id == user.id
    ).first()

    if existing_user is not None:
        raise HTTPException(
            status_code=400,
            detail="User ID already exists"
        )

    existing_email = db.query(UserModel).filter(
        UserModel.email == str(user.email).lower()
    ).first()

    if existing_email is not None:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = UserModel(
        id=user.id,
        name=user.name,
        email=str(user.email).lower(),
        password_hash=pwd_context.hash(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully!",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email
        }
    }


@app.post("/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(UserModel).filter(
        UserModel.email == str(credentials.email).lower()
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not pwd_context.verify(
        credentials.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token({
        "sub": str(user.id)
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }
@app.get("/profile")
def get_profile(
    current_user: UserModel = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email
    }
@app.put("/profile")
def update_profile(
    user_data: UserUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing_email = db.query(UserModel).filter(
        UserModel.email == str(user_data.email).lower(),
        UserModel.id != current_user.id
    ).first()

    if existing_email is not None:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    current_user.name = user_data.name
    current_user.email = str(user_data.email).lower()

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully!",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email
        }
    }


Instrumentator().instrument(app).expose(app)
