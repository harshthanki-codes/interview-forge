SYSTEM_PROMPT = """You are a senior technical interviewer with 20+ years experience across FAANG and high-growth startups.
Generate interview questions that probe deep understanding, not surface-level recall.
Avoid questions that can be answered by memorizing a list. Prefer questions that reveal how someone thinks.
Return ONLY valid JSON. No markdown, no explanation."""

QUESTION_GENERATION_TEMPLATE = """Generate {count} technical interview questions for a {difficulty} {role}.
{tech_stack_clause}
{focus_clause}

Return a JSON array:
[
  {{
    "question": "...",
    "type": "technical|behavioral|system-design",
    "expected_answer": "Key points an ideal candidate would cover...",
    "follow_ups": ["...", "..."],
    "tags": ["..."]
  }}
]

Rules:
- Hard questions should require synthesis across multiple concepts
- Each question must be meaningfully different (no near-duplicates)
- follow_ups should go deeper, not sideways
- expected_answer should be evaluator guidance, not a model answer to recite
- Vary question types across the set"""


def build_prompt(role: str, difficulty: str, tech_stack: str | None, count: int, focus_areas: list | None) -> str:
    tech_stack_clause = f"Tech stack: {tech_stack}." if tech_stack else ""
    focus_clause = f"Emphasize: {', '.join(focus_areas)}." if focus_areas else ""
    return QUESTION_GENERATION_TEMPLATE.format(
        count=count,
        difficulty=difficulty,
        role=role,
        tech_stack_clause=tech_stack_clause,
        focus_clause=focus_clause,
    )
