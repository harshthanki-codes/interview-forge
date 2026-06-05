import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.schemas.questions import GenerateRequest, DifficultyLevel, Question


MOCK_QUESTIONS = [
    Question(
        question="Design a rate limiter for a distributed API gateway handling 100k req/s.",
        type="system-design",
        expected_answer="Token bucket vs sliding window. Redis for distributed state. Edge cases: burst traffic, multi-region sync.",
        follow_ups=["How do you handle clock skew?", "What changes if you need per-user limits?"],
        tags=["system-design", "distributed-systems", "redis"],
    )
]


@pytest.mark.asyncio
async def test_get_or_generate_hits_cache():
    req = GenerateRequest(role="Backend Engineer", difficulty=DifficultyLevel.hard, count=5)

    with patch("app.services.question_service.cache_get", new_callable=AsyncMock) as mock_cache:
        mock_cache.return_value = None
        with patch("app.services.question_service.generate_questions", new_callable=AsyncMock) as mock_gen:
            mock_gen.return_value = MOCK_QUESTIONS
            with patch("app.services.question_service.cache_set", new_callable=AsyncMock):
                db = AsyncMock()
                db.add = MagicMock()
                db.commit = AsyncMock()
                db.refresh = AsyncMock(side_effect=lambda r: setattr(r, "created_at", __import__("datetime").datetime.utcnow()))

                from app.services.question_service import get_or_generate
                result = await get_or_generate(req, db)

                assert result.role == "Backend Engineer"
                assert len(result.questions) == 1
                mock_gen.assert_called_once()


@pytest.mark.asyncio
async def test_cache_hit_skips_llm():
    req = GenerateRequest(role="Backend Engineer", difficulty=DifficultyLevel.medium, count=5)
    cached_payload = {
        "id": "00000000-0000-0000-0000-000000000001",
        "role": "Backend Engineer",
        "difficulty": "medium",
        "tech_stack": None,
        "questions": [q.model_dump() for q in MOCK_QUESTIONS],
        "created_at": "2026-01-01T00:00:00",
    }

    with patch("app.services.question_service.cache_get", new_callable=AsyncMock) as mock_cache:
        mock_cache.return_value = cached_payload
        with patch("app.services.question_service.generate_questions", new_callable=AsyncMock) as mock_gen:
            db = AsyncMock()
            from app.services.question_service import get_or_generate
            result = await get_or_generate(req, db)

            mock_gen.assert_not_called()
            assert result.role == "Backend Engineer"
