from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session

from db import get_session
from models.schemas import Token, UserPublic
from models.tables import User
from rate_limit import limiter
from security.auth import authenticate_user, create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/token", response_model=Token)
@limiter.limit("10/minute")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = authenticate_user(session, form.username, form.password)
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuário ou senha incorretos")
    return Token(access_token=create_access_token(user.username))


@router.get("/me", response_model=UserPublic)
def me(user: User = Depends(get_current_user)):
    return user
