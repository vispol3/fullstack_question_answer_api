from sqlalchemy import ForeignKey, String, Text, Column, Table, DateTime, UniqueConstraint, CheckConstraint, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from enum import Enum

from app.database import Base

question_tags = Table(
    'question_tags',
    Base.metadata,
    Column('question_id', ForeignKey('questions.id'), primary_key=True),
    Column('tag_id', ForeignKey('tags.id'), primary_key=True)
)

class Role(Enum):
    USER="user"
    ADMIN="admin"

class User(Base):
    __tablename__="users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), nullable=False)
    password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(default=Role.USER.value)
    bio: Mapped[str | None] = mapped_column(Text)

    questions: Mapped[list["Question"]] = relationship(back_populates="owner")
    answers: Mapped[list["Answer"]] = relationship(back_populates="owner")

class Question(Base):
    __tablename__="questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    content: Mapped[str] = mapped_column(Text)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now(timezone.utc))

    owner: Mapped["User"] = relationship(back_populates="questions", lazy="selectin")
    answers: Mapped[list["Answer"]] = relationship(back_populates="question", lazy="selectin", cascade="all, delete-orphan")
    tags: Mapped[list["Tag"]] = relationship(secondary=question_tags, back_populates="questions", lazy="selectin")
    

class Answer(Base):
    __tablename__ = "answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)

    owner: Mapped["User"] = relationship(back_populates="answers",  lazy="selectin")
    question: Mapped["Question"] = relationship(back_populates="answers", lazy="selectin")

class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(15), unique=True)

    questions: Mapped[list["Question"]] = relationship(secondary=question_tags, back_populates="tags", lazy="selectin")

class QuestionVote(Base):
    __tablename__="question_votes"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    question_id: Mapped[int] =mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), primary_key=True)
    value: Mapped[int] = mapped_column()

    __table_args__ = (
        CheckConstraint("value IN (1, -1)", name="check_vote_value"),
        UniqueConstraint("user_id", "question_id", name="unique_user_question_vote")
    )

class AnswerVote(Base):
    __tablename__ = "answer_votes"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    answer_id: Mapped[int] = mapped_column(ForeignKey("answers.id", ondelete="CASCADE"), primary_key=True)
    value: Mapped[int] = mapped_column()

    __table_args__ = (
        CheckConstraint("value in (1, -1)", name="check_vote_value"),
    )