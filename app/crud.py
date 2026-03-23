from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from fastapi import HTTPException
from datetime import datetime, timezone

from app.schemas import QuestionCreate, QuestionUpdate, UserCreateRequsest, AnswerCreate, AnswerUpdate
from app.models import Question, Tag, User, Answer, question_tags, QuestionVote, AnswerVote
from app.security import get_hashed_password

#---QUESTIONS---
async def create_question(
        db: AsyncSession,
        question: QuestionCreate,
        user_id: int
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
        owner_id=user_id,
        tags=db_tags
    )

    db.add(new_question)
    await db.commit()
    await db.refresh(new_question, attribute_names=["tags"])
    return new_question

async def get_all_questions(
        db: AsyncSession,
        skip: int,
        limit: int,
        sort: str,
        search: str
) -> list[Question]:
    query =(
        select(
            Question,
            func.coalesce(func.sum(QuestionVote.value), 0).label("rating")
            )
        .outerjoin(QuestionVote, Question.id==QuestionVote.question_id)
        .group_by(Question.id)
    )

    total_query = select(func.coalesce(func.count(Question.id), 0))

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
        questions.append(question)

    return questions, total_result.scalars().first()

async def get_question_by_id(
        db: AsyncSession,
        id: int
)->Question:
    
    query=select(Question).where(Question.id==id)
    result = await db.execute(query)
    question = result.scalars().first()
    if question is None:
        raise HTTPException(status_code=404, detail=f"Question with id {id} doesn't exist.")
    return question

async def get_question_by_tag(
        db: AsyncSession,
        tag_name: str
    )-> list[Question]:
    tag_id=await db.scalar(select(Tag.id).where(Tag.name==tag_name))
    if not tag_id:
        return []
    query=select(Question).join(question_tags).where(question_tags.c.tag_id==tag_id)
    result = await db.execute(query)
    return list(result.scalars().all())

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

#---USERS---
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

#---ANSWERS---
async def add_answer(
        db: AsyncSession, 
        answer: AnswerCreate,
        user_id: int,
        question_id: int)-> Answer:
    
    query=select(Question).where(Question.id==question_id)
    result = await db.execute(query)
    if result.scalars().first() is None:
        raise HTTPException(status_code=404, detail="Question does not exist")
        
    new_answer = Answer(
        content = answer.content,
        question_id=question_id,
        owner_id = user_id,
        created_at=datetime.now(timezone.utc)
    )
    db.add(new_answer)
    await db.commit()
    await db.refresh(new_answer)
    return new_answer

async def get_answers_for_question(
        db: AsyncSession,
        question_id: int,
        skip: int = 0,
        limit: int = 10, 
        sort: str = "newest"
    ):
    query = (select(
            Answer,
            func.coalesce(func.sum(AnswerVote.value), 0).label("rating")
        )
        .outerjoin(AnswerVote, AnswerVote.answer_id==Answer.id)
        .where(Answer.question_id==question_id)
        .group_by(Answer.id)
    )

    total_result = await db.execute(select(func.coalesce(func.count(Answer.id), 0)).where(Answer.question_id==question_id)) 

    if sort=="votes":
        sorted_result = query.order_by(desc("rating"))
    else:
        sorted_result=query.order_by(desc(Answer.created_at))

    result = await db.execute(sorted_result.offset(skip).limit(limit))

    answers_with_rating=[]
    for row in result:
        answer = row.Answer
        answer.rating = row.rating
        answers_with_rating.append(answer)

    return answers_with_rating, total_result.scalars().first()

async def get_answer_by_id(db: AsyncSession, question_id: int, answer_id: int):
    result = await db.execute(select(Answer).where(Answer.question_id==question_id, Answer.id == answer_id)) 
    return result.scalar_one_or_none()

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
        if vote.value == value:
            await db.delete(vote)
        else:
            vote.value = value
    else:
        new_vote = QuestionVote(user_id=user_id, question_id=question_id, value=value)
        db.add(new_vote)
    await db.commit()

    return await get_total_question_votes(db, question_id)

async def get_total_answer_votes(db: AsyncSession, answer_id: int):
    result = await db.execute(select(func.coalesce(func.sum(AnswerVote.value), 0)).where(AnswerVote.answer_id==answer_id))
    return {"answer_id": answer_id, "value": result.scalar()}

async def set_answer_vote(db: AsyncSession, user_id: int, question_id: int, answer_id: int, value: int):
    if not await get_question_by_id(db, question_id):
        raise HTTPException(status_code=404, detail=f"Question with id {question_id} doesn't exist.")
    result = await db.execute(select(AnswerVote).where(
        AnswerVote.user_id == user_id,
        AnswerVote.answer_id == answer_id,
    )) 
    vote = result.scalar_one_or_none()

    if vote:
        if vote.value == value:
            await db.delete(vote)
        else:
            vote.value = value
    else:
        new_vote = AnswerVote(user_id=user_id, answer_id=answer_id, value=value)
        db.add(new_vote)
    await db.commit()
    return await get_total_answer_votes(db, answer_id)