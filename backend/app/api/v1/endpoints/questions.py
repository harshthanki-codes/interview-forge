from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.schemas.questions import GenerateRequest, QuestionSetResponse
from app.services.question_service import get_or_generate, list_sets

router = APIRouter()


@router.post("/generate", response_model=QuestionSetResponse, status_code=201)
async def generate(req: GenerateRequest, db: AsyncSession = Depends(get_db)):
    return await get_or_generate(req, db)


@router.get("/", response_model=list[QuestionSetResponse])
async def list_question_sets(
    role: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await list_sets(role, db)
