import hashlib
import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.question_set import QuestionSet
from app.schemas.questions import GenerateRequest, QuestionSetResponse, Question
from app.services.llm_service import generate_questions
from app.core.cache import cache_get, cache_set


def _cache_key(req: GenerateRequest) -> str:
    payload = f"{req.role}:{req.difficulty}:{req.tech_stack}:{req.count}:{req.focus_areas}"
    return f"qset:{hashlib.md5(payload.encode()).hexdigest()}"


async def get_or_generate(req: GenerateRequest, db: AsyncSession) -> QuestionSetResponse:
    key = _cache_key(req)
    cached = await cache_get(key)
    if cached:
        return QuestionSetResponse(**cached)

    questions = await generate_questions(
        role=req.role,
        difficulty=req.difficulty.value,
        tech_stack=req.tech_stack,
        count=req.count,
        focus_areas=req.focus_areas,
    )

    record = QuestionSet(
        role=req.role,
        difficulty=req.difficulty.value,
        tech_stack=req.tech_stack,
        questions=[q.model_dump() for q in questions],
    )
    db.add(record)
    await db.commit()
    await db.refresh(record)

    response = QuestionSetResponse(
        id=record.id,
        role=record.role,
        difficulty=record.difficulty,
        tech_stack=record.tech_stack,
        questions=questions,
        created_at=record.created_at,
    )
    await cache_set(key, json.loads(response.model_dump_json()))
    return response


async def list_sets(role: str | None, db: AsyncSession) -> list[QuestionSetResponse]:
    stmt = select(QuestionSet).order_by(QuestionSet.created_at.desc()).limit(50)
    if role:
        stmt = stmt.where(QuestionSet.role.ilike(f"%{role}%"))
    result = await db.execute(stmt)
    rows = result.scalars().all()
    return [
        QuestionSetResponse(
            id=r.id,
            role=r.role,
            difficulty=r.difficulty,
            tech_stack=r.tech_stack,
            questions=[Question(**q) for q in r.questions],
            created_at=r.created_at,
        )
        for r in rows
    ]
