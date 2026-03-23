from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.crud import get_all_questions, create_question, get_question_by_id, get_question_by_tag, update_question, del_question, set_question_vote
from app.database import get_database
from app.schemas import QuestionRead, QuestionCreate, QuestionReadFull, QuestionUpdate, VoteCreate, PaginatedResponse
from app.security import get_current_user, get_question_for_owner
from app.models import User, Question

router = APIRouter(prefix="/questions", tags=["questions"])

@router.post("/", response_model=QuestionRead, status_code=status.HTTP_201_CREATED)
async def add_question(question: QuestionCreate, current_user: User = Depends(get_current_user), db: AsyncSession=Depends(get_database)):
    return await create_question(db, question, current_user.id)

@router.get("/", response_model=PaginatedResponse, status_code=status.HTTP_200_OK)
async def get_questions(limit: int = 10, offset: int =0, sort: str ="newest", search: Optional[str] = None, db:AsyncSession=Depends(get_database)):
    questions, total = await get_all_questions(db, offset, limit, sort, search)
    return PaginatedResponse(items=questions, total=total, limit=limit, offset=offset, sort=sort, search=search)

@router.get("/{question_id}", response_model=QuestionReadFull, status_code=status.HTTP_200_OK)
async def get_question(question_id: int, db: AsyncSession=Depends(get_database)):
    return await get_question_by_id(db, question_id)

@router.get("/tag/{tag_name}", response_model=List[QuestionRead], status_code=status.HTTP_200_OK)
async def get_question_with_tag(tag_name: str, db: AsyncSession=Depends(get_database)):
    return await get_question_by_tag(db, tag_name)

@router.patch("/{question_id}", response_model=QuestionRead)
async def patch_question(
    question_data: QuestionUpdate, 
    question: Question = Depends(get_question_for_owner), 
    db: AsyncSession=Depends(get_database)):
    return await update_question(db, question, question_data)

@router.delete("/{question_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(
    question: Question=Depends(get_question_for_owner), 
    db: AsyncSession=Depends(get_database)):
    return await del_question(db, question)

@router.post("/{question_id}/vote", status_code=status.HTTP_200_OK)
async def vote(
    question_id: int, 
    vote_data: VoteCreate, 
    db: AsyncSession=Depends(get_database), 
    user: User = Depends(get_current_user)):
    return await set_question_vote(db, user.id, question_id, vote_data.value)