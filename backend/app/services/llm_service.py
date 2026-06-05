import anthropic
import json
from app.core.config import settings
from app.prompts.question_prompts import SYSTEM_PROMPT, build_prompt
from app.schemas.questions import Question

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


async def generate_questions(
    role: str,
    difficulty: str,
    tech_stack: str | None,
    count: int,
    focus_areas: list | None,
) -> list[Question]:
    prompt = build_prompt(role, difficulty, tech_stack, count, focus_areas)

    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text.strip()
    # Strip accidental markdown fences
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    data = json.loads(raw)
    return [Question(**q) for q in data]
