from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from typing import Annotated
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import timedelta, datetime, timezone

from app.models import User
from app.database import get_database
from app.config import settings

SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth_bearer = OAuth2PasswordBearer(tokenUrl='/auth/login')

db_dependancy = Annotated[AsyncSession, Depends(get_database())]

def get_hashed_password(password: str)->str:
    return bcrypt_context.hash(password)

def verify_password(password: str, hashed_password: str)->bool:
    return bcrypt_context.verify(password, hashed_password)

def create_access_token(data: dict):
    to_encode=data.copy()
    expires=datetime.now(timezone.utc)+ timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expires})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expires=datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({'type': 'refresh', 'exp': expires})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str)->dict | None:
    try:
        payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

async def authenticate_user(username: str, password: str, db: AsyncSession):
    query=select(User).where(User.username==username)
    result = await db.execute(query)
    user=result.scalars().first()
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user

async def get_current_user(token: Annotated[str, Depends(oauth_bearer)], db: AsyncSession = Depends(get_database)):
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

async def get_current_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403, detail="You are not admin! Admin rights are required"
        )
    return current_user

async def get_question_for_owner(
        question_id: int, 
        user: User=Depends(get_current_user), 
        db: AsyncSession=Depends(get_database)):
    
    from app.crud import get_question_by_id

    question = await get_question_by_id(db, question_id)

    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question with this ID not found!")

    if user.role !="admin" and question.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not the owner of this question!")
    return question

async def get_answer_for_owner(
        question_id: int,
        answer_id: int,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_database)
):
    from app.crud import get_answer_by_id

    answer = await get_answer_by_id(db, question_id, answer_id)

    if not answer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Answer with this ID not found!")
    
    if user.role !="admin" and answer.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not the owner of this answer!")
    return answer