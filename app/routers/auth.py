from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import UserCreate, UserOut, Token, RefreshTokenRequest
from app.utils.auth import (
    hash_password,
    verify_password,
    create_tokens,
    decode_refresh_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])

# -------- Register --------
@router.post("/register", response_model=UserOut)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_in.email))
    existing = result.scalars().first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(email=user_in.email, hashed_password=hash_password(user_in.password))
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

# -------- Login --------
@router.post("/login", response_model=Token)
async def login(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == user_in.email))
    user = result.scalars().first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token, refresh_token = create_tokens(user.id)
    return Token(access_token=access_token, refresh_token=refresh_token)

# -------- Refresh Token --------
@router.post("/refresh", response_model=Token)
async def refresh_token(request: RefreshTokenRequest):
    payload = decode_refresh_token(request.refresh_token)
    user_id = int(payload.get("sub"))
    access_token, refresh_token = create_tokens(user_id)
    return Token(access_token=access_token, refresh_token=refresh_token)

# -------- Logout --------
blacklisted_tokens: set[str] = set()  # in production, use Redis or DB

@router.post("/logout")
async def logout(token: str = Depends(get_current_user)):
    # Here we just blacklist refresh token (you can do both)
    blacklisted_tokens.add(token)
    return {"msg": "Logged out successfully"}

# -------- Protected Route Example --------
@router.get("/me", response_model=UserOut)
async def read_users_me(
    user_id: int = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
