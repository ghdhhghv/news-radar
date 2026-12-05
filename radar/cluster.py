"""
Group articles that are about the same story.

No AI here (keeps it free and fast): two headlines are treated as the same
story when they share enough meaningful words. A story becomes a
"candidate" when many different outlets are covering it at once.
"""
import re
import time
from collections import Counter

from .config import FRESH_HOURS, MIN_OUTLETS

STOP = set("""
a an the and or but if of on in to for with by from at as is are was were be been being it its
this that these those into over under after before amid about against between during without within
up down out off than then so not no new says said say tells told report reports reported latest live
updates update news today day week year years will would can could may might should must has have had
do does did more most less over all any some what which who whom whose why how when where here there
india indian indias govt government also just still yet one two three first second last top big
amidst while via per vs here's let get gets got make makes made take takes took watch video photos
""".split())

WORD = re.compile(r"[a-z0-9][a-z0-9.%-]*")


def tokens(text: str) -> set:
    out = set()
    for w in WORD.findall(text.lower().replace("’", "'").replace("'s", "")):
        w = w.strip(".-")
        if len(w) < 3 or w in STOP:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.add(w)
    return out


def _similar(a, b) -> bool:
    shared_title = a["_tt"] & b["_tt"]
    if len(shared_title) >= 2:
        overlap = len(shared_title) / max(1, min(len(a["_tt"]), len(b["_tt"])))
        if overlap >= 0.4:
            return True
    shared_all = a["_ta"] & b["_ta"]
    union = a["_ta"] | b["_ta"]
    return len(shared_all) >= 4 and len(shared_all) / max(1, len(union)) >= 0.22


def cluster(articles):
    for a in articles:
        a["_tt"] = tokens(a["title"])
        a["_ta"] = a["_tt"] | tokens(a["summary"])

    parent = list(range(len(articles)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(articles)):
        for j in range(i + 1, len(articles)):
            if articles[i]["source"] == articles[j]["source"]:
                continue
            if _similar(articles[i], articles[j]):
                parent[find(i)] = find(j)

    groups = {}
    for i, a in enumerate(articles):
        groups.setdefault(find(i), []).append(a)

    clusters = []
    for members in groups.values():
        # one article per outlet (the newest) keeps the picture balanced
        by_source = {}
        for a in sorted(members, key=lambda x: x["ts"]):
            by_source[a["source"]] = a
        members = list(by_source.values())
        counts = Counter(t for a in members for t in a["_tt"])
        core = {t for t, c in counts.items() if c >= max(2, len(members) * 0.3)}
        clusters.append(dict(
            articles=sorted(members, key=lambda x: -x["ts"]),
            outlets=len(members),
            leans=sorted({a["lean"] for a in members}),
            newest=max(a["ts"] for a in members),
            core=sorted(core or counts.keys()),
        ))
    return clusters


def candidates(clusters):
    now = time.time()
    out = [c for c in clusters
           if c["outlets"] >= MIN_OUTLETS and now - c["newest"] <= FRESH_HOURS * 3600]
    return sorted(out, key=lambda c: (-c["outlets"], -c["newest"]))


def same_story(core_a, core_b) -> bool:
    a, b = set(core_a), set(core_b)
    if not a or not b:
        return False
    shared = a & b
    return len(shared) >= 2 and len(shared) / min(len(a), len(b)) >= 0.5
