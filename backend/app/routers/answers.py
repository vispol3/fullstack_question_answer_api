from fastapi import APIRouter, status, Depends

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import AnswerCreate, AnswerRead, AnswerUpdate, VoteCreate, PaginatedAnswerResponse
from app.models import User, Answer
from app.crud import get_answers_for_question, add_answer, update_answer, del_answer, set_answer_vote, get_answer_for_owner, get_answer_by_id, set_answer_correct
from app.database import get_database
from app.dependencies import get_current_user, get_optional_current_user
from typing import Optional

router=APIRouter(prefix="/questions", tags=["answers"])

@router.post("/{question_id}/answer", response_model=AnswerRead, status_code=status.HTTP_201_CREATED)
async def create_answer(
    answer: AnswerCreate, 
    question_id: int, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession=Depends(get_database)):
    return await add_answer(db, answer, current_user, question_id)

@router.get("/{question_id}/answers", response_model=PaginatedAnswerResponse, status_code=status.HTTP_200_OK)
async def get_answers(
    question_id: int, 
    limit: int = 10,
    offset: int = 0,
    sort: str = "newest",
    user: Optional[User] = Depends(get_optional_current_user),
    db: AsyncSession=Depends(get_database)):
    answers, total = await get_answers_for_question(db, question_id, user, offset, limit, sort)
    return PaginatedAnswerResponse(items=answers, total=total, limit=limit, offset=offset, sort=sort)

@router.get("/{question_id}/answers/{answer_id}", response_model=AnswerRead, status_code=status.HTTP_200_OK)
async def get_answer(question_id: int, answer_id: int, user: Optional[User] = Depends(get_optional_current_user), db: AsyncSession=Depends(get_database)):
    return await get_answer_by_id(answer_id=answer_id, db=db, user=user)

@router.patch("/{question_id}/answers/{answer_id}", response_model=AnswerRead, status_code=status.HTTP_200_OK)
async def patch_answer(
    answer_data: AnswerUpdate,
    answer: Answer=Depends(get_answer_for_owner),
    db: AsyncSession=Depends(get_database)
):
    return await update_answer(db, answer, answer_data)

@router.delete("/{question_id}/answers/{answer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_answer(
    answer: Answer=Depends(get_answer_for_owner), 
    db: AsyncSession=Depends(get_database)):
    return await del_answer(db, answer)

@router.post("/{question_id}/answers/{answer_id}/vote", status_code=status.HTTP_200_OK)
async def vote(
        question_id: int,
        answer_id: int,
        vote_data: VoteCreate,
        db: AsyncSession = Depends(get_database),
        user: User = Depends(get_current_user)):
    return await set_answer_vote(db, user, question_id, answer_id, vote_data.value)

@router.post("/{question_id}/answers/{answer_id}/correct", response_model=AnswerRead, status_code=status.HTTP_200_OK)
async def correct(
    question_id: int,
    answer_id: int,
    value: bool,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    return await set_answer_correct(db, question_id, answer_id, user, value)