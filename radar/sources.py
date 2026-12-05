"""
Which outlets the radar reads, and how each one is labelled.

lean  = "left" | "centre" | "right" | "official"
beat  = "politics" | "business" | "both"

The lean labels are a rough STARTING POINT, broadly in line with how
independent media-bias raters and common perception place these outlets.
Indian media doesn't sit neatly on a left-right line, so edit them freely.

feeds = the outlet's own RSS feeds. If they fail or return nothing, the
radar falls back to a Google News search restricted to "site", so a dead
feed URL never breaks anything.
"""

SOURCES = [
    # ---------- Left-of-centre ----------
    dict(name="The Wire", lean="left", beat="both", site="thewire.in",
         feeds=["https://thewire.in/rss"]),
    dict(name="Scroll", lean="left", beat="both", site="scroll.in",
         feeds=["https://feeds.feedburner.com/ScrollinArticles.rss"]),
    dict(name="The Quint", lean="left", beat="both", site="thequint.com",
         feeds=["https://www.thequint.com/stories.rss"]),
    dict(name="Newslaundry", lean="left", beat="politics", site="newslaundry.com",
         feeds=["https://www.newslaundry.com/feed"]),
    dict(name="The Hindu", lean="left", beat="both", site="thehindu.com",
         feeds=["https://www.thehindu.com/news/national/feeder/default.rss",
                "https://www.thehindu.com/business/feeder/default.rss"]),
    dict(name="National Herald", lean="left", beat="politics", site="nationalheraldindia.com",
         feeds=[]),

    # ---------- Centre ----------
    dict(name="Indian Express", lean="centre", beat="both", site="indianexpress.com",
         feeds=["https://indianexpress.com/section/india/feed/",
                "https://indianexpress.com/section/business/feed/"]),
    dict(name="Hindustan Times", lean="centre", beat="both", site="hindustantimes.com",
         feeds=["https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml"]),
    dict(name="ThePrint", lean="centre", beat="both", site="theprint.in",
         feeds=["https://theprint.in/feed/"]),
    dict(name="Times of India", lean="centre", beat="both", site="timesofindia.indiatimes.com",
         feeds=["https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms"]),
    dict(name="NDTV", lean="centre", beat="both", site="ndtv.com",
         feeds=["https://feeds.feedburner.com/ndtvnews-india-news"]),
    dict(name="India Today", lean="centre", beat="both", site="indiatoday.in",
         feeds=["https://www.indiatoday.in/rss/1206578"]),

    # ---------- Right-of-centre ----------
    dict(name="Swarajya", lean="right", beat="both", site="swarajyamag.com",
         feeds=["https://swarajyamag.com/feed"]),
    dict(name="OpIndia", lean="right", beat="politics", site="opindia.com",
         feeds=["https://www.opindia.com/feed/"]),
    dict(name="Organiser", lean="right", beat="politics", site="organiser.org",
         feeds=["https://organiser.org/feed/"]),
    dict(name="Firstpost", lean="right", beat="both", site="firstpost.com",
         feeds=["https://www.firstpost.com/commonfeeds/v1/mfp/rss/india.xml"]),
    dict(name="Republic", lean="right", beat="politics", site="republicworld.com",
         feeds=[]),
    dict(name="Zee News", lean="right", beat="politics", site="zeenews.india.com",
         feeds=["https://zeenews.india.com/rss/india-national-news.xml"]),

    # ---------- Business & markets (treated as centre for perspective) ----------
    dict(name="Mint", lean="centre", beat="business", site="livemint.com",
         feeds=["https://www.livemint.com/rss/news",
                "https://www.livemint.com/rss/markets"]),
    dict(name="Economic Times", lean="centre", beat="business", site="economictimes.indiatimes.com",
         feeds=["https://economictimes.indiatimes.com/rssfeedstopstories.cms",
                "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"]),
    dict(name="Business Standard", lean="centre", beat="business", site="business-standard.com",
         feeds=["https://www.business-standard.com/rss/home_page_top_stories.rss"]),
    dict(name="Moneycontrol", lean="centre", beat="business", site="moneycontrol.com",
         feeds=["https://www.moneycontrol.com/rss/latestnews.xml"]),
    dict(name="Financial Express", lean="centre", beat="business", site="financialexpress.com",
         feeds=["https://www.financialexpress.com/feed/"]),
    dict(name="BusinessLine", lean="centre", beat="business", site="thehindubusinessline.com",
         feeds=["https://www.thehindubusinessline.com/feeder/default.rss"]),

    # ---------- Official / primary sources ----------
    dict(name="PIB", lean="official", beat="both", site="pib.gov.in", feeds=[]),
    dict(name="RBI", lean="official", beat="business", site="rbi.org.in",
         feeds=["https://www.rbi.org.in/pressreleases_rss.xml"]),
    dict(name="SEBI", lean="official", beat="business", site="sebi.gov.in", feeds=[]),
]
