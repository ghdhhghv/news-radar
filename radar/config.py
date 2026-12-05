"""All the knobs in one place. Change these to tune how chatty the radar is."""
import os

# How far back to look for articles on each run (hours).
LOOKBACK_HOURS = 6

# A story counts as "major" only if at least this many DIFFERENT outlets
# are covering it. Raise it for fewer, bigger alerts; lower it for more.
MIN_OUTLETS = 3

# Safety cap so frequent runs never exhaust the free AI allowance.
MAX_AI_CALLS_PER_DAY = 80

# At least one article in the cluster must be newer than this (hours),
# so you aren't pinged about something that broke this morning.
FRESH_HOURS = 3

# The AI rates importance 1-10. Only stories at or above this ping your phone.
# Everything analysed still appears on your briefing page.
NOTIFY_MIN_IMPORTANCE = 7

# Maximum stories analysed per run (keeps well inside free AI limits).
MAX_STORIES_PER_RUN = 4

# Quiet hours in IST: alerts still arrive, but silently (no sound/vibration).
QUIET_START_HOUR = 0   # midnight
QUIET_END_HOUR = 7     # 7 am

# How many stories the briefing page keeps.
MAX_STORIES_ON_PAGE = 300

# ---- secrets / environment (set in GitHub -> Settings -> Secrets) ----
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


def _site_url():
    if os.getenv("SITE_URL"):
        return os.getenv("SITE_URL").rstrip("/") + "/"
    owner, _, repo = os.getenv("GITHUB_REPOSITORY", "you/news-radar").partition("/")
    return f"https://{owner.lower()}.github.io/{repo}/"


SITE_URL = _site_url()

# Model names change over time; override them with repository variables if one stops working.
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-flash-latest"
GROQ_MODEL = os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b"
GH_MODEL = os.getenv("GH_MODEL") or "openai/gpt-4.1-mini"
