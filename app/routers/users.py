from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated, List

from app.models import User
from app.schemas import UserRead
from app.security import get_current_user, get_current_admin
from app.database import get_database

router=APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserRead)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user

@router.get("/", response_model=List[UserRead])
async def read_users(db: AsyncSession=Depends(get_database), current_admin: User = Depends(get_current_admin)):
    result= await db.execute(select(User))
    users = result.scalars().all()
    return users