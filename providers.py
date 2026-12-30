"""Unified cloud AI providers over the internet: Google Gemini (free tier), Groq (free tier), and OpenAI (paid).

All text calls use clean HTTP requests so no heavy extra SDKs are required.
"""

import ast
import base64
import json
import os
import re
import threading
import time
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

PROVIDER_LABELS = {
    "free": "Free Instant AI (No key, no sign-up)",
    "gemini": "Google Gemini (FREE tier — higher limits)",
    "groq": "Groq (FREE tier — fast & Whisper)",
    "openai": "OpenAI (paid)",
}

MODEL_OPTIONS = {
    "free": ["default-free (Auto — no key needed)"],
    "gemini": [
        "gemini-2.5-flash (Recommended free)",
        "gemini-2.5-flash-lite (Fastest)",
        "gemini-2.0-flash",
    ],
    "groq": [
        "llama-3.3-70b-versatile (Best quality)",
        "llama-3.1-8b-instant (Fastest)",
        "openai/gpt-oss-120b",
    ],
    "openai": [
        "gpt-4o (Best quality)",
        "gpt-4o-mini (Cheaper)",
    ],
}

DEFAULT_MODELS = {
    "free": "default-free",
    "gemini": "gemini-2.5-flash",
    "groq": "llama-3.3-70b-versatile",
    "openai": "gpt-4o",
}

KEY_ENV_NAMES = {
    "free": [],
    "gemini": ["GEMINI_API_KEY", "GOOGLE_API_KEY"],
    "groq": ["GROQ_API_KEY"],
    "openai": ["OPENAI_API_KEY"],
}


class ProviderError(RuntimeError):
    """Friendly, classified error from an AI provider."""


# Serializes no-key Pollinations calls across all sessions on this server so
# simultaneous visitors do not collide on the "1 request at a time" limit.
_FREE_LOCK = threading.Lock()
_FREE_NEXT_SEND_AT = 0.0


def _parse_retry_seconds(headers, body: str) -> int | None:
    ra = ""
    try:
        ra = headers.get("retry-after") or headers.get("Retry-After") or ""
    except Exception:
        ra = ""
    if str(ra).strip().isdigit():
        return int(str(ra).strip())
    m = re.search(r"retry\s+after\s+(\d+)\s*s?", body or "", flags=re.IGNORECASE)
    if m:
        return int(m.group(1))
    m2 = re.search(r'"retry_?(?:after|After)"\s*:\s*(\d+)', body or "")
    if m2:
        return int(m2.group(1))
    return None


def get_api_key(provider: str, session_key: str | None = None) -> str:
    if provider == "free":
        return "free-no-key"
    if session_key and session_key.strip():
        k = session_key.strip()
        if k != "your_api_key_here" and not k.startswith("your_"):
            return k
    for env_name in KEY_ENV_NAMES.get(provider, []):
        env_val = os.getenv(env_name, "").strip()
        if env_val and not env_val.startswith("your_"):
            return env_val
        try:
            import streamlit as st

            if env_name in st.secrets:
                sec_val = str(st.secrets[env_name]).strip()
                if sec_val and not sec_val.startswith("your_"):
                    return sec_val
        except Exception:
            pass
    return ""


def parse_model_name(choice: str, custom: str = "") -> str:
    if choice == "Custom model...":
        return custom.strip() or "gemini-2.5-flash"
    return choice.split(" ")[0].strip()


def _post_json(url: str, headers: dict[str, str], payload: dict[str, Any], timeout: int = 120) -> dict[str, Any]:
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=timeout)
    except requests.exceptions.Timeout as e:
        raise ProviderError("Connection timed out. Check your internet and try again.") from e
    except requests.exceptions.ConnectionError as e:
        raise ProviderError("Could not reach the AI server. Check your internet connection.") from e

    if r.status_code >= 400:
        detail = r.text[:500]
        code_str = ""
        try:
            j = r.json()
            err = j.get("error", j) if isinstance(j, dict) else {}
            if isinstance(err, dict):
                detail = str(err.get("message") or detail)
                code_str = str(err.get("status") or err.get("type") or err.get("code") or "")
        except Exception:
            pass
        low = detail.lower()
        combined = f"{code_str} {low}"

        if r.status_code in (402, 429) and "pollinations" in url:
            ra = ""
            try:
                ra = r.headers.get("retry-after") or r.headers.get("Retry-After") or ""
            except Exception:
                ra = ""
            wait_txt = f" Please wait about {ra} seconds before clicking again." if ra and str(ra).isdigit() else " Please wait about 45 seconds before clicking again."
            if ra and str(ra).isdigit() and int(ra) > 600:
                raise ProviderError(
                    "DAILY_LIMIT: Today's no-key free AI quota on this network is used up (around 30 free replies per day). "
                    "It resets automatically, OR switch to Google Gemini / Groq in the sidebar (free key, higher limits). "
                    f"Details: {detail[:220]}"
                )
            raise ProviderError(
                "RATE_LIMIT: Free no-key AI allows one request at a time (with a short pause between clicks). "
                + wait_txt
                + " Tip: avoid double-clicking buttons."
            )
        if r.status_code == 413 and "pollinations" in url:
            raise ProviderError(
                "MODEL: Your notes + request are slightly too long for the no-key free model. "
                "Shorten your notes to ~2 pages (or switch to Google Gemini in the sidebar for long chapters)."
            )

        if r.status_code in (401, 403) or "api key not valid" in low or "invalid api key" in combined or "unauthenticated" in combined:
            if "permission" in low and "key not valid" not in low:
                raise ProviderError(f"PERMISSION: Your API key does not have permission for this model. Details: {detail}")
            raise ProviderError("KEY: Invalid API key. Please check the key you pasted for the selected provider.")
        if r.status_code == 404 or "not found" in low and "model" in low:
            raise ProviderError(f"MODEL: Model not found or unavailable: {detail}")
        if r.status_code == 429 or "resource_exhausted" in combined or "rate limit" in low or "quota" in low:
            if "perday" in low or "daily" in low or "per day" in low:
                raise ProviderError(
                    f"DAILY_LIMIT: You hit the free tier's daily limit for this model. "
                    f"Switch to a lite/smaller model in the sidebar or try again tomorrow. Details: {detail}"
                )
            raise ProviderError(
                f"RATE_LIMIT: Too many requests this minute. Wait ~30 seconds and try again. Details: {detail}"
            )
        raise ProviderError(f"AI provider error ({r.status_code}): {detail}")

    try:
        return r.json()
    except ValueError as e:
        raise ProviderError("AI service returned a non-JSON response. Please try again.") from e


def _extract_json(raw: str, _depth: int = 0) -> Any:
    """Extract the first valid JSON object/array from model text (tolerant of common model quirks)."""
    cleaned = (raw or "").strip()
    if not cleaned:
        raise ValueError("Empty response.")
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    # strict=False allows literal newlines inside JSON strings (common small-model quirk)
    try:
        obj = json.loads(cleaned, strict=False)
        if isinstance(obj, str) and _depth < 2:
            return _extract_json(obj, _depth + 1)
        return obj
    except Exception:
        pass

    decoder = json.JSONDecoder(strict=False)
    for i, ch in enumerate(cleaned):
        if ch in "{[":
            try:
                obj, _ = decoder.raw_decode(cleaned[i:])
                if isinstance(obj, str) and _depth < 2:
                    return _extract_json(obj, _depth + 1)
                return obj
            except Exception:
                continue

    # Remove trailing commas like {"a": 1,} or [1, 2,] and retry
    no_trailing = re.sub(r",\s*([}\]])", r"\1", cleaned)
    if no_trailing != cleaned:
        try:
            return json.loads(no_trailing, strict=False)
        except Exception:
            pass

    # Last resort: Python-literal style dicts with single quotes (safe literal-only eval)
    start = min([p for p in (cleaned.find("{"), cleaned.find("[")) if p != -1], default=-1)
    if start != -1:
        sub = cleaned[start:]
        sub = re.sub(r",\s*([}\]])", r"\1", sub)
        try:
            lit = ast.literal_eval(sub)
            if isinstance(lit, (dict, list)):
                return lit
        except Exception:
            pass
    raise ValueError("No valid JSON found in response.")


def _gemini_contents(messages: list[dict[str, str]]) -> tuple[str, list[dict[str, Any]]]:
    system_parts = []
    turns: list[dict[str, str]] = []
    for m in messages:
        role = m.get("role", "user")
        content = m.get("content", "")
        if role == "system":
            system_parts.append(content)
        else:
            turns.append({"role": "model" if role == "assistant" else "user", "content": content})

    # Merge consecutive turns of the same role (Gemini prefers alternating user/model)
    merged: list[dict[str, str]] = []
    for t in turns:
        if merged and merged[-1]["role"] == t["role"]:
            merged[-1]["content"] += "\n\n" + t["content"]
        else:
            merged.append(t)
    if not merged:
        merged = [{"role": "user", "content": "Hello"}]
    if merged[0]["role"] != "user":
        merged.insert(0, {"role": "user", "content": "Here is the context so far:"})

    contents = [{"role": t["role"], "parts": [{"text": t["content"]}]} for t in merged]
    return "\n\n".join(system_parts), contents


def _complete_free_pollinations(msgs: list[dict[str, str]], model: str, temperature: float, json_mode: bool) -> str:
    global _FREE_NEXT_SEND_AT

    # Free no-key tier on Pollinations only serves "openai-fast" (anonymous tier).
    # Ignore sidebar/function model names like "gemini-2.5-flash" or "default-free" which cause 404 here.
    pol_model = "openai-fast"
    url = "https://text.pollinations.ai/"
    if json_mode:
        url += "?json=true"
    payload = {
        "model": pol_model,
        "messages": msgs,
        "temperature": float(temperature if temperature is not None else 0.4),
        "max_tokens": 4096 if json_mode else 2048,
        "stream": False,
    }

    deadline = time.monotonic() + 240  # overall time budget per answer
    server_retries = 0
    rate_hits = 0
    last_err = "The free no-key AI server is busy right now."

    with _FREE_LOCK:
        attempt = 0
        while attempt < 10 and time.monotonic() < deadline:
            # Wait out any cooldown gate inside the lock so nobody jumps the queue
            gate_wait = _FREE_NEXT_SEND_AT - time.monotonic()
            if gate_wait > 0:
                if time.monotonic() + gate_wait >= deadline:
                    break
                time.sleep(min(gate_wait, 65))

            attempt += 1
            try:
                r = requests.post(
                    url,
                    json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=110,
                )
            except requests.exceptions.Timeout:
                last_err = "Free AI timed out"
                server_retries += 1
                if server_retries > 2 or time.monotonic() + 12 >= deadline:
                    break
                _FREE_NEXT_SEND_AT = max(_FREE_NEXT_SEND_AT, time.monotonic() + 12)
                continue
            except requests.exceptions.ConnectionError:
                last_err = "Free AI connection error"
                server_retries += 1
                if server_retries > 2 or time.monotonic() + 10 >= deadline:
                    break
                _FREE_NEXT_SEND_AT = max(_FREE_NEXT_SEND_AT, time.monotonic() + 10)
                continue

            body_text = r.text or ""

            if r.status_code == 200:
                # Space subsequent generations (~45s per accepted request on free tier)
                _FREE_NEXT_SEND_AT = time.monotonic() + 44
                text = body_text.strip()
                ctype = (r.headers.get("content-type") or "").lower()
                if "application/json" in ctype or (text.startswith("{") and '"choices"' in text[:200]):
                    try:
                        parsed = r.json()
                        if isinstance(parsed, dict):
                            if "choices" in parsed and isinstance(parsed["choices"], list) and parsed["choices"]:
                                ch = parsed["choices"][0]
                                if isinstance(ch, dict):
                                    msg_c = (ch.get("message") or {}).get("content") or ch.get("text")
                                    if isinstance(msg_c, str) and msg_c.strip():
                                        return msg_c.strip()
                            unwrapped = False
                            for key in ("content", "text", "response"):
                                if key in parsed and isinstance(parsed[key], str) and len(parsed) <= 3:
                                    text = parsed[key].strip()
                                    unwrapped = True
                                    break
                            if not unwrapped:
                                text = json.dumps(parsed, ensure_ascii=False)
                        elif isinstance(parsed, str) and parsed.strip():
                            text = parsed.strip()
                    except Exception:
                        pass
                if not text:
                    last_err = "Empty reply from free AI"
                    if time.monotonic() + 12 >= deadline:
                        break
                    _FREE_NEXT_SEND_AT = max(_FREE_NEXT_SEND_AT, time.monotonic() + 12)
                    continue
                return text

            # ---- Error responses ----
            detail = body_text[:350]
            try:
                j = r.json()
                err = j.get("error", j) if isinstance(j, dict) else {}
                if isinstance(err, dict) and err.get("message"):
                    detail = str(err["message"])
            except Exception:
                pass
            low = (detail + " " + body_text[:300]).lower()
            retry_after = _parse_retry_seconds(r.headers, body_text)

            if r.status_code == 413:
                raise ProviderError("MODEL: Notes too long for no-key mode. Trim notes to ~2 pages or use Gemini (free key).")

            if r.status_code in (402, 429):
                is_daily = (
                    (retry_after is not None and retry_after >= 600)
                    or "daily limit" in low
                    or "daily quota" in low
                    or "per day" in low
                    or "perday" in low
                )
                if is_daily:
                    raise ProviderError(
                        "DAILY_LIMIT: Today's no-key free AI daily quota (~30 replies per day on this server's shared network) is used up. "
                        "It resets automatically (around 5:30 AM IST). For higher limits right now, switch the sidebar AI Provider to Google Gemini or Groq with a free key."
                    )
                rate_hits += 1
                wait_s = retry_after if (retry_after is not None and 0 < retry_after < 180) else 45
                wait_s = max(8, min(int(wait_s) + 2, 60))
                if rate_hits > 3 or time.monotonic() + wait_s >= deadline:
                    raise ProviderError(
                        "RATE_LIMIT: Free no-key AI is still cooling down from a recent request. Please wait about 45 seconds and click once. "
                        "(The app auto-spaces requests, but the shared daily cap still applies.)"
                    )
                _FREE_NEXT_SEND_AT = max(_FREE_NEXT_SEND_AT, time.monotonic() + wait_s)
                continue

            if r.status_code in (500, 502, 503, 504):
                # Classic API overload / busy capacity -> server asks to retry after ~10s
                server_retries += 1
                wait_s = retry_after if (retry_after is not None and 1 <= retry_after <= 90) else 11
                wait_s = max(9, min(int(wait_s) + 2, 60))
                last_err = f"Free AI server busy (HTTP {r.status_code})"
                if server_retries > 7 or time.monotonic() + wait_s >= deadline:
                    break
                _FREE_NEXT_SEND_AT = max(_FREE_NEXT_SEND_AT, time.monotonic() + wait_s)
                continue

            clean_detail = detail.replace("\n", " ")[:200]
            raise ProviderError(f"Free AI request error ({r.status_code}): {clean_detail}")

    raise ProviderError(
        "The free no-key AI servers are busy right now and didn't respond after several automatic retries. "
        "Please wait ~30 seconds and click ONCE — or switch to Google Gemini / Groq in the sidebar with a free key for instant replies."
    )


def complete_chat(
    provider: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    json_mode: bool = False,
    temperature: float = 0.4,
) -> str:
    """Send a chat request to the chosen cloud provider and return text."""
    if not api_key:
        raise ProviderError("KEY: Please enter your API key in the sidebar.")

    msgs = [dict(m) for m in messages]
    if json_mode:
        json_rule = (
            "IMPORTANT: Respond ONLY with a single valid JSON object (or array) matching the exact fields requested. "
            "No markdown code fences, no explanation outside JSON."
        )
        if msgs and msgs[0]["role"] == "system":
            msgs[0]["content"] = msgs[0]["content"] + "\n" + json_rule
        else:
            msgs.insert(0, {"role": "system", "content": json_rule})

    if provider == "free":
        # Keep total prompt well under the 16,000-character no-key limit by trimming the longest messages
        limit = 14000
        for _ in range(8):
            total_len = sum(len(m.get("content", "")) for m in msgs)
            if total_len <= limit:
                break
            longest = max(msgs, key=lambda m: len(m.get("content", "")))
            excess = total_len - limit
            c = longest["content"]
            keep = max(2000, len(c) - excess - 100)
            head = int(keep * 0.65)
            tail = keep - head
            longest["content"] = c[:head] + "\n...[middle trimmed to fit free limit]...\n" + (c[-tail:] if tail > 0 else "")

        return _complete_free_pollinations(msgs, model, temperature, json_mode)

    if provider == "gemini":
        sys_text, contents = _gemini_contents(msgs)
        payload: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": 8192,
            },
        }
        if sys_text:
            payload["systemInstruction"] = {"parts": [{"text": sys_text}]}
        if json_mode:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        data = _post_json(url, {"x-goog-api-key": api_key, "Content-Type": "application/json"}, payload)
        candidates = data.get("candidates") or []
        if not candidates:
            reason = data.get("promptFeedback", {}).get("blockReason", "unknown")
            raise ProviderError(f"Gemini could not answer this request (reason: {reason}). Try rephrasing your notes/topic.")
        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(str(p.get("text", "")) for p in parts if isinstance(p, dict)).strip()
        if not text:
            raise ProviderError("Gemini returned an empty response. Please try again.")
        return text

    # OpenAI-compatible chat completions (OpenAI or Groq)
    base_url = "https://api.openai.com/v1" if provider == "openai" else "https://api.groq.com/openai/v1"
    payload = {
        "model": model,
        "messages": msgs,
        "temperature": temperature,
    }
    if json_mode and provider == "openai":
        payload["response_format"] = {"type": "json_object"}

    data = _post_json(
        f"{base_url}/chat/completions",
        {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        payload,
    )
    try:
        return (data["choices"][0]["message"]["content"] or "").strip()
    except Exception as e:
        raise ProviderError("Unexpected response format from AI provider.") from e


def complete_json(
    provider: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.4,
) -> dict[str, Any]:
    """Complete chat in JSON mode with one automatic retry if JSON parsing fails."""
    raw = complete_chat(provider, api_key, model, messages, json_mode=True, temperature=temperature)
    try:
        obj = _extract_json(raw)
        if isinstance(obj, dict):
            return obj
        return {"items": obj}
    except ValueError:
        # For provider == "free", complete_chat's internal gate automatically waits out
        # the ~45s spacing before this retry so the retry does not trigger a 402 rate limit.
        retry_msgs = [dict(m) for m in messages] + [
            {"role": "assistant", "content": raw[:2000]},
            {"role": "user", "content": "Your last reply was not valid JSON. Return ONLY the corrected, complete, valid JSON object now. Use \\n for line breaks inside strings and escape double quotes."},
        ]
        raw2 = complete_chat(provider, api_key, model, retry_msgs, json_mode=True, temperature=0.2)
        try:
            obj = _extract_json(raw2)
        except ValueError:
            raise ProviderError(
                "The AI's reply got cut off or wasn't in the expected format. Please click once more (or shorten very long notes)."
            ) from None
        if isinstance(obj, dict):
            return obj
        raise ProviderError("AI returned an unexpected JSON structure. Please click Generate again.") from None


def test_connection(provider: str, api_key: str, model: str) -> str:
    return complete_chat(
        provider,
        api_key,
        model,
        [{"role": "user", "content": "Reply with exactly: OK"}],
        temperature=0.0,
    )


def transcribe_audio(audio_bytes: bytes, mime_type: str, provider: str, api_key: str) -> str:
    """Convert microphone audio to text for free using Gemini or Groq Whisper."""
    if provider == "free":
        raise ProviderError("Clip transcription needs a free Gemini/Groq key. Use the '🎙️ Click to speak' button above — it needs no key!")
    if not api_key:
        raise ProviderError("KEY: Please enter your API key in the sidebar.")

    mt = (mime_type or "audio/wav").split(";")[0].strip().lower()
    ext = "wav"
    if "webm" in mt:
        ext = "webm"
    elif "mp4" in mt or "m4a" in mt or "x-m4a" in mt:
        ext = "m4a"
    elif "mpeg" in mt or "mp3" in mt:
        ext = "mp3"
    elif "ogg" in mt:
        ext = "ogg"

    if provider == "groq":
        for stt_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
            try:
                r = requests.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    files={"file": (f"audio.{ext}", audio_bytes, mt)},
                    data={"model": stt_model, "response_format": "json"},
                    timeout=90,
                )
                if r.status_code == 400 and stt_model == "whisper-large-v3-turbo":
                    continue  # fallback to whisper-large-v3
                if r.status_code >= 400:
                    raise ProviderError(f"Groq transcription error ({r.status_code}): {r.text[:300]}")
                return (r.json().get("text") or "").strip()
            except requests.exceptions.RequestException as e:
                raise ProviderError("Could not reach Groq. Check your internet.") from e
        return ""

    if provider == "gemini":
        b64 = base64.b64encode(audio_bytes).decode("ascii")
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"inline_data": {"mime_type": mt, "data": b64}},
                        {"text": "Transcribe this audio verbatim. Return ONLY the spoken words with no labels, quotes, or commentary. If nothing was spoken clearly, return an empty string."},
                    ],
                }
            ],
            "generationConfig": {"temperature": 0.0},
        }
        data = _post_json(url, {"x-goog-api-key": api_key, "Content-Type": "application/json"}, payload, timeout=90)
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") if candidates else []
        return "".join(str(p.get("text", "")) for p in (parts or []) if isinstance(p, dict)).strip()

    # OpenAI Whisper
    try:
        r = requests.post(
            "https://api.openai.com/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {api_key}"},
            files={"file": (f"audio.{ext}", audio_bytes, mt)},
            data={"model": "whisper-1"},
            timeout=90,
        )
        if r.status_code >= 400:
            raise ProviderError(f"OpenAI transcription error ({r.status_code}): {r.text[:300]}")
        return (r.json().get("text") or "").strip()
    except requests.exceptions.RequestException as e:
        raise ProviderError("Could not reach OpenAI. Check your internet.") from e
