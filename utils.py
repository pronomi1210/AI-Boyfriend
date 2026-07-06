import base64
import io
import os
import random
import re
from urllib.parse import urlencode

from textblob import TextBlob

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False


# ----------------------------------------------------------------------
# Mood detection
# ----------------------------------------------------------------------
_MOOD_KEYWORDS = {
    "romantic": [
        r"\bmiss you\b", r"\blove you\b", r"\bi love\b", r"\bcuddle\b",
        r"\bkiss\b", r"\bhug\b", r"\bcrush\b", r"\bromantic\b",
    ],
    "sad": [
        r"\bsad\b", r"\bcry(ing)?\b", r"\blonely\b", r"\bhurt\b",
        r"\bdepress", r"\bmiserable\b", r"\bheartbroken\b",
    ],
    "anxious": [
        r"\banxious\b", r"\bnervous\b", r"\bworried\b", r"\bscared\b",
        r"\bstressed\b", r"\boverwhelmed\b",
    ],
    "angry": [
        r"\bangry\b", r"\bmad\b", r"\bfurious\b", r"\bannoyed\b",
        r"\bhate\b", r"\bfrustrat",
    ],
    "happy": [
        r"\bhappy\b", r"\bexcited\b", r"\byay\b", r"\bawesome\b",
        r"\bamazing\b", r"\bgreat news\b", r"\bproud\b",
    ],
    "flirty": [
        r"\bcute\b", r"\bhandsome\b", r"\bsexy\b", r"\bflirt", r"\bwink\b",
    ],
}


def detect_mood(text: str) -> str:
    """Return a fine-grained mood label used for prompt tuning,
    the avatar's facial expression and the reaction sticker."""
    lowered = text.lower()

    for mood, patterns in _MOOD_KEYWORDS.items():
        if any(re.search(p, lowered) for p in patterns):
            return mood

    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.3:
        return "happy"
    if polarity < -0.3:
        return "sad"
    return "neutral"


def clean_text(text: str) -> str:
    return text.strip()


def typing_status() -> str:
    return random.choice(["typing...", "thinking of you...", "..."])


# ----------------------------------------------------------------------
# Expressive avatar (DiceBear — open-source, MIT licensed avatar library)
# ----------------------------------------------------------------------
_DICEBEAR_BASE = "https://api.dicebear.com/9.x/avataaars/svg"

_MOOD_FACE = {
    "happy":    {"mouth": "smile",    "eyes": "happy",    "eyebrows": "raisedExcited"},
    "romantic": {"mouth": "smile",    "eyes": "hearts",   "eyebrows": "raisedExcited"},
    "flirty":   {"mouth": "twinkle",  "eyes": "wink",     "eyebrows": "raisedExcitedNatural"},
    "sad":      {"mouth": "sad",      "eyes": "cry",      "eyebrows": "sadConcerned"},
    "anxious":  {"mouth": "grimace",  "eyes": "eyeRoll",  "eyebrows": "sadConcerned"},
    "angry":    {"mouth": "serious",  "eyes": "squint",   "eyebrows": "angryNatural"},
    "neutral":  {"mouth": "default",  "eyes": "default",  "eyebrows": "default"},
}

MOOD_STICKERS = {
    "happy": "😄",
    "romantic": "🥰",
    "flirty": "😉",
    "sad": "🤗",
    "anxious": "💛",
    "angry": "😅",
    "neutral": "❤️",
}

MOOD_LABELS = {
    "happy": "Cheerful",
    "romantic": "Loving",
    "flirty": "Flirty",
    "sad": "Comforting",
    "anxious": "Reassuring",
    "angry": "Calm & Steady",
    "neutral": "Chatty",
}


def get_avatar_url(mood: str = "neutral", seed: str = "Ethan", size: int = 280) -> str:
    """Build a DiceBear avataaars URL whose expression matches `mood`.
    Background uses a slate-blue gradient to match the app theme.
    Kept as a fallback / for the small chat-bubble avatars."""
    face = _MOOD_FACE.get(mood, _MOOD_FACE["neutral"])
    params = {
        "seed": seed,
        "mouth": face["mouth"],
        "eyes": face["eyes"],
        "eyebrows": face["eyebrows"],
        "backgroundColor": "2b3a67,3f5c8a",
        "backgroundType": "gradientLinear",
        "size": size,
    }
    return f"{_DICEBEAR_BASE}?{urlencode(params)}"


# ----------------------------------------------------------------------
# Custom avatar — static portrait + optional video clips per state
# ----------------------------------------------------------------------
# Drop your files here (create the folders if they don't exist):
#   assets/images/ethan_idle.png   <- the portrait you uploaded (already used as fallback)
#   assets/videos/idle.mp4         <- subtle idle loop (blinking / breathing)
#   assets/videos/talking.mp4      <- plays while he's "typing" a reply
#   assets/videos/wink.mp4         <- plays on flirty / happy moods
#   assets/videos/tilt.mp4         <- plays on sad / anxious moods (head tilt, listening)
#
# Any clip you don't have yet is simply skipped and it falls back to the
# static image, so you can add them one at a time.

AVATAR_IMAGE = "assets/images/ethan_idle.png"

AVATAR_VIDEOS = {
    "idle": "assets/videos/idle.mp4",
    "talking": "assets/videos/talking.mp4",
    "wink": "assets/videos/wink.mp4",
    "tilt": "assets/videos/tilt.mp4",
}

# Which video "gesture" plays for each detected mood (falls back to "idle")
_MOOD_TO_GESTURE = {
    "happy": "wink",
    "romantic": "wink",
    "flirty": "wink",
    "sad": "tilt",
    "anxious": "tilt",
    "angry": "tilt",
    "neutral": "idle",
}


def get_avatar_media(mood: str = "neutral", state: str = "idle") -> dict:
    """Decide what to render for the big profile-card avatar.

    state: "idle" (resting), "talking" (bot is generating a reply),
           or "reacting" (just replied — plays the mood gesture clip).
    Returns {"type": "video", "src": ...} or {"type": "image", "src": ...}.
    Falls back to the static portrait if the relevant video file
    doesn't exist on disk yet.
    """
    if state == "talking":
        gesture = "talking"
    elif state == "reacting":
        gesture = _MOOD_TO_GESTURE.get(mood, "idle")
    else:
        gesture = "idle"

    video_path = AVATAR_VIDEOS.get(gesture)
    if video_path and os.path.exists(video_path):
        return {"type": "video", "src": video_path}
    return {"type": "image", "src": AVATAR_IMAGE if os.path.exists(AVATAR_IMAGE) else get_avatar_url(mood)}


def render_avatar_html(mood: str = "neutral", state: str = "idle", css_class: str = "") -> str:
    """Return an <img> or <video> tag for the avatar-frame div.
    Video is muted + autoplay + loop so browsers allow it without a click,
    and playsinline keeps it from going fullscreen on mobile."""
    media = get_avatar_media(mood, state)
    if media["type"] == "video":
        b64 = base64.b64encode(open(media["src"], "rb").read()).decode()
        return (
            f'<video class="{css_class}" autoplay loop muted playsinline>'
            f'<source src="data:video/mp4;base64,{b64}" type="video/mp4">'
            f"</video>"
        )
    return f'<img class="{css_class}" src="{media["src"]}" alt="avatar">'


def get_sticker(mood: str) -> str:
    return MOOD_STICKERS.get(mood, "❤️")


def get_mood_label(mood: str) -> str:
    return MOOD_LABELS.get(mood, "Chatty")


# ----------------------------------------------------------------------
# Relationship / level system (lightweight gamification, no database)
# ----------------------------------------------------------------------
_LEVEL_LABELS = [
    (0, "New Spark"),
    (3, "Getting Close"),
    (8, "Chatty"),
    (15, "Close"),
    (25, "Devoted"),
    (40, "Soulmates"),
]

MESSAGES_PER_LEVEL = 6


def get_relationship_status(user_message_count: int) -> dict:
    """Derive a simple level/XP/label from how many messages the user has sent.
    Purely cosmetic — no persistence required."""
    level = 1 + user_message_count // MESSAGES_PER_LEVEL
    xp_into_level = user_message_count % MESSAGES_PER_LEVEL
    xp_percent = int((xp_into_level / MESSAGES_PER_LEVEL) * 100)

    label = _LEVEL_LABELS[0][1]
    for threshold, name in _LEVEL_LABELS:
        if user_message_count >= threshold:
            label = name

    return {
        "level": level,
        "xp_percent": xp_percent,
        "xp_into_level": xp_into_level,
        "xp_needed": MESSAGES_PER_LEVEL,
        "label": label,
    }


# ----------------------------------------------------------------------
# Voice output (Text to Speech)
# ----------------------------------------------------------------------
def text_to_speech(text: str):
    """Convert `text` to MP3 bytes using gTTS. Returns None on failure."""
    if not GTTS_AVAILABLE or not text.strip():
        return None
    try:
        buf = io.BytesIO()
        gTTS(text=text, lang="en").write_to_fp(buf)
        buf.seek(0)
        data = buf.read()
        return data if data else None
    except Exception:
        return None


def autoplay_audio_html(audio_bytes: bytes) -> str:
    """Return a hidden <audio autoplay> tag embedding the given mp3 bytes.
    Browsers may block autoplay without prior user interaction with the page —
    the app also renders a visible player as a guaranteed fallback."""
    b64 = base64.b64encode(audio_bytes).decode()
    return f"""
    <audio autoplay="true" style="display:none">
        <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
    </audio>
    """


# ----------------------------------------------------------------------
# Voice input (Speech to Text) — Groq's hosted Whisper endpoint, reusing
# the same OpenAI-compatible client already configured in app.py.
# ----------------------------------------------------------------------
def transcribe_audio(client, audio_bytes: bytes, filename: str = "voice.wav") -> str:
    """Transcribe recorded microphone audio to text via Groq Whisper."""
    if not audio_bytes:
        raise ValueError("No audio was recorded.")

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename
    transcript = client.audio.transcriptions.create(
        model="whisper-large-v3",
        file=audio_file,
    )
    text = (transcript.text or "").strip()
    if not text:
        raise ValueError("Couldn't make out any words in that recording.")
    return text