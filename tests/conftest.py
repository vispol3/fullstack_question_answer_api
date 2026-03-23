import pytest
import asyncio
from collections.abc import AsyncGenerator

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from datetime import datetime, timezone

from app.database import Base, get_database
from app.app import app
from app.models import User, Role, Question, Tag, Answer
from app.security import get_hashed_password, create_access_token

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestSession = async_sessionmaker(engine, expire_on_commit=False)

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(autouse=True)
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSession() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_database] = override_get_db

    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()

#---FIXTURES---

#---USER---
@pytest.fixture
async def test_user(db_session: AsyncSession):
    user = User(
        username="testuser",
        password=get_hashed_password("testpassword123"),
        role=Role.USER.value,
        bio = "This is test"
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user

@pytest.fixture
def user_token(test_user):
    return create_access_token(data={"sub":test_user.username, "id": test_user.id})

#---ANOTHER USER---
@pytest.fixture
async def test_hacker(db_session: AsyncSession):
    hacker = User(
        username="hacker",
        password=get_hashed_password("hacker321"),
        role=Role.USER.value,
    )
    db_session.add(hacker)
    await db_session.commit()
    await db_session.refresh(hacker)
    return hacker

@pytest.fixture
def hacker_token(test_hacker):
    return create_access_token(data={"sub":test_hacker.username, "id": test_hacker.id})

#---ADMIN---
@pytest.fixture
async def test_admin(db_session: AsyncSession):
    admin = User(
        username="testadmin",
        password=get_hashed_password("testadminpassword123"),
        role=Role.ADMIN.value
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin

@pytest.fixture
def admin_token(test_admin):
    return create_access_token(data={"sub":test_admin.username, "id": test_admin.id})

#---TAGS---
@pytest.fixture
async def tag_test(db_session: AsyncSession):
    tag = Tag(
        name="test"
    )

    db_session.add(tag)
    await db_session.commit()
    await db_session.refresh(tag)
    return tag

#---QUESTIONS---
@pytest.fixture
async def question_test(db_session: AsyncSession, test_user, tag_test):
    question = Question(
        title = "Test Question Title",
        content = "Test Question Content",
        owner_id=test_user.id,
        created_at = datetime.now(timezone.utc),
        tags = [tag_test],
    )

    db_session.add(question)
    await db_session.commit()
    await db_session.refresh(question)
    return question

@pytest.fixture
async def some_questions_test(db_session: AsyncSession, test_user):
    questions=[]
    for i in range(5):
        question = Question(
            title = f"Test Question Title {i}",
            content = "Test Question Content",
            owner_id=test_user.id,
            created_at = datetime.now(timezone.utc))
        db_session.add(question)
        questions.append(question)
    await db_session.commit()
    return questions

#---ANSWERS---
@pytest.fixture
async def answer_test(db_session: AsyncSession, test_hacker, question_test):
    answer = Answer(
        content = "Test answer content",
        question_id = question_test.id,
        owner_id = test_hacker.id
    )
    db_session.add(answer)
    await db_session.commit()
    await db_session.refresh(answer)
    return answer
@pytest.fixture
async def some_answers_test(db_session: AsyncSession, test_hacker, question_test):
    answers=[]
    for i in range(5):
        answer = Answer(
        content = f"Test answer content {i}",
        question_id = question_test.id,
        owner_id = test_hacker.id
    )
        db_session.add(answer)
        answers.append(answer)
    await db_session.commit()
    return answers