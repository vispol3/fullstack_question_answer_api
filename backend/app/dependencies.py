from jose import jwt, JWTError
from typing import Annotated, Optional
from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.config import settings
from app.security import oauth_bearer
from app.database import get_database

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM

async def get_current_user(token: Annotated[str, Depends(oauth_bearer)], db: AsyncSession = Depends(get_database)):
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: str = payload.get("id")

        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token don't contain needed data",
            )
    except JWTError:
        raise HTTPException(
            status_code=401, 
            detail="Token validation ERROR"
        )
    
    query=select(User).where(User.username==username)
    result=await db.execute(query)
    user=result.scalars().first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def get_optional_current_user(
        token: Optional[str]=Depends(oauth_bearer), db: AsyncSession = Depends(get_database)
        )->Optional[User]:
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        
        query=select(User).where(User.username==username)
        result=await db.execute(query)
        user=result.scalars().first()
        return user
    except (JWTError, Exception):
        return None

async def get_current_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="You are not admin! Admin rights are required"
        )
    return current_user