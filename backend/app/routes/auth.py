import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ROLE_REFUGEE, Readiness, User
from app.schemas import LoginRequest, RegisterRequest, TokenResponse, UserOut
from app.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def new_share_slug(db: Session) -> str:
    while True:
        slug = secrets.token_urlsafe(8).lower().replace("_", "x").replace("-", "y")
        if not db.scalar(select(Readiness.id).where(Readiness.share_slug == slug)):
            return slug


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    email = body.email.lower()
    if db.scalar(select(User.id).where(func.lower(User.email) == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(
        email=email, password_hash=hash_password(body.password), full_name=body.full_name, role=body.role,
        organization=body.organization if body.role != ROLE_REFUGEE else None,
        preferred_language=body.preferred_language,
    )
    db.add(user)
    db.flush()
    if user.role == ROLE_REFUGEE:
        db.add(Readiness(user_id=user.id, share_slug=new_share_slug(db), documents={}))
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user), user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(func.lower(User.email) == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return TokenResponse(access_token=create_access_token(user), user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
