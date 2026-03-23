from fastapi import FastAPI
from app.routers import questions, auth, users, answers
from app.database import init_db
from contextlib import asynccontextmanager

app = FastAPI()

@asynccontextmanager
async def lifespan(app):
    await init_db()

app.include_router(questions.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(answers.router)