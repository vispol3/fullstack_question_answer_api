from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated, List

from app.models import User
from app.schemas import UserRead,UserUpdate
from app.dependencies import get_current_user, get_current_admin
from app.database import get_database
from app.crud import update_me, get_user_by_id

router=APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserRead)
async def get_me(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user

@router.patch("/me", response_model=UserRead)
async def patch_me(current_user: Annotated[User, Depends(get_current_user)], new_user: UserUpdate, db: AsyncSession=Depends(get_database))-> UserRead:
    return await update_me(db, current_user, new_user)

@router.get("/", response_model=List[UserRead])
async def read_users(db: AsyncSession=Depends(get_database), current_admin: User = Depends(get_current_admin)):
    result= await db.execute(select(User))
    users = result.scalars().all()
    return users

@router.get("/{user_id}", response_model=UserRead)
async def read_user(user_id: int, db: AsyncSession=Depends(get_database)):
    return await get_user_by_id(db, user_id)