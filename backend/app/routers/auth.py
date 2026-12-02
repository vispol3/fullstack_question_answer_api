from fastapi import APIRouter, status, Depends, HTTPException
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from jose import JWTError

from app.crud import authenticate_user, create_user, get_user_by_id
from app.schemas import UserCreateRequsest, Token, UserRead
from app.database import get_database
from app.security import  create_access_token, create_refresh_token, decode_token

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreateRequsest, db: AsyncSession=Depends(get_database)):
    return await create_user(db, user)

@router.post("/login", status_code=status.HTTP_200_OK, response_model=Token)
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: AsyncSession = Depends(get_database)):
    user = await authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        data={"sub": user.username, "id": str(user.id)}
    )
    refresh_token = create_refresh_token(
        data={"sub": user.username, "id": str(user.id)}
    )

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/refresh", status_code=status.HTTP_201_CREATED, response_model=Token)
async def refresh_token(refresh_token: str, db: AsyncSession=Depends(get_database)):
    try:
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type"
            )
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
    except JWTError:
        raise HTTPException(status_code=401, detail="Refresh token expired or not valid")
    
    new_access_token = create_access_token(username=username, user_id=user_id, expires_date=timedelta(minutes=30))
    new_refresh_token = create_refresh_token(username=username, user_id=user_id)

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.get("/get_user_by_id/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_database)):
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User with this ID does not exists."
        )
    return user