# ✦ AI Study Buddy

A beginner-friendly **Streamlit** study app with a **Modern Dark Glass** interface that turns your notes into summaries, quizzes, 3D flip flashcards, and a **class-wise voice tutor** — using **free online AI** (no paid OpenAI billing required).

## Features
- **📝 Summary** — overview, key points, important terms, read-aloud button, and `.md` download.
- **🎓 Class Tutor** — explain any topic tailored to a specific class/grade (Class 1–12, College, or custom like `Class 10 CBSE`), using your notes for context.
  - **Voice input:** speak your topic or your doubt into the microphone (transcribed online for free via Gemini or Groq Whisper).
  - **Voice output (100% free):** read lessons and answers aloud using your browser's built-in speech voices (including Indian English / Hindi voices), with voice picker and speed control.
  - **Doubt check at the end:** the tutor asks a check question and invites doubts, checks your answer, and keeps helping until you're clear.
- **❓ Quiz** — interactive multiple-choice quiz with instant feedback and score tracking.
- **🃏 3D Flashcards** — pure-CSS 3D flip cards (no page reload).
- **💬 Ask AI** — chat with your notes or ask any general study question (notes optional).

## Supported AI Providers (all online / cloud)
| Provider | Cost / Sign-up | What you get |
|---|---|---|
| **Free Instant AI** (default) | **FREE — NO API key, NO sign-up, NO age gate** | Summaries, quizzes, flashcards, class tutor, doubts. Built-in auto-spacing & auto-retry for busy servers. Shared fair-use quota: ~30 AI replies/day per server network (resets 00:00 UTC / 5:30 AM IST), 5 quiz Qs / 6 cards per pack. |
| **Google Gemini** | **FREE tier key** (no card; Google requires 18+ — under 18? Ask a parent/teacher to generate a key from their account) | Higher rate/daily limits + microphone clip transcription |
| **Groq** | **FREE tier key** (18+ terms) | Super-fast Llama models + **free Whisper** microphone transcription |
| **OpenAI** (optional) | Paid | Kept available if you ever add billing credits |

### Automatic voice replies (auto-read answers aloud)
- Turn on **🔊 Auto-read AI answers aloud** in the sidebar (ON by default).
- Whenever a new Class Tutor lesson, doubt answer, or Ask AI reply arrives, **it automatically speaks the answer out loud** — no Play click needed.
- Each reply bar includes **🔁 Replay** and **⏹ Stop voice**, and rerunning the page never repeats old answers.
- Hindi replies automatically use a Hindi voice when available; English replies prefer Indian English voices.
- When you **speak a doubt** with the green 🎙️ button, the app **fills and submits it automatically**, then speaks the answer back.

### Voice input without any API key
The green **🎙️ Speak your topic / Speak your doubt** buttons use your browser's built-in Web Speech API (`speechRecognition`) — **100% free, no API key, no age check**. Supports English (India), हिन्दी, English (US), and Hinglish.

> Note: Voice narration (reading aloud) runs locally in your browser's `speechSynthesis` engine — **zero API calls, zero cost, unlimited use**.

## Quick Start

### 1. Install dependencies
```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Run the app
```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```
Open **http://localhost:8501** in **Chrome or Edge** (best microphone + voice support).

### 3. Get your FREE API key (1 minute, no card needed)
1. In the sidebar, leave **AI Provider** set to **Google Gemini (FREE tier)**.
2. Click the sidebar link **Get your FREE Gemini key here** (opens <https://aistudio.google.com/apikey>).
3. Sign in with your Google account → click **Create API key** → **Copy**.
4. Paste the key (`AIza...`) into the sidebar password box.
5. Click **🧪 Test AI connection** — you should see `Success!`.

*(You can optionally save it in a `.env` file instead — copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`. Never share your key publicly or paste it in chats.)*

## Voice & Microphone Tips
- When you click **Record** on a microphone widget, click **Allow** when the browser asks for mic permission.
- You can also allow it via the **🔒 lock icon** in the address bar → **Microphone → Allow**, then refresh.
- Make sure Windows Settings → Privacy → Microphone is enabled for desktop apps.
- Voice narration plays inside the browser frame — use the **voice dropdown** to pick a voice and the **sidebar speed slider** to adjust speed.

## Project Structure
```text
.
├── app.py            # Streamlit UI, Dark Glass theme, 3D cards, free browser voice player
├── providers.py      # Unified online AI client (Gemini, Groq, OpenAI) + speech-to-text
├── ai.py             # Study pack generation (summary, quiz, flashcards) + Ask AI chat
├── tutor.py          # Class-wise tutor explanations and interactive doubt-solving
├── .streamlit/
│   └── config.toml   # Dark theme configuration
├── requirements.txt
├── .env.example
└── README.md
```

---
Designed & Developed with ❤️ by **Mohammed Ali Huda** • Bihar, India
