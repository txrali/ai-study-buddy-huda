"""Online cloud AI study pack generator (works with Google Gemini, Groq, or OpenAI)."""

import difflib
import re
from typing import Any

from providers import complete_chat, complete_json, get_api_key


def _match_quiz_answer(options: list[str], raw_answer: str) -> str | None:
    """Match model's answer to one of the options safely — never guess blindly."""
    ans = (raw_answer or "").strip()
    if not options or not ans:
        return None

    # 1. Exact case-insensitive match
    for o in options:
        if o.lower() == ans.lower():
            return o

    # 2. Letter-style answer like "B", "B.", "Option B", "Option B: ..." where text matches
    m_letter = (
        re.match(r"^\s*(?:option|opt)\s*[:#]?\s*([A-Da-d])(?:\s*[\.\)\:\-]\s*|\s+|$)(.*)$", ans, flags=re.IGNORECASE)
        or re.match(r"^\s*([A-Da-d])(?:\s*[\.\)\:\-]\s*|$)(.*)$", ans, flags=re.IGNORECASE)
    )
    if m_letter:
        idx = ord(m_letter.group(1).upper()) - ord("A")
        if 0 <= idx < len(options):
            rest = (m_letter.group(2) or "").strip()
            if not rest or len(rest) < 2 or rest.lower() in options[idx].lower() or options[idx].lower() in rest.lower():
                return options[idx]

    # 3. Numeric "1".."4"
    if ans in ("1", "2", "3", "4"):
        idx = int(ans) - 1
        if 0 <= idx < len(options):
            return options[idx]

    # 4. Strip leading label like "Option A: ..." or "B. ..." from answer text
    stripped = re.sub(r"^(?:option\s*[A-Da-d]|[A-Da-d])\s*[\.\)\:]\s*", "", ans, flags=re.IGNORECASE).strip()
    if stripped and stripped.lower() != ans.lower():
        for o in options:
            if o.lower() == stripped.lower():
                return o

    # 5. Unambiguous substring containment (only if exactly one option matches)
    norm = re.sub(r"\s+", " ", ans.lower()).strip(" .\"'")
    if len(norm) >= 4:
        cont = [o for o in options if norm in o.lower() or (len(o.strip()) >= 4 and o.strip().lower() in norm)]
        if len(cont) == 1:
            return cont[0]

    # 6. High-confidence fuzzy match only (never fall back to options[0])
    close = difflib.get_close_matches(ans, options, n=1, cutoff=0.82)
    if close:
        return close[0]
    if stripped:
        close2 = difflib.get_close_matches(stripped, options, n=1, cutoff=0.82)
        if close2:
            return close2[0]
    return None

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
    eff_q = num_questions
    eff_c = num_cards
    if provider == "free":
        notes_text = text[:7500]
        eff_q = min(max(3, int(num_questions)), 5)
        eff_c = min(max(3, int(num_cards)), 6)
        compact_note = (
            "\nIMPORTANT LENGTH RULE: Keep the entire JSON compact so nothing gets cut off. "
            "Overview max 45 words, EXACTLY 4 key_points of max 18 words each, EXACTLY 3 terms, "
            "each quiz explanation under 14 words, each flashcard back under 22 words.\n"
        )

    kp_rule = "EXACTLY 4 short, important bullet points." if provider == "free" else "4-6 short, important bullet points."
    term_rule = "EXACTLY 3 important terms with simple definitions." if provider == "free" else "3-4 important terms with simple definitions."

    prompt = f"""You are an expert study tutor. Create a complete study pack from the notes below.

Difficulty level: {difficulty}
{compact_note}
Requirements:
- "overview": 2-3 clear sentences explaining the main idea.
- "key_points": {kp_rule}
- "terms": {term_rule}
- "quiz": EXACTLY {eff_q} multiple-choice questions. Each has EXACTLY 4 plausible options.
  Make sure you KNOW which option is factually correct according to the notes.
  "answer" MUST be copied VERBATIM (exact characters) from one of the strings inside "options" (never write just "A" or "Option B").
  Vary which position (1st, 2nd, 3rd, 4th) is correct.
  Include a short "explanation".
- "flashcards": EXACTLY {eff_c} flashcards. "front" = clear question or term; "back" = concise accurate answer.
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
        raw_opts = [str(o).strip() for o in q.get("options", []) if str(o).strip()]
        options = list(dict.fromkeys(raw_opts))  # dedupe while preserving order
        answer = str(q.get("answer", "")).strip()
        matched = _match_quiz_answer(options, answer)
        # If answer truly cannot be matched to an option, skip that item — never mark a random wrong option
        if q.get("question") and len(options) >= 3 and matched:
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
                "You are a warm, knowledgeable AI study tutor for students. "
                "If study notes are provided and relevant to the question, use them as your main reference and explain clearly. "
                "If the student's question goes beyond the notes, or is unrelated to the notes, STILL answer it helpfully and accurately "
                "using your general knowledge (you may briefly mention it is extra information beyond the notes). "
                "Never refuse to answer a normal study question just because it is not in the notes. "
                "Use simple, clear language with short paragraphs or bullet points."
            ),
        },
    ]
    if notes and notes.strip():
        messages.append({"role": "user", "content": f"STUDY NOTES:\n{notes[:7000 if provider == 'free' else 12000]}"})
        messages.append({"role": "assistant", "content": "I have read the notes and am ready to help with them or any study question!"})
    recent = history[-4 if provider == "free" else -8:]
    while recent and recent[0].get("role") != "user":
        recent = recent[1:]
    messages.extend(recent)
    messages.append({"role": "user", "content": question})

    try:
        return complete_chat(provider, key, model, messages, temperature=0.3)
    except Exception as e:
        raise RuntimeError(str(e)) from e
