from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User
from backend.schemas import UserCreate, UserLogin

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


@router.post("/register")
def register(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    existing = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing:
        return {
            "message": "Username already exists"
        }

    new_user = User(
        username=user.username,
        password=user.password
    )

    db.add(new_user)
    db.commit()

    return {
        "message": "Registration Successful"
    }


@router.post("/login")
def login(
    user: UserLogin,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.username == user.username,
        User.password == user.password
    ).first()

    if not existing_user:
        return {
            "message": "Invalid Credentials"
        }

    return {
        "message": "Login Successful",
        "user_id": existing_user.id
    }