"""Send the phone notification through your Telegram bot."""
import datetime as dt
import html

import requests

from . import config

ICON = {"politics": "🏛", "policy": "📜", "economy": "📊", "markets": "📈",
        "deals": "🤝", "world": "🌏", "other": "📰"}


def _api(method, **payload):
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/{method}"
    r = requests.post(url, json=payload, timeout=20)
    if r.status_code != 200:
        print(f"  Telegram {method} failed: {r.status_code} {r.text[:200]}")
    return r


def quiet_now() -> bool:
    ist = dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)
    return config.QUIET_START_HOUR <= ist.hour < config.QUIET_END_HOUR


def print_chat_ids():
    """Setup helper: shows the chat id of whoever messaged the bot."""
    r = _api("getUpdates")
    ids = {u["message"]["chat"]["id"] for u in r.json().get("result", []) if "message" in u}
    if ids:
        print(f"  >>> Your TELEGRAM_CHAT_ID is: {', '.join(map(str, ids))}")
    else:
        print("  >>> No messages found. Send any message to your bot in Telegram, then run again.")


def _short(text, n=180):
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1].rsplit(" ", 1)[0] + "…"


def send_story(story, silent=False):
    e = html.escape
    p = story.get("perspectives") or {}
    cat = story.get("category", "other")
    lines = [
        f"{ICON.get(cat, '📰')} <b>{e(cat.upper())}</b> · importance {story.get('importance')}/10",
        f"<b>{e(story.get('headline', ''))}</b>",
        "",
        e(story.get("summary", "")),
        "",
    ]
    for lean, label in (("right", "◆ Right-leaning"), ("centre", "● Centre"), ("left", "◇ Left-leaning")):
        framing = (p.get(lean) or {}).get("framing")
        if framing:
            lines.append(f"<b>{label}:</b> {e(_short(framing))}")
    if story.get("for_you"):
        lines += ["", f"💡 <b>For you:</b> {e(_short(story['for_you'].get('money', ''), 200))}"]
    buttons = [[{"text": "Open full analysis →", "url": f"{config.SITE_URL}#{story['id']}"}]]
    return _api("sendMessage", chat_id=config.TELEGRAM_CHAT_ID, text="\n".join(lines),
                parse_mode="HTML", disable_web_page_preview=True,
                disable_notification=silent or quiet_now(),
                reply_markup={"inline_keyboard": buttons})


def send_text(text, silent=False):
    return _api("sendMessage", chat_id=config.TELEGRAM_CHAT_ID, text=text,
                parse_mode="HTML", disable_notification=silent)
