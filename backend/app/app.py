from fastapi import FastAPI
from app.routers import users
from app.database import init_db
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from app.routers import answers, auth, questions

app = FastAPI()

@asynccontextmanager
async def lifespan(app):
    await init_db()

app.include_router(questions.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(answers.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5172"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)