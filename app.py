import hashlib
import html
import json
import re

import streamlit as st
import streamlit.components.v1 as components

from ai import ask_question, generate_study_pack, make_neat_notes, solve_question_text
from hero_avatars import AVATAR_CSS, hero_stage_card_html, hero_svg, render_hero_stage, render_voice_preview
from heroes import HERO_ORDER, HEROES, get_hero, hero_key_from_label
from ocr_reader import get_photo_ocr_text
from providers import (
    DEFAULT_MODELS,
    MODEL_OPTIONS,
    PROVIDER_LABELS,
    get_api_key,
    parse_model_name,
    test_connection,
    transcribe_audio,
)
from tutor import answer_doubt, get_tutor_explanation

st.set_page_config(
    page_title="AI Study Buddy",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS — Modern Dark Glass theme
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Ambient background glow */
.stApp {
    background-color: #0B1020;
    background-image:
        radial-gradient(1000px 600px at 8% -10%, rgba(139, 92, 246, 0.24), transparent 60%),
        radial-gradient(900px 550px at 95% 5%, rgba(59, 130, 246, 0.20), transparent 60%),
        radial-gradient(800px 600px at 50% 105%, rgba(16, 185, 129, 0.10), transparent 60%);
    background-attachment: fixed;
}

#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: transparent;
    background-color: transparent;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

/* Sidebar glass */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(20, 27, 52, 0.92) 0%, rgba(12, 17, 36, 0.96) 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] .stMarkdown h2 {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}
section[data-testid="stSidebar"] a {
    color: #A78BFA !important;
    font-weight: 600;
}

/* Glass containers (keyed containers get class st-key-glass_*) */
[class*="st-key-glass_"] {
    background: linear-gradient(145deg, rgba(255, 255, 255, 0.055), rgba(255, 255, 255, 0.02)) !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-radius: 20px !important;
    padding: 20px 22px !important;
    backdrop-filter: blur(16px);
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.28);
}

/* Inputs */
.stTextArea textarea, .stTextInput input {
    background: rgba(11, 16, 32, 0.75) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    color: #F1F5F9 !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #8B5CF6 !important;
    box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.22) !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, background 0.2s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px);
    border-color: rgba(139, 92, 246, 0.6) !important;
    box-shadow: 0 6px 20px rgba(139, 92, 246, 0.25);
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg, #8B5CF6 0%, #6366F1 50%, #3B82F6 100%) !important;
    border: none !important;
    color: white !important;
    padding: 0.65rem 1.2rem !important;
    box-shadow: 0 8px 26px rgba(124, 58, 237, 0.38) !important;
}

/* Tabs */
.stTabs [role="tablist"] {
    gap: 8px !important;
    background: rgba(255, 255, 255, 0.035);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 6px;
    width: fit-content;
}
.stTabs [role="tab"] {
    border-radius: 11px !important;
    padding: 9px 20px !important;
    color: #94A3B8 !important;
    font-weight: 600 !important;
    border: 1px solid transparent !important;
    background: transparent !important;
}
.stTabs [role="tab"]:hover {
    color: #E2E8F0 !important;
    background: rgba(255, 255, 255, 0.05) !important;
}
.stTabs [role="tab"][aria-selected="true"],
.stTabs [role="tab"][data-selected="true"] {
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.32), rgba(59, 130, 246, 0.26)) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(139, 92, 246, 0.45) !important;
}
.stTabs [data-testid="stTabHighlight"],
.stTabs [data-testid="stTabBorder"] {
    display: none !important;
}

/* Expander */
[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 14px !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.035);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 12px 16px;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 14px !important;
}

/* Hero banner */
.hero-wrap {
    position: relative;
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.18) 0%, rgba(59, 130, 246, 0.10) 55%, rgba(16, 185, 129, 0.08) 100%);
    border: 1px solid rgba(139, 92, 246, 0.28);
    border-radius: 26px;
    padding: 34px 38px;
    margin-bottom: 26px;
    backdrop-filter: blur(20px);
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    overflow: hidden;
}
.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.4);
    color: #6EE7B7;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    padding: 5px 13px;
    border-radius: 999px;
    margin-bottom: 14px;
}
.hero-dot {
    width: 7px; height: 7px;
    background: #34D399;
    border-radius: 50%;
    box-shadow: 0 0 10px #34D399;
}
.hero-title {
    font-size: 2.75rem;
    font-weight: 800;
    line-height: 1.12;
    margin: 0 0 12px 0;
    background: linear-gradient(90deg, #FFFFFF 0%, #DDD6FE 45%, #93C5FD 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    color: #94A3B8;
    font-size: 1.08rem;
    margin: 0;
    max-width: 720px;
    line-height: 1.6;
}
.hero-credit {
    position: absolute;
    top: 26px;
    right: 30px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: #CBD5E1;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 7px 14px;
    border-radius: 999px;
    backdrop-filter: blur(10px);
}
.hero-credit span { color: #E9D5FF; font-weight: 700; }

/* Developer profile card (sidebar) */
.dev-card {
    display: flex;
    align-items: center;
    gap: 12px;
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.14), rgba(59, 130, 246, 0.07));
    border: 1px solid rgba(139, 92, 246, 0.28);
    border-radius: 16px;
    padding: 14px 15px;
    margin-top: 14px;
}
.dev-avatar {
    width: 42px;
    height: 42px;
    min-width: 42px;
    border-radius: 50%;
    background: linear-gradient(135deg, #8B5CF6, #3B82F6);
    color: white;
    font-weight: 800;
    font-size: 0.95rem;
    display: flex;
    align-items: center;
    justify-content: center;
    letter-spacing: 0.03em;
    box-shadow: 0 4px 14px rgba(139, 92, 246, 0.4);
}
.dev-name { color: #F8FAFC; font-weight: 700; font-size: 0.94rem; line-height: 1.25; }
.dev-role { color: #A78BFA; font-size: 0.74rem; font-weight: 600; margin-top: 2px; }
.dev-loc { color: #94A3B8; font-size: 0.76rem; margin-top: 2px; }

/* Footer credit */
.footer-credit {
    margin-top: 40px;
    padding: 20px;
    text-align: center;
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 18px;
    color: #94A3B8;
    font-size: 0.9rem;
}
.footer-credit strong {
    background: linear-gradient(90deg, #DDD6FE, #93C5FD);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
    font-size: 1rem;
}
.footer-sub {
    color: #64748B;
    font-size: 0.78rem;
    margin-top: 6px;
}

/* Section headings */
.sec-title {
    font-size: 1.35rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0 0 14px 0;
}
.sec-sub {
    color: #94A3B8;
    font-size: 0.92rem;
    margin: -6px 0 16px 0;
}

/* Summary cards */
.overview-box {
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.14), rgba(59, 130, 246, 0.08));
    border-left: 4px solid #8B5CF6;
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 18px;
    color: #E2E8F0;
    font-size: 1.06rem;
    line-height: 1.7;
}
.label-chip {
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #C4B5FD;
    margin-bottom: 8px;
}
.kp-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 22px;
}
.kp-item {
    background: rgba(255, 255, 255, 0.035);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 15px 17px;
    color: #E2E8F0;
    font-size: 0.96rem;
    line-height: 1.55;
    display: flex;
    gap: 11px;
}
.kp-num {
    color: #A78BFA;
    font-weight: 800;
    min-width: 20px;
}
.terms-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
}
.term-card {
    background: linear-gradient(145deg, rgba(59, 130, 246, 0.11), rgba(255, 255, 255, 0.03));
    border: 1px solid rgba(96, 165, 250, 0.22);
    border-radius: 14px;
    padding: 16px 18px;
}
.term-name {
    color: #93C5FD;
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 6px;
}
.term-def {
    color: #CBD5E1;
    font-size: 0.9rem;
    line-height: 1.55;
}

/* Quiz */
.q-badge {
    display: inline-block;
    background: rgba(139, 92, 246, 0.2);
    color: #C4B5FD;
    font-weight: 700;
    font-size: 0.75rem;
    letter-spacing: 0.06em;
    padding: 4px 11px;
    border-radius: 999px;
    margin-bottom: 10px;
}
.q-text {
    color: #F8FAFC;
    font-size: 1.08rem;
    font-weight: 600;
    line-height: 1.55;
    margin-bottom: 10px;
}
.score-pill {
    display: inline-block;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #6EE7B7;
    padding: 6px 16px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.9rem;
}

/* Tutor & doubts */
.tutor-grade-tag {
    display: inline-block;
    background: rgba(16, 185, 129, 0.15);
    border: 1px solid rgba(16, 185, 129, 0.35);
    color: #6EE7B7;
    font-weight: 700;
    font-size: 0.76rem;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 10px;
}
.check-question-box {
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.20), rgba(59, 130, 246, 0.12));
    border: 1px solid rgba(139, 92, 246, 0.4);
    border-radius: 16px;
    padding: 18px 22px;
    margin-bottom: 16px;
}
.check-question-label {
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #C4B5FD;
    margin-bottom: 6px;
}
.check-question-text {
    color: #F8FAFC;
    font-size: 1.12rem;
    font-weight: 600;
    line-height: 1.5;
}

/* Empty state */
.empty-state {
    text-align: center;
    padding: 44px 20px;
    background: rgba(255, 255, 255, 0.025);
    border: 1px dashed rgba(139, 92, 246, 0.3);
    border-radius: 20px;
    margin: 12px 0;
}
.empty-icon { font-size: 2.4rem; margin-bottom: 10px; }
.empty-title { font-weight: 700; font-size: 1.15rem; color: #E2E8F0; margin-bottom: 6px; }
.empty-sub { color: #94A3B8; font-size: 0.92rem; }

/* 3D Flip flashcards (pure CSS, no page reload) */
.fc-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 18px;
    margin-top: 14px;
}
.fc-wrap { perspective: 1200px; height: 230px; }
.fc-cb { position: absolute; opacity: 0; pointer-events: none; }
.fc-card {
    display: block;
    width: 100%;
    height: 100%;
    cursor: pointer;
    position: relative;
}
.fc-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transform-style: preserve-3d;
    transition: transform 0.65s cubic-bezier(0.4, 0.2, 0.2, 1);
}
.fc-cb:checked ~ .fc-card .fc-inner {
    transform: rotateY(180deg);
}
.fc-face {
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    border-radius: 20px;
    padding: 20px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    user-select: none;
    overflow: hidden;
}
.fc-front {
    background: linear-gradient(145deg, rgba(139, 92, 246, 0.24), rgba(59, 130, 246, 0.12));
    border: 1px solid rgba(139, 92, 246, 0.38);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.3);
}
.fc-back {
    transform: rotateY(180deg);
    background: linear-gradient(145deg, rgba(16, 185, 129, 0.24), rgba(6, 182, 212, 0.14));
    border: 1px solid rgba(52, 211, 153, 0.4);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.3);
}
.fc-tag {
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
.fc-front .fc-tag { color: #C4B5FD; }
.fc-back .fc-tag { color: #6EE7B7; }
.fc-front .fc-body {
    color: #F8FAFC;
    font-weight: 700;
    font-size: 1.06rem;
    line-height: 1.45;
    margin: 8px 0;
}
.fc-back .fc-body {
    color: #ECFDF5;
    font-weight: 500;
    font-size: 0.96rem;
    line-height: 1.5;
    margin: 8px 0;
}
.fc-hint {
    font-size: 0.74rem;
    color: rgba(226, 232, 240, 0.62);
}

@media (max-width: 1100px) {
    .fc-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .terms-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 700px) {
    .fc-grid, .kp-grid, .terms-grid { grid-template-columns: 1fr; }
    .hero-title { font-size: 2rem; }
    .hero-credit { position: static; display: inline-block; margin-bottom: 12px; }
}
</style>
"""
st.markdown(CUSTOM_CSS + f"<style>{AVATAR_CSS}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def render_empty(icon: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="empty-state">'
        f'<div class="empty-icon">{icon}</div>'
        f'<div class="empty-title">{html.escape(title)}</div>'
        f'<div class="empty-sub">{html.escape(subtitle)}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def show_ai_error(msg: str) -> None:
    prefixes = ("KEY:", "QUOTA:", "RATE_LIMIT:", "DAILY_LIMIT:", "MODEL:", "PERMISSION:")
    matched = next((p for p in prefixes if msg.startswith(p)), None)
    clean = msg.removeprefix(matched).strip() if matched else msg
    if matched in ("RATE_LIMIT:", "DAILY_LIMIT:"):
        st.warning(clean)
    else:
        st.error(clean)


def clear_study_state() -> None:
    for k in list(st.session_state.keys()):
        if k.startswith("quiz_") or k in ("summary", "chat_history"):
            st.session_state.pop(k, None)


def _clean_for_speech(text: str) -> str:
    t = text or ""
    t = re.sub(r"```.*?```", " ", t, flags=re.DOTALL)
    t = re.sub(r"[#*`_>~|]", "", t)
    t = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:14000]


def render_voice_player(text: str, unique_id: str, rate: float = 1.0, compact: bool = False, label: str = "🔊 Read aloud", pitch: float = 1.0, volume: float = 1.0) -> None:
    """100% free browser voice narration (uses your device's built-in speech voices)."""
    speech_text = _clean_for_speech(text)
    js_text = json.dumps(speech_text)
    height = 64 if compact else 125
    btn_label = label if not compact else "🔊 Listen"
    btn_pad = "7px 14px" if compact else "10px 20px"
    font_sz = "0.85rem" if compact else "0.92rem"

    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ margin: 0; font-family: 'Segoe UI', sans-serif; background: transparent; }}
  .box {{
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(139,92,246,0.25);
    border-radius: 12px; padding: 8px 10px; color: #E2E8F0;
  }}
  button {{
    cursor: pointer; border-radius: 9px; border: 1px solid rgba(139,92,246,0.5);
    padding: {btn_pad}; font-size: {font_sz}; font-weight: 600; color: #fff;
    background: linear-gradient(135deg, #8B5CF6, #3B82F6);
    transition: opacity 0.15s ease;
  }}
  button:hover {{ opacity: 0.9; }}
  button.stop {{ background: rgba(255,255,255,0.06); border-color: rgba(255,255,255,0.2); }}
  select {{
    background: #131B33; color: #E2E8F0; border: 1px solid rgba(255,255,255,0.15);
    border-radius: 8px; padding: 6px 8px; font-size: {font_sz}; max-width: 220px;
  }}
  .status {{ font-size: 0.78rem; color: #94A3B8; margin-left: auto; }}
</style>
</head>
<body>
<div class="box">
  <button id="playBtn">{btn_label}</button>
  <button id="stopBtn" class="stop">⏹ Stop</button>
  <select id="voiceSel"></select>
  <span class="status" id="status">Free voice • Ready</span>
</div>
<script>
  const TEXT = {js_text};
  const RATE = {float(rate)};
  const PITCH = {float(pitch)};
  const VOLUME = {float(volume)};
  const playBtn = document.getElementById('playBtn');
  const stopBtn = document.getElementById('stopBtn');
  const voiceSel = document.getElementById('voiceSel');
  const statusEl = document.getElementById('status');
  let voices = [];

  const synth = window.parent.speechSynthesis || window.speechSynthesis;
  const Utterance = window.parent.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
  function loadVoices() {{
    voices = synth ? synth.getVoices() : [];
    voiceSel.innerHTML = '';
    if (!voices.length) {{
      const opt = document.createElement('option');
      opt.textContent = 'Default system voice';
      voiceSel.appendChild(opt);
      return;
    }}
    // Sort so English / Hindi voices appear near top
    const scored = voices.map((v, idx) => {{
      let s = 50;
      const name = (v.name + ' ' + v.lang).toLowerCase();
      if (v.lang && v.lang.toLowerCase().startsWith('en-in')) s = 0;
      else if (v.lang && v.lang.toLowerCase().startsWith('en')) s = 5;
      else if (v.lang && v.lang.toLowerCase().startsWith('hi')) s = 8;
      if (name.includes('google') || name.includes('natural') || name.includes('aria') || name.includes('zira')) s -= 2;
      return {{ v, idx, s }};
    }}).sort((a, b) => a.s - b.s || a.idx - b.idx);

    scored.forEach((item, i) => {{
      const opt = document.createElement('option');
      opt.value = item.idx;
      opt.textContent = item.v.name.slice(0, 34) + ' (' + item.v.lang + ')';
      voiceSel.appendChild(opt);
      if (i === 0) voiceSel.selectedIndex = 0;
    }});
  }}

  if (synth) {{
    loadVoices();
    synth.onvoiceschanged = loadVoices;
  }} else {{
    statusEl.textContent = 'Speech not supported in this browser';
  }}

  function splitChunks(text, size) {{
    const sentences = text.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [text];
    const chunks = [];
    let cur = '';
    for (const s of sentences) {{
      if ((cur + ' ' + s).length > size && cur) {{ chunks.push(cur.trim()); cur = s; }}
      else {{ cur = (cur + ' ' + s).trim(); }}
    }}
    if (cur) chunks.push(cur.trim());
    return chunks;
  }}

  playBtn.onclick = function() {{
    if (!synth) return;
    synth.cancel();
    if (!TEXT) {{ statusEl.textContent = 'Nothing to read'; return; }}
    const chosenIdx = parseInt(voiceSel.value);
    const v = voices[chosenIdx];
    const chunks = splitChunks(TEXT, 180);
    statusEl.textContent = '🔊 Speaking... (0/' + chunks.length + ')';
    chunks.forEach((c, i) => {{
      const u = new Utterance(c);
      if (v) {{ u.voice = v; u.lang = v.lang; }}
      u.rate = RATE;
      u.pitch = PITCH;
      u.volume = VOLUME;
      u.onstart = function() {{ statusEl.textContent = '🔊 Speaking... (' + (i + 1) + '/' + chunks.length + ')'; }};
      if (i === chunks.length - 1) {{
        u.onend = function() {{ statusEl.textContent = '✓ Finished'; }};
        u.onerror = function() {{ statusEl.textContent = 'Stopped'; }};
      }}
      synth.speak(u);
    }});
  }};
  stopBtn.onclick = function() {{
    if (synth) synth.cancel();
    statusEl.textContent = '⏹ Stopped';
  }};
</script>
</body>
</html>
"""
    components.html(html_code, height=height, scrolling=False)


def render_auto_speaker(text: str, speech_id: str, rate: float = 1.0) -> None:
    """Automatically speaks new AI replies aloud using the browser's free built-in voices.

    Uses the top window's speechSynthesis and remembers spoken IDs in browser memory so reruns
    never repeat the same answer. Includes Replay and Stop controls.
    """
    clean = _clean_for_speech(text)
    js_text = json.dumps(clean)
    js_id = json.dumps(speech_id)
    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ margin: 0; font-family: 'Segoe UI', sans-serif; background: transparent; }}
  .bar {{
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    background: linear-gradient(135deg, rgba(16,185,129,0.16), rgba(6,182,212,0.10));
    border: 1px solid rgba(52,211,153,0.4);
    border-radius: 12px; padding: 8px 12px; color: #ECFDF5;
  }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; background: #34D399; box-shadow: 0 0 10px #34D399; }}
  button {{
    cursor: pointer; border-radius: 8px; padding: 6px 12px; font-size: 0.82rem; font-weight: 700;
    color: #fff; border: 1px solid rgba(52,211,153,0.45); background: rgba(16,185,129,0.22);
  }}
  button.stop {{ background: rgba(239,68,68,0.18); border-color: rgba(239,68,68,0.4); }}
  .status {{ font-size: 0.84rem; font-weight: 600; color: #A7F3D0; }}
</style>
</head>
<body>
<div class="bar">
  <span class="dot"></span>
  <span class="status" id="stTxt">🔊 Preparing voice answer...</span>
  <button id="replayBtn">🔁 Replay</button>
  <button id="stopBtn" class="stop">⏹ Stop voice</button>
</div>
<script>
  const TEXT = {js_text};
  const SID = {js_id};
  const RATE = {float(rate)};
  const synth = window.parent.speechSynthesis || window.speechSynthesis;
  const Utterance = window.parent.SpeechSynthesisUtterance || window.SpeechSynthesisUtterance;
  const stTxt = document.getElementById('stTxt');

  if (!window.parent.__asbSpoken) window.parent.__asbSpoken = {{}};
  let voices = [];
  function loadV() {{ voices = synth ? synth.getVoices() : []; }}
  if (synth) {{ loadV(); synth.onvoiceschanged = loadV; }}

  function pickVoice(isHindi) {{
    if (!voices.length) return null;
    if (isHindi) {{
      const hi = voices.find(v => (v.lang || '').toLowerCase().startsWith('hi'));
      if (hi) return hi;
    }}
    const prefs = [
      v => (v.lang || '').toLowerCase() === 'en-in' && (v.name || '').toLowerCase().includes('google'),
      v => (v.lang || '').toLowerCase() === 'en-in',
      v => (v.name || '').toLowerCase().includes('natural') && (v.lang || '').toLowerCase().startsWith('en'),
      v => (v.name || '').toLowerCase().includes('aria') || (v.name || '').toLowerCase().includes('zira'),
      v => (v.lang || '').toLowerCase().startsWith('en')
    ];
    for (const fn of prefs) {{ const found = voices.find(fn); if (found) return found; }}
    return voices[0];
  }}

  function splitChunks(t, size) {{
    const sentences = t.match(/[^.!?]+[.!?]+|[^.!?]+$/g) || [t];
    const chunks = []; let cur = '';
    for (const s of sentences) {{
      if ((cur + ' ' + s).length > size && cur) {{ chunks.push(cur.trim()); cur = s; }}
      else {{ cur = (cur + ' ' + s).trim(); }}
    }}
    if (cur) chunks.push(cur.trim());
    return chunks;
  }}

  function speakNow() {{
    if (!synth) {{ stTxt.textContent = 'Voice not supported in this browser.'; return; }}
    synth.cancel();
    if (!TEXT) {{ stTxt.textContent = 'Nothing to read.'; return; }}
    const isHindi = /[\\u0900-\\u097F]/.test(TEXT);
    const v = pickVoice(isHindi);
    const chunks = splitChunks(TEXT, 180);
    chunks.forEach((c, i) => {{
      const u = new Utterance(c);
      if (v) {{ u.voice = v; u.lang = v.lang; }} else {{ u.lang = isHindi ? 'hi-IN' : 'en-IN'; }}
      u.rate = RATE;
      u.onstart = function() {{ stTxt.textContent = '🔊 Reading answer aloud... (' + (i + 1) + '/' + chunks.length + ')'; }};
      if (i === chunks.length - 1) {{
        u.onend = function() {{ stTxt.textContent = '✅ Finished reading — ask another doubt or replay!'; }};
        u.onerror = function() {{ stTxt.textContent = 'Voice stopped.'; }};
      }}
      synth.speak(u);
    }});
  }}

  // Speak automatically once for each new answer ID (never repeats on rerun)
  if (TEXT && !window.parent.__asbSpoken[SID]) {{
    window.parent.__asbSpoken[SID] = true;
    setTimeout(speakNow, 350);
  }} else if (window.parent.__asbSpoken[SID]) {{
    stTxt.textContent = '🔊 Voice reply ready — click Replay to hear again.';
  }}

  document.getElementById('replayBtn').onclick = speakNow;
  document.getElementById('stopBtn').onclick = function() {{
    if (synth) synth.cancel();
    stTxt.textContent = '⏹ Voice stopped.';
  }};
</script>
</body>
</html>
"""
    components.html(html_code, height=54, scrolling=False)


def render_browser_mic(target_substring: str, comp_key: str, label: str = "🎙️ Click to speak (Free — no key needed)", auto_submit: bool = False) -> None:
    """Free speech-to-text directly in the browser (Web Speech API). Writes text straight into a Streamlit input."""
    sel = json.dumps(f'input[placeholder*="{target_substring}"]')
    lbl = json.dumps(label)
    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ margin: 0; font-family: 'Segoe UI', sans-serif; background: transparent; }}
  .wrap {{
    background: rgba(16, 185, 129, 0.07);
    border: 1px solid rgba(16, 185, 129, 0.28);
    border-radius: 12px;
    padding: 10px 12px;
  }}
  .row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  button {{
    cursor: pointer; border-radius: 9px; border: none;
    padding: 8px 14px; font-size: 0.88rem; font-weight: 700; color: #fff;
    background: linear-gradient(135deg, #10B981, #059669);
    transition: opacity 0.15s ease;
  }}
  button:hover {{ opacity: 0.92; }}
  button.stop {{ background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.2); font-weight: 600; }}
  button.listening {{ background: linear-gradient(135deg, #EF4444, #DC2626); animation: pulse 1.2s infinite; }}
  @keyframes pulse {{ 0% {{ box-shadow: 0 0 0 0 rgba(239,68,68,0.5); }} 70% {{ box-shadow: 0 0 0 8px rgba(239,68,68,0); }} 100% {{ box-shadow: 0 0 0 0 rgba(239,68,68,0); }} }}
  select {{
    background: #131B33; color: #E2E8F0; border: 1px solid rgba(255,255,255,0.15);
    border-radius: 8px; padding: 5px 7px; font-size: 0.78rem;
  }}
  .status {{ font-size: 0.78rem; color: #94A3B8; margin-top: 7px; }}
  .heard {{ font-size: 0.88rem; color: #6EE7B7; font-weight: 600; margin-top: 5px; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="row">
    <button id="micBtn">{label}</button>
    <button id="stopBtn" class="stop">⏹ Stop</button>
    <select id="langSel">
      <option value="en-IN">🇮🇳 English (India)</option>
      <option value="hi-IN">🇮🇳 हिन्दी (Hindi)</option>
      <option value="en-US">🇺🇸 English (US)</option>
      <option value="hinglish">🇮🇳 Hinglish (Hindi accent, Latin script)</option>
    </select>
  </div>
  <div class="status" id="status">Click the green button, allow mic access, and speak clearly.</div>
  <div class="heard" id="heard"></div>
</div>
<script>
  const TARGET_SELECTOR = {sel};
  const BTN_TEXT = {lbl};
  const AUTO_SUBMIT = {'true' if auto_submit else 'false'};
  const micBtn = document.getElementById('micBtn');
  const stopBtn = document.getElementById('stopBtn');
  const langSel = document.getElementById('langSel');
  const statusEl = document.getElementById('status');
  const heardEl = document.getElementById('heard');
  let rec = null;
  let listening = false;
  let finalText = '';

  function writeToStreamlit(text) {{
    try {{
      const doc = window.parent.document;
      const inp = doc.querySelector(TARGET_SELECTOR);
      if (!inp) {{
        statusEl.textContent = 'Could not find the text box. Copy your text below.';
        heardEl.textContent = '📝 ' + text;
        return false;
      }}
      inp.focus();
      const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
      nativeSetter.call(inp, text);
      inp.dispatchEvent(new Event('input', {{ bubbles: true }}));
      inp.dispatchEvent(new Event('change', {{ bubbles: true }}));
      if (AUTO_SUBMIT) {{
        inp.blur();
        setTimeout(function() {{
          try {{
            const form = inp.closest('[data-testid="stForm"]') || inp.closest('form');
            const btn = form ? (form.querySelector('button[kind$="FormSubmit"]') || form.querySelector('button[type="submit"]')) : null;
            if (btn) btn.click();
          }} catch (e) {{}}
        }}, 350);
      }} else {{
        inp.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }}));
        inp.blur();
      }}
      return true;
    }} catch (e) {{
      statusEl.textContent = 'Browser blocked auto-fill — copy the text below into the box.';
      heardEl.textContent = '📝 ' + text;
      return false;
    }}
  }}

  micBtn.onclick = function() {{
    const win = window.parent || window;
    const SR = win.SpeechRecognition || win.webkitSpeechRecognition || window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {{
      statusEl.textContent = 'Voice typing is not supported in this browser. Please open this link in Chrome or Edge for mic support.';
      return;
    }}
    if (listening) return;
    try {{
      rec = new SR();
      let lang = langSel.value;
      if (lang === 'hinglish') {{ rec.lang = 'hi-IN'; }} else {{ rec.lang = lang; }}
      rec.interimResults = true;
      rec.continuous = false;
      finalText = '';
      listening = true;
      micBtn.classList.add('listening');
      micBtn.textContent = '🔴 Listening... speak now';
      statusEl.textContent = 'Listening... speak your words clearly, then pause.';
      heardEl.textContent = '';

      rec.onresult = function(e) {{
        let interim = '';
        for (let i = e.resultIndex; i < e.results.length; i++) {{
          const t = e.results[i][0].transcript;
          if (e.results[i].isFinal) finalText += t + ' ';
          else interim += t;
        }}
        heardEl.textContent = '🗣️ ' + (finalText + interim).trim();
      }};

      rec.onerror = function(e) {{
        listening = false;
        micBtn.classList.remove('listening');
        micBtn.textContent = BTN_TEXT;
        if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {{
          statusEl.textContent = 'Mic blocked! Click the 🔒 lock icon in the browser address bar -> Microphone -> Allow, then refresh.';
        }} else if (e.error === 'no-speech') {{
          statusEl.textContent = 'No speech heard. Try again and speak a little closer to the mic.';
        }} else if (e.error === 'network') {{
          statusEl.textContent = 'Browser speech service needs internet (or is blocked in embedded browser). Open in Chrome/Edge or type below.';
        }} else {{
          statusEl.textContent = 'Mic stopped (' + e.error + '). You can type in the box too.';
        }}
      }};

      rec.onend = function() {{
        const wasListening = listening;
        listening = false;
        micBtn.classList.remove('listening');
        micBtn.textContent = BTN_TEXT;
        const clean = finalText.trim();
        if (clean) {{
          const ok = writeToStreamlit(clean);
          if (ok) statusEl.textContent = '✅ Filled into the box above! (For doubts, it also sends automatically.)';
        }} else if (wasListening && statusEl.textContent.startsWith('Listening')) {{
          statusEl.textContent = 'Did not catch that clearly — please try speaking again or type below.';
        }}
      }};

      rec.start();
    }} catch (err) {{
      listening = false;
      micBtn.classList.remove('listening');
      micBtn.textContent = BTN_TEXT;
      statusEl.textContent = 'Could not start microphone: ' + err.message;
    }}
  }};

  stopBtn.onclick = function() {{
    if (rec && listening) {{ try {{ rec.stop(); }} catch(e) {{}} }}
  }};
</script>
</body>
</html>
"""
    components.html(html_code, height=118, scrolling=False)


def _get_sidebar_key(provider: str) -> str:
    return get_api_key(provider, st.session_state.get(f"api_key_{provider}"))


def _start_topic_explain(topic: str | None) -> None:
    if topic:
        st.session_state["tutor_topic"] = topic
    st.session_state["pending_explain"] = True


def _set_hero_key(k: str) -> None:
    st.session_state["hero_select_label"] = HEROES.get(k, HEROES["normal"])["label"]


def _pick_hero_dialog_cb(k: str) -> None:
    """Runs in callback phase (before widgets instantiate) so updating selectbox key is always safe."""
    _set_hero_key(k)
    st.session_state["_close_hero_picker"] = True


@st.dialog("🦸 Choose Your Character Teacher", width="large")
def _render_hero_picker_dialog() -> None:
    if st.session_state.pop("_close_hero_picker", False):
        st.rerun()  # Full app rerun closes the modal and refreshes sidebar + banner + tools

    cur_key = hero_key_from_label(st.session_state.get("hero_select_label", HEROES["normal"]["label"]))
    st.caption(
        "Pick a hero for their own **teaching style**, **voice tone**, **catchphrases** and **animated character**. "
        "Applies everywhere: Class Tutor, Doubts, Ask AI & Photo tools."
    )

    for row_start in range(0, len(HERO_ORDER), 2):
        cols = st.columns(2)
        for col, hk in zip(cols, HERO_ORDER[row_start:row_start + 2]):
            h = HEROES[hk]
            c = h["colors"]
            vc = h["voice"]
            with col:
                mood_cls = f"hm-{h['mood']}"
                card_html = (
                    f'<div style="background:linear-gradient(135deg,{c["bg1"]},{c["bg2"]});'
                    f'border:1px solid {c["c1"]}66;border-radius:16px;padding:12px 14px;display:flex;gap:12px;'
                    f'align-items:center;margin-bottom:4px;box-shadow:0 6px 18px rgba(0,0,0,0.28);">'
                    f'<div class="{mood_cls}" style="width:76px;height:78px;flex-shrink:0;'
                    f'border-radius:14px;background:radial-gradient(circle at 50% 45%, {c["glow"]}, transparent 75%);">'
                    f'{hero_svg(hk)}</div>'
                    f'<div style="min-width:0;">'
                    f'<div style="font-weight:800;font-size:1.08rem;color:#fff;">{h["emoji"]} {html.escape(h["name"])}</div>'
                    f'<div style="font-size:0.7rem;font-weight:700;color:{c["c1"]};margin-top:1px;">{html.escape(h["mood_label"])}</div>'
                    f'<div style="font-size:0.78rem;color:#CBD5E1;margin-top:2px;">{html.escape(h["title"])}</div>'
                    f'</div></div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)
                st.caption(h["style_desc"])
                st.caption(f"🎙️ Voice: pitch {vc['pitch']:.2f} • speed {vc['rate']:.2f}x")
                if hk == cur_key:
                    st.button("✅ Currently Teaching You", key=f"dlg_hero_cur_{hk}", disabled=True, use_container_width=True)
                else:
                    btn_lbl = "Choose Normal Teacher" if hk == "normal" else f"Choose {h['name']}"
                    st.button(
                        btn_lbl,
                        key=f"dlg_choose_{hk}",
                        type="primary",
                        use_container_width=True,
                        on_click=_pick_hero_dialog_cb,
                        args=(hk,),
                    )


def _use_neat_as_notes(text: str) -> None:
    st.session_state["notes_input"] = text
    st.session_state.pop("last_uploaded_content", None)
    st.session_state["neat_notes_applied_msg"] = True


def _clear_photo_tool(kind: str) -> None:
    if kind == "notes":
        st.session_state["pn_uploader_ver"] = st.session_state.get("pn_uploader_ver", 0) + 1
        st.session_state["photo_notes_cam_chk"] = False
        st.session_state["notes_ocr_edit"] = ""
        st.session_state["notes_ocr_job"] = None
        st.session_state.pop("neat_notes_md", None)
        st.session_state.pop("neat_notes_speech", None)
    else:
        st.session_state["pq_uploader_ver"] = st.session_state.get("pq_uploader_ver", 0) + 1
        st.session_state["photo_q_cam_chk"] = False
        st.session_state["photo_q_edit"] = ""
        st.session_state["photo_q_job"] = None
        st.session_state.pop("photo_q_solution", None)
        st.session_state.pop("photo_q_speech", None)


def _get_photo_input_bytes(upload_key: str, cam_chk_key: str, cam_key: str, label: str) -> tuple[bytes | None, str]:
    """Render gallery upload + optional camera toggle (camera only mounts when enabled)."""
    uploaded = st.file_uploader(label, type=["jpg", "jpeg", "png", "webp", "bmp"], key=upload_key)
    photo_bytes = uploaded.getvalue() if uploaded is not None else None
    use_cam = st.checkbox("📷 Or take a photo with your camera", key=cam_chk_key)
    if use_cam:
        cam = st.camera_input("Snap a clear, flat, well-lit photo", key=cam_key)
        if cam is not None:
            photo_bytes = cam.getvalue()
    return photo_bytes, (uploaded.name if uploaded is not None else "")


def _on_topic_mic() -> None:
    rec = st.session_state.get("topic_mic")
    if not rec:
        return
    data = rec.getvalue()
    if not data:
        return
    h = hashlib.md5(data).hexdigest()
    if h == st.session_state.get("last_topic_mic_hash"):
        return
    st.session_state["last_topic_mic_hash"] = h
    provider = st.session_state.get("provider_select", "gemini")
    api_key = _get_sidebar_key(provider)
    if not api_key:
        st.session_state["topic_mic_error"] = "Add your API key in the sidebar to transcribe voice."
        return
    try:
        text = transcribe_audio(data, mime_type=getattr(rec, "type", "audio/wav"), provider=provider, api_key=api_key)
        if text:
            st.session_state["tutor_topic"] = text
            st.session_state["topic_transcript_msg"] = text
            st.session_state.pop("topic_mic_error", None)
    except Exception as e:
        st.session_state["topic_mic_error"] = str(e)


def _on_doubt_mic() -> None:
    rec = st.session_state.get("doubt_mic")
    if not rec:
        return
    data = rec.getvalue()
    if not data:
        return
    h = hashlib.md5(data).hexdigest()
    if h == st.session_state.get("last_doubt_mic_hash"):
        return
    st.session_state["last_doubt_mic_hash"] = h
    provider = st.session_state.get("provider_select", "gemini")
    api_key = _get_sidebar_key(provider)
    if not api_key:
        st.session_state["doubt_error"] = "Add your API key in the sidebar to use voice doubts."
        return
    try:
        text = transcribe_audio(data, mime_type=getattr(rec, "type", "audio/wav"), provider=provider, api_key=api_key)
        if text:
            st.session_state.setdefault("doubt_history", []).append({"role": "user", "content": text})
            st.session_state["need_doubt_reply"] = True
            st.session_state.pop("doubt_error", None)
    except Exception as e:
        st.session_state["doubt_error"] = str(e)


# ---------------------------------------------------------------------------
# Sidebar — Settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ✦ Control Center")
    st.caption("AI works online — no API key or sign-up needed to start!")

    provider = st.selectbox(
        "AI Provider (over internet)",
        options=["free", "gemini", "groq", "openai"],
        format_func=lambda k: PROVIDER_LABELS[k],
        key="provider_select",
        help="Free Instant AI needs NO key or account. Gemini and Groq give higher daily limits with a free key.",
    )

    if provider == "free":
        st.success("✅ Ready right now — no key, no sign-up, no age check!")
        st.caption(
            "ℹ️ **Auto-pilot free AI:** the app automatically spaces and retries requests when the free server is busy — "
            "so please click **once** and allow ~20–90 seconds. Public free AI allows **~30 replies/day** on this server's shared network "
            "(resets ~5:30 AM IST). Need higher limits? Switch to **Groq** or **Google Gemini** above with a free key."
        )
        model = DEFAULT_MODELS["free"]
        st.caption("🧠 Model: Free Auto Model (cloud)")
        api_key = _get_sidebar_key(provider)
    else:
        placeholders = {"gemini": "AIza...", "groq": "gsk_...", "openai": "sk-..."}
        labels = {"gemini": "Google Gemini API key (FREE)", "groq": "Groq API key (FREE)", "openai": "OpenAI API key (paid)"}
        st.text_input(
            labels[provider],
            type="password",
            key=f"api_key_{provider}",
            placeholder=placeholders[provider],
        )
        api_key = _get_sidebar_key(provider)

        if provider == "gemini":
            st.markdown("[🔑 Get a FREE Gemini key here →](https://aistudio.google.com/apikey)")
            st.caption(
                "Google AI Studio requires **age 18+**. If you're under 18, ask a **parent or teacher** "
                "to create a free key from their Google account (with their permission) and share the key with you — "
                "or use **Groq** / **Free Instant AI** instead!"
            )
        elif provider == "groq":
            st.markdown("[🔑 Get your FREE Groq key here →](https://console.groq.com/keys)")
            st.caption("Sign in free → **Create API Key** → paste `gsk_...` above. (Groq terms also require 18+ — if under 18, use Free Instant AI above.)")
        else:
            st.caption("OpenAI API is paid and needs separate billing credits from ChatGPT Plus.")

        if api_key:
            st.success(f"🌐 Online AI ready ({PROVIDER_LABELS[provider]})")
        else:
            st.warning("Paste your free API key above — or switch AI Provider to **Free Instant AI** (no key)!")

        st.divider()
        model_options = list(MODEL_OPTIONS[provider]) + ["Custom model..."]
        model_choice = st.selectbox("AI model", model_options)
        if model_choice == "Custom model...":
            model = st.text_input("Custom model name", value=DEFAULT_MODELS[provider]).strip() or DEFAULT_MODELS[provider]
        else:
            model = parse_model_name(model_choice)

    if st.button("🧪 Test AI connection", use_container_width=True):
        if provider != "free" and not api_key:
            st.error("Paste your API key above first — or choose Free Instant AI.")
        else:
            with st.spinner(f"Testing {model} over the internet..."):
                try:
                    reply = test_connection(provider, api_key, model)
                    st.success(f"Success! {model} replied: {reply}")
                except Exception as e:
                    show_ai_error(str(e))

    st.divider()
    difficulty = st.selectbox("Difficulty level", ["Beginner", "Intermediate", "Exam prep"])
    num_questions = st.slider("Quiz questions", 3, 10, 5)
    num_cards = st.slider("Flashcards", 3, 12, 6)

    st.divider()
    st.markdown("### 🎓 Class Tutor & Voice")
    grade_options = [f"Class {i}" for i in range(1, 13)] + ["College / University", "Custom..."]
    grade_choice = st.selectbox(
        "Student class / grade",
        grade_options,
        index=7,
        key="grade_select",
    )
    if grade_choice == "Custom...":
        grade = st.text_input("Enter class / board (e.g. Class 10 CBSE)", value="Class 10").strip() or "Class 10"
    else:
        grade = grade_choice

    speech_rate = st.slider("Voice narration speed", 0.7, 1.4, 1.0, step=0.05, help="Controls speed of the free browser voice narration.")
    auto_voice = st.checkbox(
        "🔊 Auto-read AI answers aloud",
        value=True,
        key="auto_voice_toggle",
        help="When ON, the AI automatically speaks its answer out loud every time you ask a question or doubt.",
    )

    st.divider()
    st.markdown("### 🦸 Hero Teacher Mode")
    if st.button("🦸 Choose Character", key="btn_open_hero_picker_sidebar", use_container_width=True):
        _render_hero_picker_dialog()
    hero_choice_label = st.selectbox(
        "Choose who teaches you",
        [HEROES[k]["label"] for k in HERO_ORDER],
        key="hero_select_label",
        help="Each hero teaches in their own style, with their own voice tone, catchphrases, and animated character!",
    )
    hero_key = hero_key_from_label(hero_choice_label)
    cur_hero = get_hero(hero_key)
    st.markdown(hero_stage_card_html(hero_key), unsafe_allow_html=True)
    render_voice_preview(hero_key, rate=speech_rate, label=f"🎙️ Hear {cur_hero['name']}'s voice")
    st.caption("Applies to Class Tutor, Doubts, Ask AI & Photo tools. Choose **Normal Teacher** for classic style.")

    with st.expander("💡 How free voice & Hero voices work"):
        st.markdown(
            "Voice narration uses **your browser's built-in speech voices** — 100% free and unlimited!\n\n"
            "Each Hero changes **pitch, speed, volume, voice choice and personality words** together (Hulk = deep, loud, fast & angry; "
            "Thor = deep, slow, booming; Spider-Man = bright & energetic).\n\n"
            "*Honest note:* browsers cannot clone real movie actors' voices — Hero voices are stylized character tones. "
            "On mobile, tap **Speak** once if the browser blocks autoplay."
        )

    st.markdown(
        '<div class="dev-card">'
        '<div class="dev-avatar">MAH</div>'
        '<div>'
        '<div class="dev-name">Mohammed Ali Huda</div>'
        '<div class="dev-role">Creator &amp; Developer</div>'
        '<div class="dev-loc">📍 Bihar, India</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Hero banner
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="hero-wrap">'
    '<div class="hero-credit">Made by <span>Mohammed Ali Huda</span> • Bihar</div>'
    '<div class="hero-badge"><span class="hero-dot"></span> 100% Free • No API Key Needed</div>'
    '<div class="hero-title">Study smarter, not harder.</div>'
    '<p class="hero-sub">Learn with 6 Hero teachers, scan handwritten photos into neat notes, solve question photos '
    'step-by-step, and flip 3D flashcards — free online AI, no key or sign-up required.</p>'
    '</div>',
    unsafe_allow_html=True,
)

# Prominent Choose Character button + instant voice preview (works great on phones & desktop)
cc_cols = st.columns([3, 2])
with cc_cols[0]:
    if st.button(
        "🦸 Choose Character",
        key="btn_open_hero_picker_main",
        type="primary",
        use_container_width=True,
        help="Open the character gallery and pick your Hero teacher",
    ):
        _render_hero_picker_dialog()
with cc_cols[1]:
    render_voice_preview(hero_key, rate=speech_rate, label=f"🎙️ Hear {cur_hero['name']}")

# Quick Hero Switcher (no need to open the sidebar on phones)
st.caption("Quick-pick a teacher below, or tap **🦸 Choose Character** above to see their full profile & teaching style:")
hq_cols = st.columns(7)
for _col, _hk in zip(hq_cols, HERO_ORDER):
    _hh = HEROES[_hk]
    _lbl = f"{_hh['emoji']} {_hh['name']}" if _hk != "normal" else "🎓 Normal"
    with _col:
        st.button(
            _lbl,
            key=f"hero_quick_{_hk}",
            type="primary" if hero_key == _hk else "secondary",
            use_container_width=True,
            on_click=_set_hero_key,
            args=(_hk,),
        )
st.markdown(hero_stage_card_html(hero_key), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Input area
# ---------------------------------------------------------------------------
default_notes = """Photosynthesis is the process used by plants, algae, and some bacteria to convert light energy into chemical energy.
During photosynthesis, plants take in carbon dioxide from the air and water from the soil.
Using sunlight, they produce glucose (a sugar) and release oxygen as a byproduct.
This process mainly happens in the chloroplasts, which contain the green pigment chlorophyll.
Photosynthesis is important because it provides oxygen for living organisms and forms the base of most food chains."""

if "notes_input" not in st.session_state:
    st.session_state["notes_input"] = default_notes

st.markdown('<div class="sec-title">📄 Your study notes</div>', unsafe_allow_html=True)
with st.container(border=True, key="glass_notes"):
    uploaded = st.file_uploader("Upload a notes file (.txt / .md) — optional", type=["txt", "md"])
    if uploaded is not None:
        uploaded_text = uploaded.getvalue().decode("utf-8", errors="replace")
        if uploaded_text.strip() and uploaded_text.strip() != st.session_state.get("last_uploaded_content"):
            st.session_state["notes_input"] = uploaded_text
            st.session_state["last_uploaded_content"] = uploaded_text.strip()

    st.text_area(
        "Paste your notes below",
        height=170,
        placeholder="Paste your lecture notes, textbook chapter, or topic summary here...",
        label_visibility="collapsed",
        key="notes_input",
    )
    word_count = len(st.session_state.get("notes_input", "").split())
    st.caption(f"~{word_count} words • Provider: {PROVIDER_LABELS[provider]} • Model: {model}")

    col_a, col_b = st.columns([2, 1])
    with col_a:
        generate = st.button("✨ Generate study pack", type="primary", use_container_width=True)
    with col_b:
        clear = st.button("Clear", use_container_width=True)

if clear:
    st.session_state["notes_input"] = ""
    st.session_state.pop("last_uploaded_content", None)
    clear_study_state()
    st.rerun()

# --- Generate study pack ---
if generate:
    notes = st.session_state.get("notes_input", "")
    if not notes.strip():
        st.error("Please paste or upload some notes first.")
    elif len(notes.strip()) < 40:
        st.error("Please provide a bit more detail in your notes (at least a few sentences).")
    elif not api_key:
        st.error(f"Please paste your {PROVIDER_LABELS[provider]} API key in the sidebar first (it's free to get!).")
    else:
        spin_msg = (
            "Generating your study pack (auto-retrying if the free AI server is busy — please wait, do not double-click)..."
            if provider == "free"
            else f"Generating your study pack with {model}..."
        )
        with st.spinner(spin_msg):
            try:
                pack = generate_study_pack(
                    notes,
                    num_questions=num_questions,
                    num_cards=num_cards,
                    difficulty=difficulty,
                    api_key=api_key,
                    model=model,
                    provider=provider,
                    hero_key=hero_key,
                )
                clear_study_state()
                st.session_state["summary"] = pack
                st.success("Study pack ready! Check the tabs below.")
            except Exception as e:
                show_ai_error(str(e))

# ---------------------------------------------------------------------------
# Output tabs
# ---------------------------------------------------------------------------
summary = st.session_state.get("summary")
st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
tab_summary, tab_tutor, tab_quiz, tab_cards, tab_chat = st.tabs(
    ["📝 Summary", "🎓 Class Tutor", "❓ Quiz", "🃏 Flashcards", "💬 Ask AI"]
)

# --- Summary ---
with tab_summary:
    # Photo -> Perfect Neat Notes Studio
    with st.container(border=True, key="glass_photo_notes"):
        st.markdown("#### 📸 Handwritten Notes Photo → Perfect Neat Notes")
        st.markdown(
            '<div class="sec-sub">Upload or snap a photo of messy handwritten notes → read privately on your device → '
            'AI turns them into clean, well-organized notes <b>better than the original</b>.</div>',
            unsafe_allow_html=True,
        )
        pn_ver = st.session_state.get("pn_uploader_ver", 0)
        st.session_state.setdefault("notes_ocr_edit", "")
        p_col1, p_col2 = st.columns([1, 2])
        with p_col1:
            photo_bytes, photo_name = _get_photo_input_bytes(
                f"photo_notes_upload_{pn_ver}",
                "photo_notes_cam_chk",
                "photo_notes_cam",
                "📤 Upload handwritten notes photo",
            )
            if photo_bytes:
                st.image(photo_bytes, caption=photo_name or "Your photo", use_container_width=True)
            else:
                st.caption("💡 **Tips for best reading:** hold phone straight above the page, use bright light, avoid shadows, one page per photo.")

        with p_col2:
            if photo_bytes:
                ocr_status, ocr_text, ocr_job = get_photo_ocr_text(photo_bytes, slot="notes")
                if ocr_status == "reading":
                    st.info("📸 Reading your photo inside your browser... (watch the bar above — first use downloads the free reader)")
                elif ocr_status == "error":
                    st.warning(f"Automatic reading had trouble: {ocr_text}. You can still type the notes in the box below and click Make Neat Notes!")
                elif ocr_status == "done":
                    if st.session_state.get("notes_ocr_job") != ocr_job:
                        st.session_state["notes_ocr_job"] = ocr_job
                        st.session_state["notes_ocr_edit"] = ocr_text
                    if len(ocr_text.split()) < 3:
                        st.warning("Very few words were read from this photo. Try a sharper, brighter close-up — or type/fix the words below.")
                    else:
                        st.success("✅ Text extracted! Check the box below and fix any misread handwriting words if needed.")

            st.text_area(
                "📝 Extracted text (edit any misread words before AI runs)",
                key="notes_ocr_edit",
                height=185,
                placeholder="Text from your photo appears here automatically — or you can type rough notes directly here!",
            )

        n_btn1, n_btn2 = st.columns([3, 1])
        with n_btn1:
            make_neat_clicked = st.button(
                "✨ Make Perfect Neat Notes",
                type="primary",
                use_container_width=True,
                key="btn_make_neat",
            )
        with n_btn2:
            st.button(
                "🧹 Clear",
                use_container_width=True,
                key="btn_clear_photo_notes",
                on_click=_clear_photo_tool,
                args=("notes",),
            )

        if make_neat_clicked:
            rough_txt = st.session_state.get("notes_ocr_edit", "").strip()
            if not rough_txt:
                st.warning("Upload a photo first (or type your rough notes in the box above).")
            elif not api_key:
                st.error("Switch AI Provider to Free Instant AI in the sidebar (or paste your API key).")
            else:
                n_spin = (
                    "Creating your perfect neat notes (free AI auto-spaces & retries — click once and wait ~20–90s)..."
                    if provider == "free"
                    else "Creating neat, organized notes..."
                )
                with st.spinner(n_spin):
                    try:
                        neat_md = make_neat_notes(
                            rough_txt,
                            grade=grade,
                            api_key=api_key,
                            model=model,
                            provider=provider,
                            hero_key=hero_key,
                        )
                        st.session_state["neat_notes_md"] = neat_md
                        st.session_state["neat_notes_hero"] = hero_key
                        nsid = "neat_" + hashlib.md5(neat_md.encode()).hexdigest()[:14]
                        st.session_state["neat_notes_speech"] = (nsid, _clean_for_speech(neat_md), hero_key)
                    except Exception as e:
                        show_ai_error(str(e))

        if st.session_state.pop("neat_notes_applied_msg", False):
            st.success("✅ Neat notes copied into your **Your study notes** box at the top — scroll up and click **Generate study pack** to get Quiz & Flashcards from them!")

        n_md = st.session_state.get("neat_notes_md")
        if n_md:
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            n_hk = st.session_state.get("neat_notes_hero", hero_key)
            if st.session_state.get("neat_notes_speech"):
                _nsid, _nstxt, _ = st.session_state["neat_notes_speech"]
                render_hero_stage(
                    n_hk,
                    _nstxt,
                    caption=f"{get_hero(n_hk)['name']} turned rough notes into neat study notes!",
                    speech_id=_nsid,
                    auto_speak=auto_voice,
                    rate=speech_rate,
                    compact=True,
                )
            with st.container(border=True):
                st.markdown(n_md)
            n_dl1, n_dl2 = st.columns(2)
            with n_dl1:
                st.download_button(
                    "⬇️ Download neat notes (.md)",
                    data=n_md,
                    file_name="perfect_neat_notes.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with n_dl2:
                st.button(
                    "📥 Use as Study Notes (Quiz & Cards)",
                    on_click=_use_neat_as_notes,
                    args=(n_md,),
                    use_container_width=True,
                )

    st.divider()
    st.markdown("### 📝 Study Pack Summary")

    if not summary:
        render_empty("📝", "Your summary will appear here", "Paste or upload your notes above, then click Generate study pack.")
    else:
        if summary.get("overview"):
            st.markdown(
                f'<div class="overview-box"><span class="label-chip">Overview</span><br>{html.escape(summary["overview"])}</div>',
                unsafe_allow_html=True,
            )

        full_summary_speech = (
            summary.get("overview", "")
            + ". Key points: "
            + ". ".join(summary.get("key_points", []))
            + ". Important terms: "
            + ". ".join(f"{t['term']}: {t['definition']}" for t in summary.get("terms", []))
        )
        render_voice_player(
            full_summary_speech,
            "summary_voice",
            rate=speech_rate * cur_hero["voice"]["rate"],
            compact=True,
            label=f"🔊 Hear summary in {cur_hero['name']}'s voice",
            pitch=cur_hero["voice"]["pitch"],
            volume=cur_hero["voice"]["volume"],
        )

        if summary.get("key_points"):
            st.markdown('<div class="sec-title">✦ Key points</div>', unsafe_allow_html=True)
            items = "".join(
                f'<div class="kp-item"><span class="kp-num">{i}</span><span>{html.escape(p)}</span></div>'
                for i, p in enumerate(summary["key_points"], start=1)
            )
            st.markdown(f'<div class="kp-grid">{items}</div>', unsafe_allow_html=True)

        if summary.get("terms"):
            st.markdown('<div class="sec-title">🔑 Important terms</div>', unsafe_allow_html=True)
            terms_html = "".join(
                f'<div class="term-card"><div class="term-name">{html.escape(t["term"])}</div>'
                f'<div class="term-def">{html.escape(t["definition"])}</div></div>'
                for t in summary["terms"]
            )
            st.markdown(f'<div class="terms-grid">{terms_html}</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        md = "\n".join(
            [summary.get("overview", ""), "\n## Key points"]
            + [f"- {p}" for p in summary.get("key_points", [])]
            + ["\n## Important terms"]
            + [f"- **{t['term']}:** {t['definition']}" for t in summary.get("terms", [])]
        )
        st.download_button("⬇️ Download summary (.md)", data=md, file_name="study_summary.md", mime="text/markdown")

# --- Class Tutor ---
with tab_tutor:
    st.markdown('<div class="sec-title">🎓 Class-wise Explanation & Voice Tutor</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="sec-sub">Class: <b>{html.escape(grade)}</b> • Provider: {html.escape(PROVIDER_LABELS[provider])}. Type or speak a topic → class-level explanation → free voice narration → ask doubts by text or voice.</div>',
        unsafe_allow_html=True,
    )

    if not api_key:
        render_empty("🔑", "API key needed", f"Paste your free {PROVIDER_LABELS[provider]} key in the sidebar — or switch AI Provider to Free Instant AI (no key needed)!")

    with st.container(border=True, key="glass_tutor_input"):
        render_browser_mic("Photosynthesis, Quadratic", "topic_browser_mic", label="🎙️ Speak your topic (Free — no key needed)")
        st.text_input(
            "Topic you want explained",
            placeholder="e.g., Photosynthesis, Quadratic equations, Age problems, Gravity...",
            key="tutor_topic",
        )
        summary_terms = [t["term"] for t in (summary.get("terms", []) if summary else [])][:4]
        if summary_terms:
            st.caption("Quick pick from your notes:")
            cols = st.columns(len(summary_terms))
            for col, term in zip(cols, summary_terms):
                with col:
                    st.button(
                        f"📌 {term[:24]}",
                        key=f"chip_{hashlib.md5(term.encode()).hexdigest()[:8]}",
                        use_container_width=True,
                        on_click=_start_topic_explain,
                        args=(term,),
                    )
        st.button(
            "🎓 Explain this topic for my class",
            type="primary",
            use_container_width=True,
            on_click=_start_topic_explain,
            args=(None,),
        )

        if provider != "free":
            with st.expander("🎙️ Or record a voice clip (AI transcription via your key)"):
                st.audio_input("Record audio to transcribe with AI", key="topic_mic", on_change=_on_topic_mic)
                if st.session_state.get("topic_transcript_msg"):
                    st.caption(f"🎤 Heard: {st.session_state['topic_transcript_msg']}")
                if st.session_state.get("topic_mic_error"):
                    show_ai_error(st.session_state.pop("topic_mic_error"))

    if st.session_state.pop("pending_explain", False):
        topic_val = st.session_state.get("tutor_topic", "").strip()
        if not topic_val:
            st.warning("Please type or speak a topic first.")
        elif not api_key:
            st.error("Please paste your free API key in the sidebar first.")
        else:
            exp_spin = (
                f"Explaining '{topic_val}' for {grade} (auto-retrying if free AI is busy — please wait)..."
                if provider == "free"
                else f"Explaining '{topic_val}' for {grade}..."
            )
            with st.spinner(exp_spin):
                try:
                    pack_new = get_tutor_explanation(
                        topic=topic_val,
                        grade=grade,
                        notes=st.session_state.get("notes_input", ""),
                        api_key=api_key,
                        model=model,
                        provider=provider,
                        hero_key=hero_key,
                    )
                    st.session_state["tutor_pack"] = pack_new
                    st.session_state["doubt_history"] = []
                    st.session_state.pop("doubt_auto_speech", None)
                    st.session_state["need_doubt_reply"] = False
                    st.session_state.pop("doubt_error", None)
                    lesson_spoken = (
                        pack_new["explanation"]
                        + f". Now a quick question for you: {pack_new['check_question']}. Take your time, and tell me your answer or any doubt you have."
                    )
                    sid = "lesson_" + hashlib.md5((pack_new["title"] + pack_new["explanation"]).encode()).hexdigest()[:14]
                    st.session_state["tutor_auto_speech"] = (sid, lesson_spoken)
                except Exception as e:
                    show_ai_error(str(e))

    # Handle pending doubt reply before rendering history
    if st.session_state.get("need_doubt_reply"):
        st.session_state["need_doubt_reply"] = False
        d_hist = st.session_state.setdefault("doubt_history", [])
        last_q = d_hist[-1]["content"] if d_hist and d_hist[-1]["role"] == "user" else ""
        pack_for_doubt = st.session_state.get("tutor_pack")
        if last_q and pack_for_doubt:
            with st.spinner("Tutor is answering your doubt..." if provider != "free" else "Tutor is answering (auto-retrying if free AI is busy — please wait)..."):
                try:
                    reply = answer_doubt(
                        topic=pack_for_doubt["topic"],
                        grade=pack_for_doubt["grade"],
                        notes=st.session_state.get("notes_input", ""),
                        question=last_q,
                        history=d_hist[:-1],
                        api_key=api_key,
                        model=model,
                        provider=provider,
                        hero_key=hero_key,
                    )
                    d_hist.append({"role": "assistant", "content": reply})
                    st.session_state.pop("doubt_error", None)
                    dsid = "doubt_" + hashlib.md5((str(len(d_hist)) + reply).encode()).hexdigest()[:14]
                    st.session_state["doubt_auto_speech"] = (dsid, reply)
                except Exception as e:
                    st.session_state["doubt_error"] = str(e)

    pack = st.session_state.get("tutor_pack")
    if not pack:
        render_empty("🎓", f"Ready for your lesson with {cur_hero['name']}", f"Class is set to {grade}. Type or speak any topic above to get a lesson taught by {cur_hero['name']}.")
    else:
        pack_hk = pack.get("hero_key", hero_key)
        pack_hero = get_hero(pack_hk)
        with st.container(border=True, key="glass_tutor_lesson"):
            st.markdown(f'<span class="tutor-grade-tag">{pack_hero["emoji"]} {html.escape(pack_hero["name"])} teaching style • 🎓 {html.escape(pack["grade"])}</span>', unsafe_allow_html=True)
            st.markdown(f"### {html.escape(pack['title'])}")
            st.markdown(pack["explanation"])
            if pack.get("key_takeaways"):
                st.markdown('<div class="sec-title" style="font-size:1.1rem; margin-top:12px;">✦ Quick recap</div>', unsafe_allow_html=True)
                items = "".join(
                    f'<div class="kp-item"><span class="kp-num">✓</span><span>{html.escape(t)}</span></div>'
                    for t in pack["key_takeaways"]
                )
                st.markdown(f'<div class="kp-grid">{items}</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        with st.container(border=True, key="glass_tutor_voice"):
            spoken_lesson = _clean_for_speech(
                pack["explanation"]
                + f". Now a quick question for you: {pack['check_question']}. Take your time, and tell me your answer or any doubt you have."
            )
            lsid = "lesson_" + hashlib.md5((pack["title"] + pack["explanation"]).encode()).hexdigest()[:14]
            render_hero_stage(
                pack_hk,
                spoken_lesson,
                caption=f"{pack_hero['name']}: {pack['title']}",
                speech_id=lsid,
                auto_speak=auto_voice,
                rate=speech_rate,
            )

        with st.container(border=True, key="glass_tutor_doubts"):
            st.markdown("#### 🙋 Check & clear your doubts")
            st.markdown(
                f'<div class="check-question-box">'
                f'<div class="check-question-label">❓ Question for you before we finish</div>'
                f'<div class="check-question-text">{html.escape(pack.get("check_question") or "Do you have any doubts about this topic?")}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.caption("Answer this question to test yourself — or ask any doubt you have. Type below or use your microphone!")

            d_hist = st.session_state.setdefault("doubt_history", [])
            for idx, msg in enumerate(d_hist):
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
                    if msg["role"] == "assistant":
                        render_voice_player(
                            msg["content"],
                            f"doubt_voice_{idx}",
                            rate=speech_rate,
                            compact=True,
                            pitch=cur_hero["voice"]["pitch"],
                            volume=cur_hero["voice"]["volume"],
                        )

            if st.session_state.get("doubt_error"):
                show_ai_error(st.session_state.pop("doubt_error"))

            if st.session_state.get("doubt_auto_speech"):
                _dsid, _dtxt = st.session_state["doubt_auto_speech"]
                render_hero_stage(
                    hero_key,
                    _clean_for_speech(_dtxt),
                    caption=f"{cur_hero['name']} is answering your doubt!",
                    speech_id=_dsid,
                    auto_speak=auto_voice,
                    rate=speech_rate,
                    compact=True,
                )

            render_browser_mic("Why does it happen?", "doubt_browser_mic", label="🎙️ Speak your doubt (Free — no key needed)", auto_submit=True)

            with st.form(key="doubt_form", clear_on_submit=True):
                d_cols = st.columns([4, 1])
                with d_cols[0]:
                    typed = st.text_input(
                        "Your answer or doubt",
                        placeholder="e.g., Why does it happen? / I think the answer is...",
                        label_visibility="collapsed",
                    )
                with d_cols[1]:
                    sent = st.form_submit_button("Send", type="primary", use_container_width=True)
                if sent and typed.strip():
                    st.session_state.setdefault("doubt_history", []).append({"role": "user", "content": typed.strip()})
                    st.session_state["need_doubt_reply"] = True
                    st.rerun()

            if provider != "free":
                with st.expander("🎙️ Or record a voice clip (AI transcription via your key)"):
                    st.audio_input("Record your doubt audio", key="doubt_mic", on_change=_on_doubt_mic)

# --- Quiz ---
with tab_quiz:
    quiz = summary.get("quiz", []) if summary else []
    if not quiz:
        render_empty("❓", "No quiz yet", "Generate your study pack to get a custom AI quiz.")
    else:
        answered = 0
        correct = 0
        for i, q in enumerate(quiz):
            choice = st.session_state.get(f"quiz_{i}")
            if choice is not None:
                answered += 1
                if choice == q.get("answer"):
                    correct += 1

        st.markdown(
            f'<div style="margin-bottom:14px"><span class="score-pill">🏆 Score: {correct} / {len(quiz)} '
            f'({answered} answered)</span></div>',
            unsafe_allow_html=True,
        )
        if answered > 0:
            st.progress(correct / max(1, len(quiz)))
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

        for i, q in enumerate(quiz):
            with st.container(border=True, key=f"glass_quiz_{i}"):
                st.markdown(
                    f'<span class="q-badge">QUESTION {i + 1} OF {len(quiz)}</span>'
                    f'<div class="q-text">{html.escape(q["question"])}</div>',
                    unsafe_allow_html=True,
                )
                choice = st.radio(
                    "Options",
                    options=q["options"],
                    key=f"quiz_{i}",
                    index=None,
                    label_visibility="collapsed",
                )
                if choice is not None:
                    if choice == q.get("answer"):
                        st.success("✓ Correct! Nice work.")
                    else:
                        st.error(f"✗ Correct answer: {q.get('answer')}")
                    if q.get("explanation"):
                        st.caption(f"💡 {q['explanation']}")

# --- Flashcards ---
with tab_cards:
    cards = summary.get("flashcards", []) if summary else []
    if not cards:
        render_empty("🃏", "No flashcards yet", "Generate your study pack to unlock 3D flip flashcards.")
    else:
        st.markdown('<div class="sec-sub">Click any card to flip it in 3D — click again to flip back.</div>', unsafe_allow_html=True)
        grid_items = []
        for i, card in enumerate(cards):
            front = html.escape(card["front"])
            back = html.escape(card["back"])
            grid_items.append(
                f'<div class="fc-wrap">'
                f'<input type="checkbox" class="fc-cb" id="fc_{i}">'
                f'<label for="fc_{i}" class="fc-card">'
                f'<div class="fc-inner">'
                f'<div class="fc-face fc-front">'
                f'<div class="fc-tag">✦ Term / Question {i + 1}</div>'
                f'<div class="fc-body">{front}</div>'
                f'<div class="fc-hint">Click to reveal answer →</div>'
                f'</div>'
                f'<div class="fc-face fc-back">'
                f'<div class="fc-tag">✓ Answer</div>'
                f'<div class="fc-body">{back}</div>'
                f'<div class="fc-hint">← Click to flip back</div>'
                f'</div>'
                f'</div>'
                f'</label>'
                f'</div>'
            )
        st.markdown(f'<div class="fc-grid">{"".join(grid_items)}</div>', unsafe_allow_html=True)

# --- Ask AI ---
with tab_chat:
    st.markdown(f'<div class="sec-title">💬 Ask AI — with {html.escape(cur_hero["name"])}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="sec-sub">Upload a question photo for a step-by-step {html.escape(cur_hero["name"])} solution — or chat by text/voice about any topic.</div>',
        unsafe_allow_html=True,
    )

    # Photo -> Solve Question in Hero Style
    with st.container(border=True, key="glass_photo_solver"):
        st.markdown("#### 📸 Question / Exercise Photo → Step-by-Step Hero Solution")
        st.markdown(
            f'<div class="sec-sub">Snap any math, science, grammar, or exam question → read on your device → '
            f'<b>{html.escape(cur_hero["name"])}</b> solves it step-by-step in their own style and voice!</div>',
            unsafe_allow_html=True,
        )
        pq_ver = st.session_state.get("pq_uploader_ver", 0)
        st.session_state.setdefault("photo_q_edit", "")
        q_col1, q_col2 = st.columns([1, 2])
        with q_col1:
            q_photo_bytes, q_photo_name = _get_photo_input_bytes(
                f"photo_q_upload_{pq_ver}",
                "photo_q_cam_chk",
                "photo_q_cam",
                "📤 Upload question / exercise photo",
            )
            if q_photo_bytes:
                st.image(q_photo_bytes, caption=q_photo_name or "Your question", use_container_width=True)
            else:
                st.caption("📐 Works for math equations, word problems, science numericals, English questions, and more.")

        with q_col2:
            if q_photo_bytes:
                q_status, q_ocr_text, q_job = get_photo_ocr_text(q_photo_bytes, slot="question")
                if q_status == "reading":
                    st.info("📸 Reading your question photo on your device... (watch progress above)")
                elif q_status == "error":
                    st.warning(f"Automatic reading had trouble: {q_ocr_text}. Please type the question below and click Solve!")
                elif q_status == "done":
                    if st.session_state.get("photo_q_job") != q_job:
                        st.session_state["photo_q_job"] = q_job
                        st.session_state["photo_q_edit"] = q_ocr_text
                    if len(q_ocr_text.strip()) < 2:
                        st.warning("Couldn't read clear characters — try a sharper, well-lit close-up or type the question below.")
                    else:
                        st.success("✅ Question read! Check symbols/numbers below and fix any slip before solving.")

            st.text_area(
                "📝 Question text (check numbers & symbols here)",
                key="photo_q_edit",
                height=150,
                placeholder="Question from your photo appears here — or type/paste any question directly...",
            )

        q_btn1, q_btn2 = st.columns([3, 1])
        with q_btn1:
            solve_photo_clicked = st.button(
                f"{cur_hero['emoji']} Solve with {cur_hero['name']}",
                type="primary",
                use_container_width=True,
                key="btn_solve_photo",
            )
        with q_btn2:
            st.button(
                "🧹 Clear",
                use_container_width=True,
                key="btn_clear_photo_q",
                on_click=_clear_photo_tool,
                args=("question",),
            )

        if solve_photo_clicked:
            q_txt = st.session_state.get("photo_q_edit", "").strip()
            if not q_txt:
                st.warning("Upload a question photo (or type the question above) first.")
            elif not api_key:
                st.error("Switch AI Provider to Free Instant AI in the sidebar (or paste your API key).")
            else:
                s_spin = (
                    f"{cur_hero['name']} is working out the solution (free AI auto-spaces & retries — click once and wait ~20–90s)..."
                    if provider == "free"
                    else f"{cur_hero['name']} is solving step by step..."
                )
                with st.spinner(s_spin):
                    try:
                        sol_md = solve_question_text(
                            q_txt,
                            grade=grade,
                            api_key=api_key,
                            model=model,
                            provider=provider,
                            hero_key=hero_key,
                        )
                        st.session_state["photo_q_solution"] = sol_md
                        st.session_state["photo_q_hero"] = hero_key
                        psid = "psol_" + hashlib.md5(sol_md.encode()).hexdigest()[:14]
                        st.session_state["photo_q_speech"] = (psid, _clean_for_speech(sol_md), hero_key)
                    except Exception as e:
                        show_ai_error(str(e))

        sol_md = st.session_state.get("photo_q_solution")
        if sol_md:
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            sol_hk = st.session_state.get("photo_q_hero", hero_key)
            sol_hero = get_hero(sol_hk)
            if st.session_state.get("photo_q_speech"):
                _psid, _pstxt, _ = st.session_state["photo_q_speech"]
                render_hero_stage(
                    sol_hk,
                    _pstxt,
                    caption=f"{sol_hero['name']} solved it! Click Speak to hear the full step-by-step explanation.",
                    speech_id=_psid,
                    auto_speak=auto_voice,
                    rate=speech_rate,
                )
            with st.container(border=True):
                st.markdown(sol_md)
            st.download_button(
                "⬇️ Download solution (.md)",
                data=sol_md,
                file_name="hero_solution.md",
                mime="text/markdown",
            )

    st.divider()
    st.markdown(f"#### 💬 Chat with {html.escape(cur_hero['name'])}")
    if not api_key:
        render_empty("🔑", "API key needed", "Add your API key in the sidebar to chat with your AI tutor.")
    else:
        history = st.session_state.setdefault("chat_history", [])
        for idx, msg in enumerate(history):
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg["role"] == "assistant":
                    render_voice_player(
                        msg["content"],
                        f"chat_voice_{idx}",
                        rate=speech_rate,
                        compact=True,
                        pitch=cur_hero["voice"]["pitch"],
                        volume=cur_hero["voice"]["volume"],
                    )

        if st.session_state.get("chat_auto_speech"):
            _csid, _ctxt, *_ = st.session_state["chat_auto_speech"]
            render_hero_stage(
                hero_key,
                _clean_for_speech(_ctxt),
                caption=f"{cur_hero['name']} is speaking!",
                speech_id=_csid,
                auto_speak=auto_voice,
                rate=speech_rate,
                compact=True,
            )

        question = st.chat_input(f"Ask {cur_hero['name']} any study question...")
        if question:
            notes = st.session_state.get("notes_input", "")
            history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                think_lbl = f"{cur_hero['name']} is thinking... " + (cur_hero["thinking"][0] if cur_hero["thinking"] else "")
                with st.spinner(think_lbl if provider != "free" else think_lbl + " (free AI ~20–90s, click once)"):
                    try:
                        answer = ask_question(
                            notes,
                            question,
                            history[:-1],
                            api_key=api_key,
                            model=model,
                            provider=provider,
                            hero_key=hero_key,
                        )
                        st.markdown(answer)
                        history.append({"role": "assistant", "content": answer})
                        csid = "chat_" + hashlib.md5((str(len(history)) + answer).encode()).hexdigest()[:14]
                        st.session_state["chat_auto_speech"] = (csid, answer, hero_key)
                        st.rerun()
                    except Exception as e:
                        show_ai_error(str(e))
                        history.pop()

# Footer credit
st.markdown(
    '<div class="footer-credit">'
    'Designed &amp; Developed with ❤️ by <strong>Mohammed Ali Huda</strong> • Bihar, India<br>'
    '<div class="footer-sub">AI Study Buddy © 2026 • Free Instant AI • Gemini • Groq • OpenAI • Free Browser Voice</div>'
    '</div>',
    unsafe_allow_html=True,
)
