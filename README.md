# News Radar

Personal news alerts for Indian politics, economy and finance. When a major story breaks, a Telegram bot pings your phone. Tap **Open full analysis** to see the briefing page: summary, what every side agrees on, how right-leaning, centre and left-leaning outlets frame it, what's disputed, the primary source to check, and (for money stories) what it means for you and how a banker would read it.

**Cost: ₹0.** Free tiers only: GitHub Actions, GitHub Pages, Telegram, GitHub Models (plus optional free Gemini/Groq keys).

## How it works
Every 5–15 minutes GitHub runs `python -m radar.main`:
1. Reads recent articles from ~28 Indian outlets plus PIB, RBI and SEBI (`radar/sources.py`).
2. Groups headlines about the same story. A story qualifies when 3+ different outlets cover it.
3. A free AI model writes the analysis and rates importance 1–10.
4. Stories rated 7+ ping your phone. Everything goes on the briefing page (`docs/`).

## Secrets (Settings → Secrets and variables → Actions)
- `TELEGRAM_BOT_TOKEN` — from @BotFather (required)
- `TELEGRAM_CHAT_ID` — your chat with the bot (required)
- `GEMINI_API_KEY` — optional, free at aistudio.google.com, better writing
- `GROQ_API_KEY` — optional, free backup at console.groq.com

## Tuning (`radar/config.py`)
| Setting | Default | Effect |
|---|---|---|
| `MIN_OUTLETS` | 3 | Outlets needed before a story is considered. Raise for fewer alerts. |
| `NOTIFY_MIN_IMPORTANCE` | 7 | Score needed to ping you. 8 = only the biggest stories. |
| `QUIET_START_HOUR` / `QUIET_END_HOUR` | 0 / 7 | Alerts in these hours (IST) arrive silently. |

Outlets and their left/centre/right labels live in `radar/sources.py`. The labels are a rough starting point; change any you disagree with.

## Troubleshooting
- **No alerts:** open the latest run under Actions and read the log. "All AI providers failed" usually means a model name changed: set a repository *variable* `GH_MODEL` or `GEMINI_MODEL` to a current model.
- **Button says "still being published":** the page takes a minute to update. Refresh.
- **Test locally:** `pip install -r requirements.txt` then `python -m radar.main --dry-run` (fetch + group only; no AI, no Telegram).

The analysis is AI-written from headlines and short summaries. Treat it as a map and open the linked sources before relying on details.
