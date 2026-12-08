"""App ki saari settings ek jagah. .env backend/ folder mein rakhna."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # backend/.env automatically dhoondh leta hai

# backend/ folder ka path (CWD pe depend nahi karta)
BASE_DIR = Path(__file__).resolve().parent.parent


# ── Gemini / LangChain ───────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

# Model ka naam sirf .env se aata hai (code mein hardcode nahi), jaise: gemini-3.5-flash-lite
LC_MODEL = os.getenv("LC_MODEL", "").strip()

LLM_TIMEOUT_SECONDS = 60
LLM_MAX_RETRIES = 2  # 429/5xx pe SDK itni dafa khud retry karta hai

# ── Files ────────────────────────────────────────────────────────────────────
UPLOAD_DIR = str(BASE_DIR / "uploads")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".xlsx", ".xls", ".csv"}

# ── CORS ─────────────────────────────────────────────────────────────────────
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
    if o.strip()
]
