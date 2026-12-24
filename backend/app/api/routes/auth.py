"""
OZON AI Team — API Routes: Auth
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime, timedelta
from jose import jwt
from app.config import settings

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm="HS256")


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Авторизация"""
    if (
        request.username == settings.default_admin_user
        and request.password == settings.default_admin_password
    ):
        token = create_access_token({"sub": request.username, "role": "admin"})
        return TokenResponse(
            access_token=token,
            user={"name": "Администратор", "role": "admin"},
        )
    raise HTTPException(status_code=401, detail="Неверный логин или пароль")


@router.get("/me")
async def get_current_user():
    """Получить текущего пользователя"""
    return {"name": "Администратор", "role": "admin"}
