"""One run of the radar: fetch -> group -> pick big new stories -> analyse -> notify -> save."""
import json
import pathlib
import sys
import time

from . import config, notify
from .analyze import analyse
from .cluster import candidates, cluster, same_story
from .fetch import fetch_all

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "state" / "state.json"
STORIES = ROOT / "docs" / "data" / "stories.json"


def load(path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1))


def dry_run():
    """Local test: fetch + group only. No AI, no Telegram, nothing saved."""
    print("DRY RUN - fetching feeds…")
    articles = fetch_all()
    print(f"\n{len(articles)} recent articles")
    clusters = sorted(cluster(articles), key=lambda c: -c["outlets"])
    print(f"\nBiggest story groups (alert needs {config.MIN_OUTLETS}+ outlets):")
    for c in clusters[:12]:
        print(f"  {c['outlets']:>2} outlets  {'/'.join(c['leans']):<26} {c['articles'][0]['title'][:80]}")
    print(f"\n{len(candidates(clusters))} would be sent to the AI right now.")


def main():
    if "--dry-run" in sys.argv:
        return dry_run()
    if config.TELEGRAM_BOT_TOKEN and not config.TELEGRAM_CHAT_ID:
        print("TELEGRAM_CHAT_ID not set yet - looking it up:")
        notify.print_chat_ids()
        return

    state = load(STATE, {"initialised": False, "seen": []})
    stories = load(STORIES, [])
    now = time.time()
    state["seen"] = [s for s in state["seen"] if now - s["ts"] < 48 * 3600]
    first_run = not state.get("initialised")

    print("Fetching feeds…")
    articles = fetch_all()
    print(f"{len(articles)} recent articles")

    cands = candidates(cluster(articles))
    print(f"{len(cands)} stories covered by {config.MIN_OUTLETS}+ outlets")

    new = []
    for c in cands:
        if any(same_story(c["core"], s["core"]) for s in state["seen"]):
            continue
        new.append(c)
        if len(new) >= (2 if first_run else config.MAX_STORIES_PER_RUN):
            break
    print(f"{len(new)} new to analyse")

    today = time.strftime("%Y-%m-%d", time.gmtime(now + 19800))  # IST date
    if state.get("ai_day") != today:
        state["ai_day"], state["ai_calls"] = today, 0

    sent = 0
    for c in new:
        if state["ai_calls"] >= config.MAX_AI_CALLS_PER_DAY:
            print("  Daily AI limit reached - skipping until tomorrow.")
            break
        state["ai_calls"] += 1
        # remember it even if the AI fails, so we don't retry the same story every 15 minutes
        state["seen"].append({"core": c["core"], "ts": int(now)})
        try:
            story = analyse(c)
        except Exception as e:
            print(f"  ! analysis failed: {e}")
            continue
        print(f"  [{story['importance']}/10 via {story['provider']}] {story.get('headline')}")
        stories.insert(0, story)
        if config.TELEGRAM_CHAT_ID and story.get("is_major") and story["importance"] >= config.NOTIFY_MIN_IMPORTANCE:
            notify.send_story(story, silent=first_run)
            sent += 1

    if first_run and config.TELEGRAM_CHAT_ID:
        notify.send_text("✅ <b>News Radar is live.</b> I'll ping you when a major story breaks.\n"
                         f"Briefing page: {config.SITE_URL}", silent=False)
    state["initialised"] = True

    save(STATE, state)
    save(STORIES, stories[: config.MAX_STORIES_ON_PAGE])
    print(f"Done. {sent} notification(s) sent.")


if __name__ == "__main__":
    sys.exit(main())
