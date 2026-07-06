import html
import os
import random

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

from prompts import boyfriend_prompt
from utils import (
    detect_mood,
    clean_text,
    typing_status,
    get_avatar_url,
    render_avatar_html,
    get_sticker,
    get_mood_label,
    get_relationship_status,
    text_to_speech,
    autoplay_audio_html,
    transcribe_audio,
)

# ----------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found in .env file")
    st.stop()

client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

BF_NAME = "Ethan"
BF_SEED = "Ethan-Love"

st.set_page_config(page_title=f"{BF_NAME} — AI Boyfriend", page_icon="❤️", layout="wide")

# ----------------------------------------------------------------------
# Theme — embedded directly (no external file path to break)
# ----------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

.stApp {
    background: radial-gradient(circle at 15% 0%, #1b2a52 0%, #0f1730 45%, #0a0f22 100%);
}
[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"] {
    background: #0f1730;
    border-right: 1px solid rgba(255,255,255,0.06);
}
section[data-testid="stSidebar"] * { color: #e8ecf7 !important; }

/* ---------- Profile card (left panel) ---------- */
.profile-card {
    background: linear-gradient(160deg, #182449 0%, #101a38 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 22px;
    text-align: center;
    box-shadow: 0 10px 30px rgba(0,0,0,0.35);
}
.avatar-frame {
    width: 100%;
    max-width: 220px;
    aspect-ratio: 1 / 1;
    margin: 0 auto 14px auto;
    border-radius: 18px;
    overflow: hidden;
    border: 2px solid rgba(255,255,255,0.12);
    box-shadow: 0 0 0 4px rgba(90,130,255,0.12), 0 8px 24px rgba(0,0,0,0.4);
    animation: breathe 3.4s ease-in-out infinite;
}
.avatar-frame img, .avatar-frame video {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}
@keyframes breathe {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.02); }
}
.profile-name {
    color: #fff;
    font-size: 22px;
    font-weight: 700;
    margin: 4px 0 2px 0;
}
.profile-meta {
    color: #9fb1e0;
    font-size: 13px;
    margin-bottom: 12px;
}
.status-chip {
    display: inline-block;
    background: rgba(90,130,255,0.15);
    color: #a9c1ff;
    border: 1px solid rgba(90,130,255,0.3);
    border-radius: 999px;
    padding: 5px 14px;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 14px;
}
.xp-track {
    width: 100%;
    height: 8px;
    background: rgba(255,255,255,0.08);
    border-radius: 999px;
    overflow: hidden;
    margin: 6px 0 4px 0;
}
.xp-fill {
    height: 100%;
    background: linear-gradient(90deg, #ff8fc0, #7b8cff);
    border-radius: 999px;
    transition: width 0.4s ease;
}
.xp-label { color: #7f8fc4; font-size: 11px; }
.online-row {
    display: flex; align-items: center; justify-content: center;
    gap: 6px; margin-top: 12px; color: #8fe3ab; font-size: 12px; font-weight: 600;
}
.online-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #4ade80; box-shadow: 0 0 8px #4ade80;
    animation: pulseDot 1.6s ease-in-out infinite;
}
@keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.4); opacity: 0.55; }
}

/* ---------- Chat panel (right) ---------- */
.chat-panel {
    background: linear-gradient(160deg, #141d3d 0%, #0d1530 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 18px 18px 8px 18px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.35);
}
.chat-scroll {
    height: 480px;
    overflow-y: auto;
    padding: 6px 8px 6px 4px;
    display: flex;
    flex-direction: column;
    gap: 10px;
}
.chat-scroll::-webkit-scrollbar { width: 6px; }
.chat-scroll::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 6px; }

.msg-row { display: flex; align-items: flex-end; gap: 8px; animation: fadeSlideIn 0.35s ease; }
.msg-row.user { justify-content: flex-end; }
.msg-row.bot { justify-content: flex-start; }

.msg-avatar {
    width: 30px; height: 30px; border-radius: 50%;
    object-fit: cover; flex-shrink: 0;
    border: 1px solid rgba(255,255,255,0.15);
}

.bubble {
    max-width: 72%;
    padding: 10px 14px;
    border-radius: 16px;
    font-size: 14.5px;
    line-height: 1.45;
    word-wrap: break-word;
}
.bubble.bot {
    background: #23305c;
    color: #eef1fb;
    border-bottom-left-radius: 4px;
}
.bubble.user {
    background: linear-gradient(135deg, #ff8fc0, #ff6fa5);
    color: #2a0e1c;
    font-weight: 500;
    border-bottom-right-radius: 4px;
}
.sticker-badge {
    font-size: 15px;
    margin-left: 4px;
    animation: popIn 0.4s cubic-bezier(.34,1.56,.64,1);
}
@keyframes popIn {
    0% { transform: scale(0) rotate(-20deg); opacity: 0; }
    60% { transform: scale(1.2); opacity: 1; }
    100% { transform: scale(1) rotate(0); }
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ---------- Typing indicator ---------- */
.typing-row { display: flex; align-items: center; gap: 5px; padding: 4px 4px 4px 38px; }
.typing-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #8fa2e0; animation: bounceDot 1.2s infinite ease-in-out;
}
.typing-dot:nth-child(2) { animation-delay: 0.15s; }
.typing-dot:nth-child(3) { animation-delay: 0.3s; }
@keyframes bounceDot {
    0%, 80%, 100% { transform: translateY(0); opacity: 0.5; }
    40% { transform: translateY(-6px); opacity: 1; }
}

/* ---------- Quick reply buttons ---------- */
div[data-testid="stButton"] button {
    background: rgba(90,130,255,0.1) !important;
    border: 1px solid rgba(90,130,255,0.3) !important;
    color: #cdd8ff !important;
    border-radius: 12px !important;
    font-size: 13px !important;
    width: 100%;
}
div[data-testid="stButton"] button:hover {
    background: rgba(90,130,255,0.22) !important;
    border-color: rgba(90,130,255,0.5) !important;
}

[data-testid="stChatInput"] textarea { border-radius: 16px !important; }
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

# ----------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_mood" not in st.session_state:
    st.session_state.current_mood = "neutral"
if "relationship" not in st.session_state:
    st.session_state.relationship = "Boyfriend"
if "pending_input" not in st.session_state:
    st.session_state.pending_input = None

# ----------------------------------------------------------------------
# Sidebar controls
# ----------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    voice_replies = st.toggle("🔊 Voice replies", value=False,
                               help="Ethan speaks his replies out loud")
    st.session_state.relationship = st.selectbox(
        "💞 Relationship status",
        ["Boyfriend", "Best Friend", "Crush", "Fiancé"],
        index=["Boyfriend", "Best Friend", "Crush", "Fiancé"].index(st.session_state.relationship),
    )
    st.markdown("---")
    if st.button("🗑️ Clear conversation"):
        st.session_state.messages = []
        st.session_state.current_mood = "neutral"
        st.rerun()
    st.markdown("---")
    st.caption("Avatar expressions powered by the open-source "
               "[DiceBear](https://www.dicebear.com/) avatar library.")

# ----------------------------------------------------------------------
# Layout: profile card (left) + chat (right)
# ----------------------------------------------------------------------
left_col, right_col = st.columns([1, 2.2], gap="large")

def render_profile_html(avatar_state: str = "idle") -> str:
    user_msg_count = sum(1 for m in st.session_state.messages if m["role"] == "user")
    rel = get_relationship_status(user_msg_count)
    avatar_tag = render_avatar_html(st.session_state.current_mood, state=avatar_state)
    return f"""
        <div class="profile-card">
            <div class="avatar-frame">{avatar_tag}</div>
            <p class="profile-name">{BF_NAME}</p>
            <p class="profile-meta">LVL {rel['level']} · {st.session_state.relationship}</p>
            <span class="status-chip">{get_mood_label(st.session_state.current_mood)}</span>
            <div class="xp-track"><div class="xp-fill" style="width:{rel['xp_percent']}%;"></div></div>
            <p class="xp-label">{rel['xp_into_level']}/{rel['xp_needed']} XP to level {rel['level'] + 1}</p>
            <div class="online-row"><span class="online-dot"></span> online now</div>
        </div>
        """

with left_col:
    profile_placeholder = st.empty()
    profile_placeholder.markdown(render_profile_html(), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**💬 Conversation starters**")
    starters = [
        "Hey, how's your day going? 💕",
        "I need comfort, I'm feeling down 🥺",
        "I've got exciting news!",
        "Tell me something sweet 😉",
    ]
    for starter in starters:
        if st.button(starter, key=f"starter_{starter}"):
            st.session_state.pending_input = starter

# ----------------------------------------------------------------------
# Chat panel
# ----------------------------------------------------------------------
with right_col:
    chat_container = st.container()

    def render_messages(extra_typing: bool = False):
        rows = []
        for m in st.session_state.messages:
            safe_text = html.escape(m["content"]).replace("\n", "<br>")
            if m["role"] == "user":
                rows.append(
                    f'<div class="msg-row user"><div class="bubble user">{safe_text}</div></div>'
                )
            else:
                mood = m.get("mood", "neutral")
                sticker = get_sticker(mood)
                bot_avatar = get_avatar_url(mood, seed=BF_SEED)
                rows.append(
                    f'<div class="msg-row bot">'
                    f'<img class="msg-avatar" src="{bot_avatar}">'
                    f'<div class="bubble bot">{safe_text} <span class="sticker-badge">{sticker}</span></div>'
                    f'</div>'
                )
        if extra_typing:
            rows.append(
                '<div class="typing-row">'
                '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>'
                '</div>'
            )
        html_block = (
            '<div class="chat-panel"><div class="chat-scroll" id="chat-scroll">'
            + "".join(rows)
            + '</div></div>'
            '<script>'
            'var el = window.parent.document.getElementById("chat-scroll");'
            'if (el) { el.scrollTop = el.scrollHeight; }'
            '</script>'
        )
        return html_block

    with chat_container:
        chat_placeholder = st.empty()
        chat_placeholder.markdown(render_messages(), unsafe_allow_html=True)

    # ------------------------------------------------------------------
    # Input row — text + mic
    # ------------------------------------------------------------------
    mic_col, _ = st.columns([1, 5])
    with mic_col:
        voice_note = st.audio_input("🎤", label_visibility="collapsed")

    typed_input = st.chat_input("Talk to your boyfriend...")

# ----------------------------------------------------------------------
# Resolve this turn's input: typed > quick-reply > voice note
# ----------------------------------------------------------------------
user_input = typed_input

if not user_input and st.session_state.pending_input:
    user_input = st.session_state.pending_input
    st.session_state.pending_input = None

if not user_input and voice_note is not None:
    voice_bytes = voice_note.read()
    voice_fingerprint = hash(voice_bytes)
    # st.audio_input keeps its last recording across reruns — only transcribe
    # it once, otherwise every unrelated rerun (e.g. toggling a setting)
    # would re-send the same voice note as a new message.
    if voice_fingerprint != st.session_state.get("last_voice_fingerprint"):
        st.session_state.last_voice_fingerprint = voice_fingerprint
        try:
            with st.spinner("Listening to your voice..."):
                user_input = transcribe_audio(client, voice_bytes)
        except Exception as e:
            st.error(f"❌ Couldn't understand the voice note: {e}")

# ----------------------------------------------------------------------
# Handle a new turn
# ----------------------------------------------------------------------
if user_input:
    user_input = clean_text(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    mood = detect_mood(user_input)
    st.session_state.current_mood = mood

    with right_col:
        chat_placeholder.markdown(render_messages(extra_typing=True), unsafe_allow_html=True)
    with left_col:
        profile_placeholder.markdown(render_profile_html(avatar_state="talking"), unsafe_allow_html=True)

    system_prompt = boyfriend_prompt + (
        f"\nYour current relationship with the user is: {st.session_state.relationship}. "
        "Reflect that dynamic naturally in how you speak to them."
    )
    mood_hints = {
        "sad": "\nThe user seems sad. Be gentle, comforting, affectionate and supportive.",
        "anxious": "\nThe user seems anxious. Be calm, reassuring and grounding.",
        "angry": "\nThe user seems frustrated or upset. Stay calm, validate their feelings, and de-escalate with warmth.",
        "happy": "\nThe user seems happy. Be playful, cheerful and loving.",
        "romantic": "\nThe user is being romantic/affectionate. Match their warmth tenderly and genuinely.",
        "flirty": "\nThe user is being flirty and playful. Respond with light, charming banter.",
        "neutral": "\nBe caring, emotionally attentive and natural.",
    }
    system_prompt += mood_hints.get(mood, mood_hints["neutral"])

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend({"role": m["role"], "content": m["content"]} for m in st.session_state.messages)

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.9,
            max_tokens=300,
        )
        reply = response.choices[0].message.content
        st.session_state.messages.append({"role": "assistant", "content": reply, "mood": mood})

        with right_col:
            chat_placeholder.markdown(render_messages(), unsafe_allow_html=True)
        with left_col:
            profile_placeholder.markdown(render_profile_html(avatar_state="reacting"), unsafe_allow_html=True)

        if voice_replies:
            audio_bytes = text_to_speech(reply)
            if audio_bytes:
                with right_col:
                    st.markdown(autoplay_audio_html(audio_bytes), unsafe_allow_html=True)
                    with st.expander("🔊 Tap to play if it didn't start automatically"):
                        st.audio(audio_bytes, format="audio/mp3")
            else:
                with right_col:
                    st.caption("⚠️ Voice reply unavailable right now (check your internet connection).")

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")