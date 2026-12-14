#!/usr/bin/env python3
"""
Live Global Transboundary Water Events Radar.

Primary source: GDELT DOC 2.0 API (using V2-V5 strict transboundary water-governance filters).
Automatic fallback: Google News RSS (parsed via stdlib XML, filtered with the same
water-object + transboundary + false-positive exclusion rules) when GDELT rate-limits (429).
Also prints targeted official-source web-search recipes (RBOs, UNECE, ICJ/PCA, ReliefWeb).
"""

import argparse
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import List, Optional

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
LEXICON_PATH = SKILL_DIR / "references" / "gdelt_query_lexicon.json"
GDELT_DOC_URL = "https://api.gdeltproject.org/api/v2/doc/doc"
GNEWS_RSS_URL = "https://news.google.com/rss/search"

FAMILY_QUERIES = {
    "all": '(treaty OR agreement OR dispute OR conflict OR dam OR hydropower OR drought OR pollution OR spill OR commission OR "water sharing" OR "water release")',
    "conflict": '(dispute OR conflict OR tension OR suspension OR protest OR arbitration OR "water sharing")',
    "cooperation": '(treaty OR agreement OR commission OR cooperation OR "data sharing" OR "joint monitoring" OR negotiation)',
    "infrastructure": '(dam OR hydropower OR reservoir OR barrage OR diversion OR sediment)',
    "emergency": '(drought OR flood OR pollution OR spill OR contamination OR salinity OR warning)',
    "groundwater": '(aquifer OR groundwater OR pumping OR depletion OR recharge)',
}


def load_lexicon() -> dict:
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8")) if LEXICON_PATH.exists() else {}


def resolve_basin_terms(basin: Optional[str], lexicon: dict) -> List[str]:
    if not basin:
        return []
    named = lexicon.get("named_major_basins", {})
    b_low = basin.lower()
    for code, aliases in named.items():
        if code.lower() == b_low or any(b_low in a.lower() for a in aliases):
            return aliases[:4]
    return [basin]


def build_gdelt_query(basin: Optional[str], topic: Optional[str], family: str, lexicon: dict) -> str:
    parts: List[str] = []
    terms = resolve_basin_terms(basin, lexicon)
    if terms:
        quoted = [f'"{t}"' if " " in t else t for t in terms]
        parts.append("(" + " OR ".join(quoted) + ")")
        parts.append("(river OR water OR basin OR dam OR hydropower OR aquifer OR commission OR treaty)")
    else:
        parts.append('("transboundary water" OR "transboundary river" OR "shared river" OR "water treaty" OR "river basin commission" OR "transboundary aquifer")')

    parts.append(f"({topic})" if topic else FAMILY_QUERIES.get(family, FAMILY_QUERIES["all"]))
    parts.append('-"transboundary haze" -"air pollution" -"maritime boundary" -"south china sea"')
    return " ".join(parts)


def build_rss_query(basin: Optional[str], topic: Optional[str], family: str, days: int, lexicon: dict) -> str:
    terms = resolve_basin_terms(basin, lexicon)
    if terms:
        core = "(" + " OR ".join(f'"{t}"' if " " in t else t for t in terms[:3]) + ")"
    else:
        core = '("transboundary water" OR "transboundary river" OR "water treaty" OR "transboundary aquifer")'
    focus = f"({topic})" if topic else {
        "all": "(water OR river OR dam OR hydropower OR treaty OR drought OR commission)",
        "conflict": "(water dispute OR treaty suspension OR river conflict OR dam dispute)",
        "cooperation": "(water treaty OR river commission OR water cooperation OR data sharing)",
        "infrastructure": "(hydropower dam OR reservoir OR river diversion)",
        "emergency": "(river drought OR pollution spill OR salinity OR flood warning)",
        "groundwater": "(transboundary aquifer OR groundwater depletion OR pumping)",
    }.get(family, "(water OR river OR dam OR treaty)")
    return f"{core} {focus} when:{min(days, 90)}d"


def is_false_positive(title: str, url: str, exclusions: List[str]) -> bool:
    blob = f"{title} {url}".lower()
    return any(ex.lower() in blob for ex in exclusions)


def fetch_gdelt(query: str, days: int, max_records: int, timeout: int = 18) -> dict:
    params = {
        "query": query,
        "mode": "ArtList",
        "format": "json",
        "timespan": f"{days}d",
        "maxrecords": str(min(max_records * 2, 100)),
        "sort": "DateDesc",
    }
    url = GDELT_DOC_URL + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "international-water-law-skill/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            arts = []
            for a in data.get("articles", []):
                arts.append({
                    "publication_date": a.get("seendate", ""),
                    "title": (a.get("title") or "").strip(),
                    "source": a.get("domain", ""),
                    "url": (a.get("url") or "").strip(),
                    "provider": "GDELT_DOC_2.0",
                })
            return {"ok": True, "provider": "GDELT_DOC_2.0", "articles": arts}
    except Exception as e:
        return {"ok": False, "provider": "GDELT_DOC_2.0", "error": str(e), "articles": []}


def fetch_google_news_rss(rss_query: str, max_records: int, timeout: int = 18) -> dict:
    params = {"q": rss_query, "hl": "en-US", "gl": "US", "ceid": "US:en"}
    url = GNEWS_RSS_URL + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; international-water-law-skill/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        arts = []
        for item in root.findall(".//item")[: max_records * 2]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            src_el = item.find("source")
            src = src_el.text.strip() if src_el is not None and src_el.text else ""
            arts.append({
                "publication_date": pub,
                "title": title,
                "source": src,
                "url": link,
                "provider": "Google_News_RSS",
            })
        return {"ok": True, "provider": "Google_News_RSS", "articles": arts}
    except Exception as e:
        return {"ok": False, "provider": "Google_News_RSS", "error": str(e), "articles": []}


def build_official_search_recipes(basin: Optional[str], topic: Optional[str]) -> List[str]:
    target = basin or "transboundary river OR aquifer"
    extra = f" {topic}" if topic else ""
    return [
        f'site:mrcmekong.org OR site:icpdr.org OR site:iksr.org OR site:ibwc.gov OR site:nilebasin.org "{target}"{extra}',
        f'site:unece.org OR site:un-igrac.org OR site:unwater.org "{target}" transboundary water{extra}',
        f'site:icj-cij.org OR site:pca-cpa.org "{target}" water OR river OR treaty',
        f'site:reliefweb.int "{target}" water OR drought OR flood OR dam{extra}',
        f'"{target}" (water treaty OR river commission OR dam OR reservoir release OR water dispute) 2025 OR 2026',
    ]


def main():
    parser = argparse.ArgumentParser(description="Live transboundary water events radar (GDELT DOC 2.0 + Google News RSS fallback + official search recipes).")
    parser.add_argument("--basin", type=str, help="Basin name or TFDD code (e.g., Mekong, Indus, Nile, Rhine, Colorado)")
    parser.add_argument("--topic", type=str, help="Optional custom keyword/boolean filter")
    parser.add_argument("--family", choices=list(FAMILY_QUERIES.keys()), default="all")
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days (1 to 90)")
    parser.add_argument("--max-records", type=int, default=15)
    parser.add_argument("--source", choices=["auto", "gdelt", "rss"], default="auto", help="Live provider selection")
    parser.add_argument("--print-search-queries", action="store_true")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()

    lexicon = load_lexicon()
    gdelt_q = build_gdelt_query(args.basin, args.topic, args.family, lexicon)
    rss_q = build_rss_query(args.basin, args.topic, args.family, args.days, lexicon)
    recipes = build_official_search_recipes(args.basin, args.topic)

    if args.print_search_queries:
        payload = {"gdelt_query": gdelt_q, "rss_query": rss_q, "web_search_recipes": recipes}
        if args.format == "json":
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print("# Validated Live Water-Event Queries\n")
            print(f"**GDELT DOC 2.0 Query**:\n```\n{gdelt_q}\n```\n")
            print(f"**News RSS Query**:\n```\n{rss_q}\n```\n")
            print("**Targeted Official & RBO Web-Search Queries**:")
            for q in recipes:
                print(f"- `{q}`")
        return

    provider_notes = []
    raw_articles = []
    active_provider = None

    if args.source in ("auto", "gdelt"):
        res = fetch_gdelt(gdelt_q, args.days, args.max_records)
        if res["ok"] and res["articles"]:
            raw_articles = res["articles"]
            active_provider = "GDELT_DOC_2.0"
        else:
            provider_notes.append(f"GDELT: {res.get('error', '0 results')}")

    if not raw_articles and args.source in ("auto", "rss"):
        res_rss = fetch_google_news_rss(rss_q, args.max_records)
        if res_rss["ok"]:
            raw_articles = res_rss["articles"]
            active_provider = "Google_News_RSS"
        else:
            provider_notes.append(f"Google_News_RSS: {res_rss.get('error')}")

    exclusions = lexicon.get("false_positive_exclusions", [])
    cleaned = []
    seen = set()
    for a in raw_articles:
        title = a["title"]
        if not title or title.lower() in seen:
            continue
        if is_false_positive(title, a["url"], exclusions):
            continue
        seen.add(title.lower())
        cleaned.append(a)
        if len(cleaned) >= args.max_records:
            break

    output = {
        "queried_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "basin": args.basin or "global_transboundary",
        "lookback_days": args.days,
        "provider_used": active_provider or "none",
        "provider_notes": provider_notes,
        "returned_articles": len(cleaned),
        "articles": cleaned,
        "recommended_official_web_queries": recipes,
        "date_guardrail": "Media publication dates differ from physical incident dates and official RBO notification dates. Always verify primary notices.",
    }

    if args.format == "json":
        print(json.dumps(output, indent=2, ensure_ascii=False))
        return

    print(f"# Live Transboundary Water Events Radar ({output['basin']} — past {args.days} days)")
    print(f"- **Queried UTC**: {output['queried_at_utc']}")
    print(f"- **Active Provider**: `{output['provider_used']}`" + (f" (fallback notes: {'; '.join(provider_notes)})" if provider_notes else ""))
    print(f"- **Filtered Articles Returned**: {len(cleaned)}\n")
    if cleaned:
        for i, a in enumerate(cleaned, 1):
            print(f"{i}. **[{a['publication_date']}]** {a['title']} — *{a['source']}*\n   {a['url']}")
    else:
        print("_No live articles returned. Do NOT record as zero real-world events; check network access and official RBO queries below._")
    print("\n## Official & RBO Web-Search Queries to Cross-Check")
    for q in recipes:
        print(f"- `{q}`")


if __name__ == "__main__":
    main()
