"""Turn a cluster of articles into the briefing: summary, perspectives, what it means for you."""
import hashlib
import time

from .llm import ask_json

SYSTEM = """You are a careful, even-handed news analyst writing for a first-year Indian
business student (BBA-MBA) who wants to understand Indian politics, economics and finance,
and who is aiming for a career in investment banking / private equity. Assume they are a
beginner: explain any jargon in plain words.

Rules:
- Work ONLY from the articles given (headlines + short summaries). Do not add facts from memory.
  If something important is unclear from the text, say so.
- A fact counts as "agreed" only if outlets from different leanings report it. Claims reported
  by only one side go in "unverified".
- Describe how each side FRAMES the story (emphasis, tone, what they highlight or leave out).
  Represent each side fairly, in the way its own readers would recognise. Give no verdict of your own.
- If a leaning has no articles in the batch, write exactly "No coverage from these outlets yet."
- Never give buy/sell calls or personal investment advice; give general, educational implications.
- Reply with ONE JSON object and nothing else."""

SCHEMA = """{
  "is_major": true,                // would a well-informed Indian reader need to know this today?
  "importance": 1-10,              // 9-10 = national headline; 7-8 = significant; <=6 = routine
  "category": "politics" | "economy" | "markets" | "deals" | "policy" | "world" | "other",
  "headline": "neutral one-line headline",
  "summary": "2-3 plain sentences: what happened",
  "key_points": ["3-5 short bullets of the facts"],
  "agreed": ["facts reported across leanings"],
  "perspectives": {
    "right":  {"framing": "1-2 sentences", "emphasis": ["what they highlight"]},
    "centre": {"framing": "...", "emphasis": ["..."]},
    "left":   {"framing": "...", "emphasis": ["..."]}
  },
  "disputed": ["what the sides actually disagree about"],
  "unverified": ["claims only one side is reporting"],
  "primary_source": "the official document to check (bill, court order, RBI circular, PIB release, filing) or null",
  "why_it_matters": "2-3 sentences",
  "concept": {"term": "one key idea in this story", "explain": "explain it from zero in 3-4 sentences with a simple example"},
  "for_you": null OR {                       // fill ONLY for economy / markets / deals / policy stories
    "money": "what (if anything) this changes for an ordinary student's savings, SIPs, FDs, prices, loans",
    "career": "how an investment banker or PE investor would look at this: deal size, valuation, sector, who gains",
    "talking_point": "one sharp line they could use in an interview or networking chat"
  },
  "watch_next": "what to look out for next"
}"""


def _format_articles(cluster):
    lines = []
    for lean in ("right", "centre", "left", "official"):
        for a in cluster["articles"]:
            if a["lean"] == lean:
                s = f" — {a['summary']}" if a["summary"] else ""
                lines.append(f"[{lean.upper()}] {a['source']}: {a['title']}{s}")
    return "\n".join(lines)


def story_id(cluster) -> str:
    seed = " ".join(cluster["core"]) + str(cluster["articles"][-1]["ts"])
    return hashlib.sha1(seed.encode()).hexdigest()[:10]


def analyse(cluster):
    user = (f"Articles about one developing story ({cluster['outlets']} outlets):\n\n"
            f"{_format_articles(cluster)}\n\nReturn JSON in exactly this shape:\n{SCHEMA}")
    data, provider = ask_json(SYSTEM, user)
    data["id"] = story_id(cluster)
    data["created"] = int(time.time())
    data["provider"] = provider
    data["core"] = cluster["core"]
    data["outlets"] = cluster["outlets"]
    data["sources"] = [dict(source=a["source"], lean=a["lean"], title=a["title"], link=a["link"])
                       for a in cluster["articles"]]
    try:
        data["importance"] = int(data.get("importance", 0))
    except (TypeError, ValueError):
        data["importance"] = 0
    return data
