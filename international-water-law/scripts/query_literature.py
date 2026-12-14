#!/usr/bin/env python3
"""
Live Academic Literature & Research-Group Tracker for International Water Law & WEF Nexus.

Uses OpenAlex author-ID filtering (for precise research-group tracking without
citation-only noise) and title_and_abstract.search (for high-precision topic queries),
with automatic Crossref fallback.
"""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from typing import Dict, List, Optional

OPENALEX_WORKS = "https://api.openalex.org/works"
OPENALEX_AUTHORS = "https://api.openalex.org/authors"
CROSSREF_WORKS = "https://api.crossref.org/works"

RESEARCH_GROUPS: Dict[str, Dict[str, object]] = {
    "PREP-NexT": {
        "description": "NUS PREP-NexT Lab (Xiaogang He et al.) — WEF nexus, Mekong hydropower, sediment, VRE",
        "authors": ["Xiaogang He"],
        "affiliation_hint": "Singapore",
        "default_topic": "water OR hydropower OR Mekong OR reservoir OR nexus OR drought OR sediment",
    },
    "TFDD-OSU": {
        "description": "Oregon State University TFDD (Aaron T. Wolf, Melissa McCracken)",
        "authors": ["Aaron T. Wolf", "Melissa McCracken"],
        "affiliation_hint": "Oregon State",
        "default_topic": "transboundary OR water OR river OR basin OR treaty",
    },
    "Groundwater-Law": {
        "description": "Transboundary Groundwater Law (Gabriel Eckstein, Francesco Sindico)",
        "authors": ["Gabriel Eckstein", "Francesco Sindico"],
        "affiliation_hint": "",
        "default_topic": "groundwater OR aquifer OR transboundary OR water",
    },
    "RBO-Governance": {
        "description": "RBOs & Climate-Adaptive Treaties (Susanne Schmeier, Shlomi Dinar)",
        "authors": ["Susanne Schmeier", "Shlomi Dinar"],
        "affiliation_hint": "",
        "default_topic": "transboundary OR river OR basin OR treaty OR water",
    },
    "IWL-Core": {
        "description": "Core International Water Law (Alistair Rieu-Clarke, Owen McIntyre, Antti Belinskij, Otto Spijkers)",
        "authors": ["Alistair Rieu-Clarke", "Owen McIntyre", "Antti Belinskij", "Otto Spijkers"],
        "affiliation_hint": "",
        "default_topic": "water OR watercourse OR transboundary OR river OR nexus",
    },
}


def http_get_json(url: str, timeout: int = 20) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "international-water-law-skill/1.0 (mailto:research@example.org)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def resolve_author_ids(names: List[str], affiliation_hint: str = "") -> List[str]:
    ids = []
    for name in names:
        try:
            url = OPENALEX_AUTHORS + "?" + urllib.parse.urlencode({"search": name, "per-page": "5"})
            data = http_get_json(url, timeout=15)
            results = data.get("results", [])
            picked = None
            if affiliation_hint:
                for r in results:
                    insts = " ".join(i.get("display_name", "") for i in (r.get("affiliations") or []) for i in [i.get("institution", {})])
                    if affiliation_hint.lower() in insts.lower():
                        picked = r
                        break
            if not picked and results:
                picked = results[0]
            if picked and picked.get("id"):
                short_id = picked["id"].rstrip("/").split("/")[-1]
                ids.append(short_id)
        except Exception:
            continue
    return ids


def reconstruct_abstract(inv_idx: Optional[dict], max_words: int = 45) -> str:
    if not inv_idx or not isinstance(inv_idx, dict):
        return ""
    pos_map = {}
    for word, positions in inv_idx.items():
        for p in positions:
            pos_map[p] = word
    words = [pos_map[k] for k in sorted(pos_map.keys())[:max_words]]
    return " ".join(words) + ("..." if len(pos_map) > max_words else "")


def fetch_openalex(author_ids: List[str], topic_query: Optional[str], year_min: Optional[int], limit: int, sort_by: str) -> dict:
    filters = []
    if author_ids:
        filters.append("authorships.author.id:" + "|".join(author_ids))
    if year_min:
        filters.append(f"from_publication_date:{year_min}-01-01")
    if topic_query:
        filters.append(f"title_and_abstract.search:{topic_query}")

    params = {
        "filter": ",".join(filters),
        "per-page": str(min(limit, 50)),
        "sort": "publication_date:desc" if sort_by == "date" else "cited_by_count:desc",
    }
    url = OPENALEX_WORKS + "?" + urllib.parse.urlencode(params)
    try:
        data = http_get_json(url, timeout=20)
        works = []
        for w in data.get("results", []):
            authors = [a.get("author", {}).get("display_name", "") for a in w.get("authorships", [])[:6]]
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
            works.append({
                "title": w.get("display_name", ""),
                "year": w.get("publication_year"),
                "date": w.get("publication_date", ""),
                "authors": authors,
                "venue": venue,
                "cited_by_count": w.get("cited_by_count", 0),
                "doi": w.get("doi", ""),
                "abstract_snippet": reconstruct_abstract(w.get("abstract_inverted_index")),
            })
        return {"ok": True, "source": "OpenAlex", "total_count": data.get("meta", {}).get("count", 0), "works": works}
    except Exception as e:
        return {"ok": False, "source": "OpenAlex", "error": str(e), "works": []}


def fetch_crossref(query: str, year_min: Optional[int], limit: int) -> dict:
    params = {"query": query, "rows": str(min(limit, 30))}
    if year_min:
        params["filter"] = f"from-pub-date:{year_min}-01-01"
    url = CROSSREF_WORKS + "?" + urllib.parse.urlencode(params)
    try:
        data = http_get_json(url, timeout=20)
        works = []
        for item in data.get("message", {}).get("items", []):
            title = (item.get("title") or [""])[0]
            authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("author", [])[:6]]
            year = None
            for k in ("published-print", "published-online", "created"):
                parts = (item.get(k) or {}).get("date-parts", [[None]])
                if parts and parts[0] and parts[0][0]:
                    year = parts[0][0]
                    break
            works.append({
                "title": title,
                "year": year,
                "date": str(year or ""),
                "authors": authors,
                "venue": (item.get("container-title") or [""])[0],
                "cited_by_count": item.get("is-referenced-by-count", 0),
                "doi": f"https://doi.org/{item.get('DOI')}" if item.get("DOI") else "",
                "abstract_snippet": "",
            })
        return {"ok": True, "source": "Crossref", "total_count": data.get("message", {}).get("total-results", 0), "works": works}
    except Exception as e:
        return {"ok": False, "source": "Crossref", "error": str(e), "works": []}


def main():
    parser = argparse.ArgumentParser(description="Search live academic literature in International Water Law & Transboundary WEF Nexus.")
    parser.add_argument("--query", type=str, help="Topic keywords (searches title & abstract)")
    parser.add_argument("--group", choices=list(RESEARCH_GROUPS.keys()), help="Curated research group / scholar cluster preset")
    parser.add_argument("--topic", type=str, help="Additional topic terms to combine with --group")
    parser.add_argument("--year-min", type=int, default=2018, help="Minimum publication year")
    parser.add_argument("--sort", choices=["date", "citations"], default="date")
    parser.add_argument("--limit", type=int, default=15)
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()

    if not args.query and not args.group:
        print("Provide --query or --group. Available groups:", ", ".join(RESEARCH_GROUPS.keys()))
        sys.exit(1)

    author_ids: List[str] = []
    topic_q = args.query or args.topic
    if args.group:
        grp = RESEARCH_GROUPS[args.group]
        author_ids = resolve_author_ids(list(grp["authors"]), str(grp.get("affiliation_hint", "")))
        if not topic_q:
            topic_q = str(grp.get("default_topic", ""))

    res = fetch_openalex(author_ids, topic_q, args.year_min, args.limit, args.sort)
    if not res["ok"]:
        fallback_q = " ".join(filter(None, [args.group, args.query, args.topic]))
        res = fetch_crossref(fallback_q, args.year_min, args.limit)

    payload = {
        "group": args.group,
        "resolved_author_ids": author_ids,
        "topic_query": topic_q,
        "year_min": args.year_min,
        **res,
    }
    if args.format == "json":
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    print(f"# Academic Literature Search ({res['source']})")
    if args.group:
        print(f"- **Research Group**: `{args.group}` (OpenAlex Author IDs: {', '.join(author_ids) or 'fallback'})")
    print(f"- **Topic Filter**: `{topic_q}` | **Since**: {args.year_min} | **Status**: {'OK' if res['ok'] else 'ERROR: ' + str(res.get('error'))}")
    print(f"- **Returned**: {len(res['works'])} (total indexed matches: {res.get('total_count', 0)})\n")
    for i, w in enumerate(res["works"], 1):
        auth = ", ".join(w["authors"]) + (" et al." if len(w["authors"]) >= 6 else "")
        print(f"{i}. **{w['title']}** ({w['year']}) — *{w['venue']}* | Citations: {w['cited_by_count']}")
        print(f"   - Authors: {auth}")
        if w["doi"]:
            print(f"   - DOI: {w['doi']}")
        if w["abstract_snippet"]:
            print(f"   - Snippet: {w['abstract_snippet']}")


if __name__ == "__main__":
    main()
