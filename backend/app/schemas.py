from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional, Literal

#---VOTES---
class VoteCreate(BaseModel):
    value: Literal[-1, 1]

#---TAGS---
class TagRead(BaseModel):
    id: int
    name: str = Field(max_length=15)

    model_config = ConfigDict(from_attributes=True)

#---QUESTIONS---
#what client gives us
class QuestionCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    content: str = Field(min_length=5)
    
    tags: List[str] = []

#what we give to client 
class QuestionRead(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    owner_id: int
    owner_username: str
    rating: int = 0
    is_liked: bool = False

    owner:"UserBase"
    tags: List[TagRead]=[]

    model_config = ConfigDict(from_attributes=True)
    
#to get question and its answers
class QuestionReadFull(QuestionRead):
    answers: List["AnswerBase"]=[]

class QuestionUpdate(BaseModel):
    title: Optional[str]=None
    content: Optional[str]=None
    tags: Optional[List[str]]=None

class QuestionVote(BaseModel):
    ...


#---USERS---
class UserBase(BaseModel):
    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)
    
class UserCreateRequsest(BaseModel):
    username: str
    password: str = Field(max_length=72)
    bio: str | None = None

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    bio: str | None = None
    role: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    bio: Optional[str]=None
    

#---TOKEN---
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str

#---ANSWER---
class AnswerBase(BaseModel):
    id: int
    content: str

class AnswerCreate(BaseModel):
    content: str = Field(min_length=5)

class AnswerUpdate(BaseModel):
    content: Optional[str] = None

class AnswerRead(BaseModel):
    id: int
    content: str
    question_id: int
    owner_id: int
    owner_username: str
    created_at: datetime
    rating: int = 0
    is_liked: bool = False
    is_correct: Optional[bool] = False

    owner: UserBase

    model_config = ConfigDict(from_attributes=True)

#--- PAGINATION---
class PaginatedResponse(BaseModel):
    items: List[QuestionRead]
    total: int
    limit: int | None = Field(default=10, ge=1)
    offset: int | None = Field(default=0, ge=0)
    sort: Literal["newest", "votes"] | None = "newest"
    search: Optional[str] = None
    tags: Optional[str] = None

class PaginatedAnswerResponse(BaseModel):
    items: List[AnswerRead]
    total: int
    limit: int | None = Field(default=10, ge=1)
    offset: int | None = Field(default=0, ge=0)
    sort: Literal["newest", "votes"] | None = "newest"