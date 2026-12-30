"""Online cloud AI study pack generator (works with Google Gemini, Groq, or OpenAI)."""

from typing import Any

from providers import complete_chat, complete_json, get_api_key

STUDY_PACK_JSON_SHAPE = """
{
  "overview": "2-3 clear sentences explaining the main idea",
  "key_points": ["key point 1", "key point 2", "key point 3"],
  "terms": [
    {"term": "Important term", "definition": "Simple, accurate definition"}
  ],
  "quiz": [
    {
      "question": "Clear multiple choice question",
      "options": ["Option A", "Option B", "Option C", "Option D"],
      "answer": "Exact text of the correct option from options",
      "explanation": "Short explanation of why this is correct"
    }
  ],
  "flashcards": [
    {"front": "Question or key term on front", "back": "Clear concise answer on back"}
  ]
}
"""


def generate_study_pack(
    text: str,
    num_questions: int = 5,
    num_cards: int = 6,
    difficulty: str = "Beginner",
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
) -> dict[str, Any]:
    """Generate summary, quiz, and flashcards in one online AI call."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")

    compact_note = ""
    notes_text = text[:12000]
    if provider == "free":
        notes_text = text[:7500]
        compact_note = (
            "\nIMPORTANT LENGTH RULE: Keep the entire JSON under 1100 tokens. "
            "Overview max 40 words, 4 key_points of max 15 words each, 3 terms, "
            "each quiz explanation under 12 words, each flashcard back under 20 words.\n"
        )

    prompt = f"""You are an expert study tutor. Create a complete study pack from the notes below.

Difficulty level: {difficulty}
{compact_note}
Requirements:
- "overview": 2-3 clear sentences explaining the main idea.
- "key_points": 4-6 short, important bullet points.
- "terms": 3-4 important terms with simple definitions.
- "quiz": EXACTLY {num_questions} multiple-choice questions. Each has EXACTLY 4 plausible options.
  "answer" MUST match ONE of the strings inside "options" character-for-character.
  Vary which position (1st, 2nd, 3rd, 4th) is correct.
  Include a short "explanation".
- "flashcards": EXACTLY {num_cards} flashcards. "front" = clear question or term; "back" = concise accurate answer.
- Base everything ONLY on the notes below. Do not invent outside facts.

Return JSON in EXACTLY this structure:
{STUDY_PACK_JSON_SHAPE}

NOTES:
{notes_text}"""

    messages = [
        {"role": "system", "content": "You are a helpful study assistant who outputs strictly valid JSON when asked."},
        {"role": "user", "content": prompt},
    ]
    try:
        data = complete_json(provider, key, model, messages, temperature=0.3)
    except Exception as e:
        raise RuntimeError(str(e)) from e

    quiz: list[dict[str, Any]] = []
    for q in data.get("quiz", []) if isinstance(data.get("quiz"), list) else []:
        if not isinstance(q, dict):
            continue
        options = [str(o).strip() for o in q.get("options", []) if str(o).strip()]
        answer = str(q.get("answer", "")).strip()
        # Fix slight whitespace/case mismatches so answer always matches an option
        matched = next((o for o in options if o.lower() == answer.lower()), answer if answer in options else None)
        if matched is None and len(options) == 4 and options:
            matched = options[0]
        if q.get("question") and len(options) >= 2 and matched:
            quiz.append(
                {
                    "question": str(q["question"]).strip(),
                    "options": options,
                    "answer": matched,
                    "explanation": str(q.get("explanation", "")).strip() or "Review your notes for details.",
                }
            )

    pack = {
        "overview": str(data.get("overview", "")).strip(),
        "key_points": [str(p).strip() for p in data.get("key_points", []) if str(p).strip()],
        "terms": [
            {"term": str(t.get("term", "")).strip(), "definition": str(t.get("definition", "")).strip()}
            for t in (data.get("terms", []) if isinstance(data.get("terms"), list) else [])
            if isinstance(t, dict) and t.get("term") and t.get("definition")
        ],
        "quiz": quiz[:num_questions],
        "flashcards": [
            {"front": str(c.get("front", "")).strip(), "back": str(c.get("back", "")).strip()}
            for c in (data.get("flashcards", []) if isinstance(data.get("flashcards"), list) else [])
            if isinstance(c, dict) and c.get("front") and c.get("back")
        ][:num_cards],
    }

    if not pack["overview"] and not pack["key_points"]:
        raise RuntimeError("The AI returned an incomplete study pack. Please click Generate again.")
    return pack


def ask_question(
    notes: str,
    question: str,
    history: list[dict[str, str]],
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
) -> str:
    """Answer a follow-up question about the notes using the chosen online AI provider."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")

    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": (
                "You are a helpful tutor. Answer the student's questions using ONLY the provided notes. "
                "If the notes do not cover the answer, say so clearly and politely. Be clear and concise."
            ),
        },
        {"role": "user", "content": f"STUDY NOTES:\n{notes[:7000 if provider == 'free' else 12000]}"},
        {"role": "assistant", "content": "I have read the notes. Ask me anything about them!"},
    ]
    recent = history[-4 if provider == "free" else -8:]
    while recent and recent[0].get("role") != "user":
        recent = recent[1:]
    messages.extend(recent)
    messages.append({"role": "user", "content": question})

    try:
        return complete_chat(provider, key, model, messages, temperature=0.3)
    except Exception as e:
        raise RuntimeError(str(e)) from e
