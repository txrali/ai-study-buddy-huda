"""Online Class Tutor: class-level explanations, doubts, and speech-to-text.

Works with free Gemini / Groq keys or a paid OpenAI key via providers.py.
Voice narration (read aloud) is handled in the browser for free.
"""

import json
from typing import Any

from heroes import hero_prompt_addition
from providers import complete_chat, complete_json, get_api_key

TUTOR_SYSTEM_PROMPT = (
    "You are a warm, skilled tutor who adapts explanations to a specific school class or grade. "
    "Use vocabulary, examples, and math/science depth appropriate for that exact class. "
    "Be accurate, clear, and encouraging. Never overwhelm a younger student with college-level jargon."
)

EXPLANATION_JSON_SHAPE = """
{
  "title": "Short engaging lesson title",
  "explanation": "Full markdown lesson text (use \\n for line breaks, ## headings, and - bullets)",
  "key_takeaways": ["takeaway 1", "takeaway 2", "takeaway 3"],
  "check_question": "One friendly question to ask the student at the end to test understanding"
}
"""


def get_tutor_explanation(
    topic: str,
    grade: str,
    notes: str = "",
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
    hero_key: str = "normal",
) -> dict[str, Any]:
    """Explain a topic specifically for the given class/grade using online AI."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")

    notes_block = (
        f"\nHere are the student's study notes to use when relevant:\n---\n{notes[:5000 if provider == 'free' else 8000]}\n---\n"
        if notes.strip()
        else "\n(No study notes provided — explain using accurate knowledge suitable for this class.)\n"
    )
    length_rule = (
        "\nCRITICAL LENGTH RULE: Keep the whole lesson between 280 and 380 words (compact, punchy sections) so the entire JSON stays well under 1000 tokens.\n"
        if provider == "free"
        else ""
    )

    prompt = f"""Explain the following topic for a student in {grade}.

Topic: {topic}
{notes_block}
Write your lesson in JSON with EXACTLY these fields:
{EXPLANATION_JSON_SHAPE}

Inside "explanation" (a markdown string):
- Start with a simple everyday-life connection or question (1-2 sentences).
- Use clear ## or ### sections and short bullet points to explain step by step.
- Include at least one relatable real-life example or analogy a {grade} student understands.
- If the topic involves math or science, include one simple step-by-step worked example.
- Keep sentences clear and appropriate for {grade}.
- Do NOT write "do you have any doubts" inside "explanation" (the app handles the ending).
- Escape double quotes properly so the result is valid JSON.
{length_rule}
Also make:
- "key_takeaways": 3-5 short memorable points
- "check_question": ONE friendly question suitable for {grade} to check if they understood the main idea.
"""

    messages = [
        {"role": "system", "content": TUTOR_SYSTEM_PROMPT + hero_prompt_addition(hero_key, grade) + "\nAlways return valid JSON with all required fields even while roleplaying."},
        {"role": "user", "content": prompt},
    ]
    try:
        data = complete_json(provider, key, model, messages, temperature=0.4)
    except Exception as e:
        raise RuntimeError(str(e)) from e

    explanation = data.get("explanation", "")
    if isinstance(explanation, list):
        explanation = "\n\n".join(str(x) for x in explanation)

    return {
        "title": str(data.get("title", topic)).strip(),
        "explanation": str(explanation).strip(),
        "key_takeaways": [str(t).strip() for t in data.get("key_takeaways", []) if str(t).strip()]
        if isinstance(data.get("key_takeaways"), list)
        else [],
        "check_question": str(data.get("check_question", "")).strip(),
        "grade": grade,
        "topic": topic,
        "hero_key": hero_key,
    }


def answer_doubt(
    topic: str,
    grade: str,
    notes: str,
    question: str,
    history: list[dict[str, str]],
    api_key: str | None = None,
    model: str = "gemini-2.5-flash",
    provider: str = "gemini",
    hero_key: str = "normal",
) -> str:
    """Answer a student's typed or spoken doubt at their class level."""
    key = get_api_key(provider, api_key)
    if not key:
        raise RuntimeError("KEY: Please enter your API key in the sidebar.")

    notes_part = f"\nRelevant student notes:\n{notes[:3000 if provider == 'free' else 5000]}\n" if notes.strip() else ""
    word_cap = "under 140 words" if provider == "free" else "150-300 words"
    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": (
                f"You are a patient, friendly tutor teaching a student in {grade} about '{topic}'. "
                "Explain at their exact class level using simple words and relatable examples. "
                "If the student's message answers your previous check question, first tell them clearly "
                "whether they got it right (or partially right), explain why gently, and encourage them. "
                "Then end your reply by inviting more doubts with a short friendly question like "
                "'Does that clear it up, or do you have another doubt?' Keep answers focused (" + word_cap + ")."
                + hero_prompt_addition(hero_key, grade)
            ),
        },
        {
            "role": "user",
            "content": f"We are studying the topic '{topic}' for {grade}.{notes_part}\nStart helping the student.",
        },
        {"role": "assistant", "content": "I'm ready! Ask me any doubt about this topic."},
    ]
    recent = history[-6 if provider == "free" else -10:]
    while recent and recent[0].get("role") != "user":
        recent = recent[1:]
    messages.extend(recent)
    messages.append({"role": "user", "content": question})

    try:
        return complete_chat(provider, key, model, messages, temperature=0.4)
    except Exception as e:
        raise RuntimeError(str(e)) from e
