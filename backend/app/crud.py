from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, and_, exists
from fastapi import HTTPException, Depends, status
from datetime import datetime, timezone
from typing import Optional

from app.schemas import QuestionCreate, QuestionUpdate, UserCreateRequsest, UserUpdate, AnswerCreate, AnswerUpdate
from app.models import Question, Tag, User, Answer, question_tags, QuestionVote, AnswerVote
from app.security import get_hashed_password, verify_password
from app.database import get_database
from app.dependencies import get_current_user

#---QUESTIONS---
async def create_question(
        db: AsyncSession,
        question: QuestionCreate,
        user: User
)-> Question:
    db_tags = []
    if question.tags:
        for q_tag in question.tags:
            query = select(Tag).where(q_tag==Tag.name)
            result = await db.execute(query)
            tag=result.scalars().one_or_none()

            if not tag:
                tag=Tag(name=q_tag)
                db.add(tag)
            db_tags.append(tag)
             
    new_question = Question(
        title = question.title,
        content=question.content,
        owner_id=user.id,
        tags=db_tags
    )

    db.add(new_question)
    await db.commit()
    await db.refresh(new_question, attribute_names=["tags"])
    new_question.owner_username=user.username
    new_question.rating=0
    return new_question

async def get_all_questions(
        db: AsyncSession,
        skip: int,
        limit: int,
        sort: str,
        search: str,
        tag: str
) -> list[Question]:
    query =(
        select(
            Question,
            func.coalesce(func.sum(QuestionVote.value), 0).label("rating"),
            User.username.label("owner_username")
            )
        .outerjoin(QuestionVote, Question.id==QuestionVote.question_id)
        .join(User, User.id==Question.owner_id)
        .group_by(Question.id, User.username)
    )
    total_query = select(func.coalesce(func.count(Question.id), 0))
    if tag:
        query=query.join(Question.tags).filter(Tag.name==tag)
        total_query=total_query.join(Question.tags).filter(Tag.name==tag)

    if sort=="votes":
        sorted_result = query.order_by(desc("rating"))
    else:
        sorted_result = query.order_by(desc(Question.created_at))
    
    if search:
        sorted_result = sorted_result.filter(Question.title.ilike(f"%{search}%"))
        total_query = total_query.filter(Question.title.ilike(f"%{search}%"))
    
    result = await db.execute(sorted_result.offset(skip).limit(limit))
    total_result = await db.execute(total_query)

    questions = []
    for row in result:
        question = row.Question
        question.rating = row.rating
        question.owner_username=row.owner_username
        questions.append(question)

    return questions, total_result.scalars().first()

async def get_question_by_id(
        db: AsyncSession,
        id: int,
        user: Optional[User] = None
)->Question:
    
    query=(
        select(
            Question,
            func.coalesce(func.sum(QuestionVote.value), 0).label("rating"),
            User.username.label("owner_username")
        )
        .outerjoin(QuestionVote, Question.id==QuestionVote.question_id)
        .join(User, Question.owner_id==User.id)
        .filter(Question.id==id)
        .group_by(Question.id, User.username)
    )
    result = await db.execute(query)
    row = result.first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Question with id {id} doesn't exist.")
    question=row.Question
    question.owner_username=row.owner_username
    question.rating=row.rating
    if user:
        is_liked_query = await db.execute(select(QuestionVote).filter(
            QuestionVote.question_id==question.id,
            QuestionVote.user_id==user.id
        ))
        question.is_liked=True if is_liked_query.scalar_one_or_none() else False
    else:
        question.is_liked=False
    return question

async def update_question(
        db: AsyncSession,
        question: Question,
        question_data: QuestionUpdate
    )->Question:
    if not question:
        raise HTTPException(status_code=404, detail="Qustion not found")
    
    updated_data=question_data.model_dump(exclude_unset=True)

    if "tags" in updated_data:
        new_tags=updated_data.pop("tags")
        tags=[]
        for tag in new_tags:
            result = await db.execute(select(Tag).where(Tag.name==tag))
            new_tag = result.scalar_one_or_none()
            if not new_tag:
                new_tag=Tag(name=tag)
                db.add(new_tag)
            tags.append(new_tag)
        question.tags=tags

    for key, value in updated_data.items():
        setattr(question, key, value)

    await db.commit()
    await db.refresh(question)
    return question

async def del_question(db: AsyncSession, question: Question)->bool:
    await db.delete(question)
    await db.commit()
    return True

async def get_question_for_owner(
        question_id: int, 
        user: User=Depends(get_current_user), 
        db: AsyncSession=Depends(get_database)):

    question = await get_question_by_id(db, question_id)

    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question with this ID not found!")

    if user.role !="admin" and question.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not the owner of this question!")
    return question

async def get_questions_for_user(user_id: int, db: AsyncSession):
    query=await db.execute(select(
        Question, 
        func.coalesce(func.sum(QuestionVote.value), 0).label("rating"),
        User.username.label("owner_username"))
        .outerjoin(QuestionVote, QuestionVote.question_id==Question.id)
        .join(User, User.id==Question.owner_id)
        .filter(Question.owner_id==user_id)
        .group_by(Question.id, User.username)
        )
    
    questions = []
    for row in query.all():
        question = row.Question
        question.rating = row.rating
        question.owner_username=row.owner_username
        questions.append(question)

    return questions

#---USERS---
async def authenticate_user(username: str, password: str, db: AsyncSession):
    query=select(User).where(User.username==username)
    result = await db.execute(query)
    user=result.scalars().first()
    if not user:
        return False
    if not verify_password(password, user.password):
        return False
    return user

async def create_user(db: AsyncSession, user_request: UserCreateRequsest)-> User:
    query = select(User).where(user_request.username==User.username)
    result=await db.execute(query)
    if result.scalars().first():
        raise HTTPException(
            status_code=400, detail="User already exists"
        )

    create_user_model= User(
        username=user_request.username,
        password=get_hashed_password(user_request.password),
        bio=user_request.bio
    )

    db.add(create_user_model)
    await db.commit()
    await db.refresh(create_user_model)
    return create_user_model

async def get_user_by_id(db: AsyncSession, user_id: int)->User:
    query = select(User).where(User.id==user_id)
    result = await db.execute(query)
    return result.scalars().first()

async def update_me(db: AsyncSession, user: User,  user_data: UserUpdate):
    if user_data.username:
        query = await db.execute(select(User).where(and_(User.username==user_data.username, User.id != user.id)))
        if query.scalars().first():
            raise HTTPException(
                status_code=400, detail="Username already exists."
            )
    
    updated_data = user_data.model_dump(exclude_unset=True)
    for key, value in updated_data.items():
        setattr(user, key, value)
    
    await db.commit()
    await db.refresh(user)

    return user

#---ANSWERS---
async def add_answer(
        db: AsyncSession, 
        answer: AnswerCreate,
        user: User,
        question_id: int)-> Answer:
    
    query=select(Question).where(Question.id==question_id)
    result = await db.execute(query)
    if result.scalars().first() is None:
        raise HTTPException(status_code=404, detail="Question does not exist")
        
    new_answer = Answer(
        content = answer.content,
        question_id=question_id,
        owner_id = user.id,
        created_at=datetime.now(timezone.utc)
    )
    db.add(new_answer)
    await db.commit()
    await db.refresh(new_answer)
    new_answer.owner_username = user.username
    new_answer.rating = 0
    return new_answer

async def get_answers_for_question(
        db: AsyncSession,
        question_id: int,
        user: Optional[User] = None,
        skip: int = 0,
        limit: int = 10, 
        sort: str = "newest"
    ):
    query = (select(
            Answer,
            func.coalesce(func.sum(AnswerVote.value), 0).label("rating"),
            User.username.label("owner_username")
        )
        .outerjoin(AnswerVote, AnswerVote.answer_id==Answer.id)
        .join(User, Answer.owner_id==User.id)
        .where(Answer.question_id==question_id)
        .group_by(Answer.id, User.username)
    )

    total_result = await db.execute(select(func.coalesce(func.count(Answer.id), 0)).where(Answer.question_id==question_id)) 

    if sort=="votes":
        sorted_result = query.order_by(desc("rating"))
    else:
        sorted_result=query.order_by(desc(Answer.created_at))

    result = await db.execute(sorted_result.offset(skip).limit(limit))

    answers = []
    for row in result:
        answer = row.Answer
        answer.rating = row.rating
        answer.owner_username=row.owner_username

        if user:
            like_exists = await db.execute(
                select(
                    exists()
                    .where(AnswerVote.answer_id==answer.id, 
                        AnswerVote.user_id==user.id)
                    )
                )
            answer.is_liked = like_exists.scalar()
        else:
            answer.is_liked = False
        answers.append(answer)
    return answers, total_result.scalars().first()

async def get_answer_by_id(answer_id: int, db: AsyncSession, user: Optional[User]=None, ):
    query = await db.execute(
        select(
            Answer,
            User.username.label("owner_username")
            )
            .join(User, User.id==Answer.owner_id)
            .filter(Answer.id==answer_id))
    row = query.first()
    if not row:
        raise HTTPException(status_code=404, detail=f"Answer with id {answer_id} doesn't exist.")
    answer=row.Answer
    answer.owner_username=row.owner_username
    votes_query = await db.execute(
        select(func.coalesce(func.sum(AnswerVote.value), 0))
        .filter(AnswerVote.answer_id==answer_id)
        )
    answer.rating=votes_query.scalar_one()

    if user: 
        is_liked_query = await db.execute(
            select(AnswerVote)
            .filter(AnswerVote.answer_id==answer_id, AnswerVote.user_id==user.id
                    )) 
        answer.is_liked = True if is_liked_query.scalar_one_or_none() else False
    else:
        answer.is_liked=False
    return answer

async def update_answer(
        db: AsyncSession,
        answer: Answer,
        answer_data: AnswerUpdate
):
    if not answer:
        raise HTTPException(status_code=404, detail="Answer not found")
    
    updated_data = answer_data.model_dump(exclude_unset=True)
    for key, value in updated_data.items():
        setattr(answer, key, value)

    await db.commit()
    await db.refresh(answer)

    return answer

async def del_answer(db: AsyncSession, answer: Answer):
    await db.delete(answer)
    await db.commit()
    return True

async def get_answer_for_owner(
        question_id: int,
        answer_id: int,
        user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_database)
):

    answer = await get_answer_by_id(answer_id, db)

    if not answer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Answer with this ID not found!")
    
    if user.role !="admin" and answer.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not the owner of this answer!")
    return answer

async def set_answer_correct(db: AsyncSession, question_id: int, answer_id: int, user: User, value: bool):
    question = await get_question_by_id(db, question_id)
    if question.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not the owner of this question!")
    
    answer = await get_answer_by_id(answer_id, db)
    answer.is_correct = value

    await db.commit()
    await db.refresh(answer)
    
    return answer

#--VOTES--
async def get_total_question_votes(db: AsyncSession, question_id: int):
    result = await db.execute(select(func.coalesce(func.sum(QuestionVote.value), 0)).where(QuestionVote.question_id==question_id))
    return {"question_id": question_id, "value": result.scalar()}

async def set_question_vote(db: AsyncSession, user_id: int, question_id: int, value: int):
    result = await db.execute(select(QuestionVote).where(
        QuestionVote.user_id == user_id,
        QuestionVote.question_id == question_id
    )) 
    vote = result.scalar_one_or_none()
    if vote:
        await db.delete(vote)
    else:
        new_vote = QuestionVote(user_id=user_id, question_id=question_id, value=value)
        db.add(new_vote)
    await db.commit()
    return await get_total_question_votes(db, question_id)

async def get_total_answer_votes(db: AsyncSession, answer_id: int):
    result = await db.execute(select(func.coalesce(func.sum(AnswerVote.value), 0)).where(AnswerVote.answer_id==answer_id))
    return {"answer_id": answer_id, "value": result.scalar()}

async def set_answer_vote(db: AsyncSession, user: User, question_id: int, answer_id: int, value: int):
    if not await get_question_by_id(db, question_id):
        raise HTTPException(status_code=404, detail=f"Question with id {question_id} doesn't exist.")
    result = await db.execute(select(AnswerVote).where(
        AnswerVote.user_id == user.id,
        AnswerVote.answer_id == answer_id,
    )) 
    vote = result.scalar_one_or_none()
    if vote:
        await db.delete(vote)
    else:
        new_vote = AnswerVote(user_id=user.id, answer_id=answer_id, value=value)
        db.add(new_vote)
    await db.commit()
    return await get_total_answer_votes(db, answer_id)