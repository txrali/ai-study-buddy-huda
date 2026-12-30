"""Online cloud AI study pack generator (works with Google Gemini, Groq, or OpenAI)."""

import difflib
import re
from typing import Any

from heroes import get_hero, hero_prompt_addition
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
    hero_key: str = "normal",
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
    hero_ov = get_hero(hero_key)
    ov_style = (
        f"Give a subtle touch of {hero_ov['name']}'s energetic personality in these first two fields, while keeping them clear."
        if hero_key != "normal"
        else "Keep them clear and neutral."
    )

    prompt = f"""You are an expert study tutor. Create a complete study pack from the notes below.

Difficulty level: {difficulty}
{compact_note}
Requirements:
- "overview": 2-3 clear sentences explaining the main idea. {ov_style}
- "key_points": {kp_rule} (keep wording clear and factual)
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
    hero_key: str = "normal",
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
                + hero_prompt_addition(hero_key)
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


def make_neat_notes(
    raw_text: str,
    grade: str = "Class 8",
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
    hero_key: str = "normal",
) -> str:
    """Turn messy/handwritten OCR text into neat, well-structured study notes (Markdown)."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")
    if not raw_text or not raw_text.strip():
        raise RuntimeError("Please provide some text from the photo first.")

    clean_input = raw_text.strip()[:7000 if provider == "free" else 14000]
    length_rule = (
        "\nLENGTH RULE: Keep the whole output under 380 words, crisp and punchy so nothing gets cut off.\n"
        if provider == "free"
        else "\nKeep it thorough yet crisp (around 400-650 words).\n"
    )
    hero_note = ""
    if hero_key != "normal":
        h = get_hero(hero_key)
        hero_note = (
            f"\n- Add ONE short in-character welcome line at the very top (as a blockquote `> ...`) in {h['name']}'s voice, "
            f"and at the end add a short `## {h['emoji']} {h['name']}'s Memory Trick` section with 2-3 fun memory hooks in character. "
            "Keep the main notes sections clean, neat, and serious enough to study from directly!"
        )

    messages = [
        {
            "role": "system",
            "content": (
                "You are an expert note-making specialist and teacher. You turn rough, messy, or OCR-scanned "
                "handwritten notes into BEAUTIFUL, perfectly organized study notes that are clearer and better "
                "than the original — while staying 100% faithful to the student's subject and facts."
                + hero_prompt_addition(hero_key, grade)
            ),
        },
        {
            "role": "user",
            "content": f"""Turn the following rough/OCR-scanned notes into PERFECT NEAT NOTES for a student in {grade}.

First, silently fix obvious OCR misreadings using subject context (for example: `ph0t0synthesis` -> `photosynthesis`, `chl0r0phyll` -> `chlorophyll`, `3x + 7 = 2S` -> `3x + 7 = 25`, `gravitati0n` -> `gravitation`). Ignore stray marks, random punctuation noise, page numbers, and margin scribbles. Never invent random unrelated topics — if a single word is truly garbled, replace it with the most sensible subject term.

Format the output in clean GitHub-flavored Markdown with this structure:
# 📘 <Clear Descriptive Title of the Topic>

## 🌟 Big Idea (Overview)
<2-3 crystal-clear sentences explaining what this topic is about>

## 📖 Neat Notes
<Organize into logical `###` subheadings with clean bullet points, numbered steps, and **bold** key terms. Fix broken sentences into proper grammar.>

## 🔑 Key Definitions & Terms
<Markdown table with columns: Term | Meaning (3-5 rows if terms exist, otherwise skip this section)>

## 🧮 Formulas / Must-Remember Facts
<Bullet list of formulas, equations, dates, or facts worth memorizing (skip section if none apply)>

## 💡 Exam Tips & Common Mistakes
<2-3 short bullets on how to score marks and what mistakes to avoid>{hero_note}
{length_rule}
OCR-EXTRACTED RAW TEXT:
---
{clean_input}
---""",
        },
    ]
    try:
        out = complete_chat(provider, key, model, messages, temperature=0.35)
        return out.strip()
    except Exception as e:
        raise RuntimeError(str(e)) from e


def solve_question_text(
    question_text: str,
    grade: str = "Class 8",
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
    hero_key: str = "normal",
) -> str:
    """Solve a question/exercise (from OCR of a photo) step-by-step in the chosen hero's style."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")
    if not question_text or not question_text.strip():
        raise RuntimeError("Please provide the question text first.")

    clean_q = question_text.strip()[:5000 if provider == "free" else 10000]
    length_rule = (
        "\nLENGTH RULE: Keep the whole solution under 360 words — clear, complete steps, no fluff.\n"
        if provider == "free"
        else ""
    )
    messages = [
        {
            "role": "system",
            "content": (
                "You are a brilliant, careful tutor who solves every kind of question (math, physics, chemistry, "
                "biology, English grammar, history, reasoning, coding) with 100% accurate step-by-step working. "
                "Double-check every arithmetic and algebra calculation before writing the final answer."
                + hero_prompt_addition(hero_key, grade)
            ),
        },
        {
            "role": "user",
            "content": f"""A student in {grade} uploaded a photo of a question/exercise. Here is the OCR-extracted text (it may contain small OCR typos like `2S` instead of `25`, `x2` instead of `x²`, `|` instead of `1`, etc.):

OCR TEXT:
---
{clean_q}
---

Your job:
1. Silently fix obvious OCR typos to recover the intended question. If the OCR text contains multiple small sub-questions, solve the main ones clearly (up to 3 if free/short, or list them neatly).
2. Write your reply in clean Markdown with these sections:
   - **📋 Question (cleaned):** one short line or blockquote showing the exact question you understood (so the student can verify it matches their photo).
   - `## 🪜 Step-by-Step Solution` — numbered steps (Step 1, Step 2, ...). Show formulas used, substitutions, and clear working so a {grade} student understands WHY each step happens. Teach it in your own character's voice and style throughout!
   - `## ✅ Final Answer` — the final answer clearly highlighted (with units if any).
   - `## 💡 Quick Tip` — 1-2 short bullets: why this method works + the #1 mistake students make here (or how to check your answer).
{length_rule}""",
        },
    ]
    try:
        out = complete_chat(provider, key, model, messages, temperature=0.25)
        return out.strip()
    except Exception as e:
        raise RuntimeError(str(e)) from e
