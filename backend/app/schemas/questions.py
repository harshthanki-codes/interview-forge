from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum
import uuid
from datetime import datetime


class DifficultyLevel(str, Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"


class GenerateRequest(BaseModel):
    role: str = Field(..., min_length=2, max_length=100, examples=["Senior Backend Engineer"])
    difficulty: DifficultyLevel
    tech_stack: Optional[str] = Field(None, examples=["Python, FastAPI, PostgreSQL"])
    count: int = Field(default=10, ge=3, le=20)
    focus_areas: Optional[List[str]] = Field(default=None, examples=[["system design", "databases"]])


class Question(BaseModel):
    question: str
    type: str  # behavioral, technical, system-design
    expected_answer: str
    follow_ups: List[str]
    tags: List[str]


class QuestionSetResponse(BaseModel):
    id: uuid.UUID
    role: str
    difficulty: DifficultyLevel
    tech_stack: Optional[str]
    questions: List[Question]
    created_at: datetime

    class Config:
        from_attributes = True
