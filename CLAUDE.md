# CLAUDE.md — News Radar

Personal news-alert system for Jai (a student, new to coding: explain simply). Already deployed on GitHub (repo ghdhhghv/news-radar, public). GitHub Actions (`.github/workflows/radar.yml`) runs `python -m radar.main` → fetch feeds (`radar/fetch.py`, outlets in `radar/sources.py`) → group headlines (`radar/cluster.py`, no AI) → analyse with a free AI chain Gemini → GitHub Models → Groq (`radar/llm.py`, prompt in `radar/analyze.py`) → Telegram alert (`radar/notify.py`) → briefing page `docs/index.html` reading `docs/data/stories.json` (GitHub Pages from /docs).

Rules:
- Keep total cost ₹0. Repo stays public. No paid services.
- Never print, log or commit secrets. Secrets live only in GitHub → Settings → Secrets.
- Settings to tune are in `radar/config.py`.
- Before pushing a change: `python -m radar.main --dry-run`, then `git pull --rebase` (the bot commits every run) and `git push`.
- Don't change the architecture unless Jai asks.
