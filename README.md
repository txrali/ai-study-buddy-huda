# ✦ AI Study Buddy

A beginner-friendly **Streamlit** study app with a **Modern Dark Glass** interface that turns your notes into summaries, quizzes, 3D flip flashcards, and a **class-wise voice tutor** — using **free online AI** (no paid OpenAI billing required).

## Features
- **🦸 Hero Teacher Mode (6 distinct teaching styles + Normal Teacher)** — tap the big **🦸 Choose Character** button (main screen or sidebar) to open a visual character gallery with animated avatars, teaching styles, and voice tones, or use the quick-switcher buttons / sidebar dropdown: Hulk, Iron Man, Thor, Captain America, Spider-Man, Doctor Strange, or Normal Teacher.
  - **Hulk (Angry Rage):** short punchy sentences, angry at the problem (never at you!), power-chant memory hooks, deep/loud/fast voice, rage-shake + green/red flames.
  - **Iron Man (Genius Tech):** witty JARVIS quips, tech/rocket/gadget analogies, Stark shortcuts, confident voice, pulsing arc reactor + hologram HUD rings.
  - **Thor (God of Thunder):** booming epic warrior speech, storm/battle analogies, deep slow voice, lightning bolts.
  - **Captain America (Star Coach):** warm, disciplined coach, step-by-step drills, steady voice, shield + starlight.
  - **Spider-Man (Friendly Buddy):** funny relatable school-buddy jokes, bright energetic voice, web-swinging + comic speech burst.
  - **Doctor Strange (Mystic Master):** calm mystical master, hidden-pattern & multiverse metaphors, deep calm voice, rotating golden magic circles.
  - **Waifu-style live animated Hero Stage:** original pure-SVG animated characters (breathe, blink, react) with **lip-sync mouth animation while speaking**, live word-highlighted speech bubble, and hero-specific voice pitch/rate/volume. Zero external image links, zero copyright art.
  - *Honest voice note:* browser `speechSynthesis` cannot clone real movie actors' voices or literally scream — Hero voices combine pitch, speed, volume, voice selection, and character catchphrases.
- **📸 Handwritten Notes Photo → Perfect Neat Notes** (in **Summary** tab):
  - Upload from gallery **or** take a photo with camera → read **privately inside the visitor's own browser** using **Tesseract.js (WebAssembly)** — no API key, no OCR server, no shared OCR quota, unlimited use.
  - Editable extracted-text box lets students fix any handwriting misreads side-by-side with the photo preview before AI runs.
  - AI cleans OCR slips (e.g. `6H20` → `H₂O`) and produces a polished title, Big Idea overview, structured headings/bullets, key-terms table, formulas, and exam tips — plus download as `.md` and one-click copy into study notes for quizzes/flashcards.
- **📸 Question / Exercise Photo → Step-by-Step Hero Solution** (in **Ask AI** tab):
  - Upload a photo of any math/science/exam exercise → verify/correct the extracted question → AI solves step-by-step with the final answer, verification, and common-mistake tips **in your chosen Hero's style and voice**.
- **📝 Summary** — overview, key points, important terms, hero-voice read-aloud button, and `.md` download.
- **🎓 Class Tutor** — explain any topic tailored to a specific class/grade (Class 1–12, College, or custom like `Class 10 CBSE`) in your Hero's teaching style, with lip-synced animated Hero voice output and doubt-solving by text or mic.
- **❓ Quiz** — interactive multiple-choice quiz with instant feedback and score tracking.
- **🃏 3D Flashcards** — pure-CSS 3D flip cards (no page reload).
- **💬 Ask AI** — photo question solver + chat with your notes or any general study question (notes optional) in Hero style.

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
├── app.py                # Streamlit UI, Dark Glass theme, 3D cards, Hero selectors & photo studios
├── heroes.py             # 6 Hero personas + Normal Teacher: teaching styles, catchphrases, voice profiles
├── hero_avatars.py       # Original animated SVG heroes + lip-synced speaking Hero Stage
├── ocr_reader.py         # Pillow preprocessing + self-contained Tesseract.js browser OCR component
├── providers.py          # Unified online AI client (Free Instant AI, Gemini, Groq, OpenAI) + speech-to-text
├── ai.py                 # Study packs, Ask AI, make_neat_notes, solve_question_text
├── tutor.py              # Class-wise tutor explanations and interactive doubt-solving (Hero-aware)
├── .streamlit/
│   └── config.toml       # Dark theme configuration
├── requirements.txt
├── .env.example
└── README.md
```

---
Designed & Developed with ❤️ by **Mohammed Ali Huda** • Bihar, India
