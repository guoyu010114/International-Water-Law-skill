#!/usr/bin/env python3
"""
Unified Historical Transboundary Water Event Query & Keyword-Learning Engine.

Searches configured local multi-source event databases:
  - Unified 5-source historical long table (16,549 rows: WARICC v10, WCC current,
    WCC Mendeley 2022 snapshot, Karesdotter et al. 1951-2019 conflict & cooperation)
  - TFDD International Water Event Database (EventMaster111710.xls)

Features:
  - Dual basin-name + TFDD basin-code search with automatic mismatch auditing
  - Filtering by country/dyad, year range, conflict/cooperation sign, source, keyword
  - Empirical keyword extraction (--extract-keywords) to feed live GDELT/web searches
  - Clean Markdown, JSON, or CSV export
"""

import argparse
import collections
import json
import os
import pathlib
import re
import sys
from typing import Dict, List, Optional, Tuple

import pandas as pd

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
CONFIG_PATH = SKILL_DIR / "config.json"
LEXICON_PATH = SKILL_DIR / "references" / "gdelt_query_lexicon.json"

STOPWORDS = {
    "the", "and", "for", "with", "that", "from", "this", "were", "have", "been",
    "into", "over", "their", "about", "after", "between", "under", "during",
    "would", "could", "which", "where", "while", "other", "these", "those",
    "also", "more", "some", "such", "than", "then", "them", "they", "when",
    "will", "said", "says", "reported", "report", "news", "agency", "local",
    "two", "three", "one", "new", "year", "years", "month", "days", "area",
    "region", "country", "countries", "state", "states", "government", "people",
    "million", "billion", "percent", "according", "including", "against", "between",
}


def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def load_lexicon() -> dict:
    if LEXICON_PATH.exists():
        return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    return {}


def resolve_data_file(rel_key: str, cfg: dict) -> Optional[pathlib.Path]:
    rel_path = cfg.get("local_datasets", {}).get(rel_key)
    if not rel_path:
        return None
    roots: List[str] = []
    env_root = os.environ.get("WATER_LAW_DATA_DIR")
    if env_root:
        roots.append(env_root)
    roots.extend(cfg.get("default_data_roots", []))
    for r in roots:
        cand = pathlib.Path(r) / rel_path
        if cand.exists():
            return cand
    return None


def infer_basin_aliases(basin: Optional[str], bcode: Optional[str], lexicon: dict) -> Tuple[List[str], Optional[str]]:
    named = lexicon.get("named_major_basins", {})
    aliases: List[str] = []
    inferred_code = bcode.upper() if bcode else None
    if basin:
        aliases.append(basin)
        b_low = basin.lower()
        for code, terms in named.items():
            if code.lower() == b_low or any(b_low in t.lower() or t.lower() in b_low for t in terms):
                if not inferred_code:
                    inferred_code = code
                for t in terms:
                    if t not in aliases:
                        aliases.append(t)
    elif inferred_code and inferred_code in named:
        aliases.extend(named[inferred_code])
    return aliases, inferred_code


def load_unified_events(cfg: dict) -> Tuple[Optional[pd.DataFrame], Optional[pathlib.Path]]:
    path = resolve_data_file("unified_events_long_table", cfg)
    if not path:
        return None, None
    df = pd.read_csv(path, low_memory=False)
    df["_row_number_1based"] = df.index + 2  # +1 header, +1 1-based
    return df, path


def load_tfdd_event_master(cfg: dict) -> Tuple[Optional[pd.DataFrame], Optional[pathlib.Path]]:
    path = resolve_data_file("tfdd_event_master", cfg)
    if not path:
        return None, None
    try:
        df = pd.read_excel(path)
        return df, path
    except Exception:
        return None, path


def build_text_blob(df: pd.DataFrame) -> pd.Series:
    cols = [c for c in ["event_summary_text", "event_type_original", "raw_issue_area", "actors", "country1", "country2", "dyad", "event_source_citation"] if c in df.columns]
    blob = df[cols[0]].fillna("").astype(str)
    for c in cols[1:]:
        blob = blob + " " + df[c].fillna("").astype(str)
    return blob


def extract_top_keywords(texts: List[str], top_k: int = 20) -> Dict[str, List[Tuple[str, int]]]:
    uni = collections.Counter()
    bi = collections.Counter()
    for t in texts:
        tokens = [w for w in re.findall(r"[a-zA-Z]{3,}", str(t).lower()) if w not in STOPWORDS]
        uni.update(tokens)
        for i in range(len(tokens) - 1):
            pair = f"{tokens[i]} {tokens[i+1]}"
            bi[pair] += 1
    return {
        "unigrams": uni.most_common(top_k),
        "bigrams": bi.most_common(top_k),
    }


def main():
    parser = argparse.ArgumentParser(description="Query historical transboundary water event databases (TFDD, WCC, WARICC, Karesdotter).")
    parser.add_argument("--basin", type=str, help="Basin name (e.g., Mekong, Indus, Nile, Colorado, Rhine, Danube)")
    parser.add_argument("--bcode", type=str, help="TFDD 4-letter basin code (e.g., MEKO, INDU, NILE, COLO)")
    parser.add_argument("--country", type=str, help="Country name filter (matches country1, country2, dyad, or summary)")
    parser.add_argument("--country2", type=str, help="Optional second country for bilateral dyad filtering")
    parser.add_argument("--year-min", type=int, help="Minimum event year")
    parser.add_argument("--year-max", type=int, help="Maximum event year")
    parser.add_argument("--sign", type=str, choices=["conflict", "cooperation", "neutral"], help="Filter by event_sign")
    parser.add_argument("--source", type=str, help="Filter by source_name substring (e.g., WARICC, WCC, NewGlobal)")
    parser.add_argument("--keyword", type=str, help="Additional regex/keyword filter on event text")
    parser.add_argument("--include-tfdd-master", action="store_true", help="Also query TFDD EventMaster111710.xls (1948-2008 BAR events)")
    parser.add_argument("--audit-mismatch", action="store_true", help="Report name-match vs basin-code-match overlap & mismatches")
    parser.add_argument("--extract-keywords", action="store_true", help="Extract top unigrams/bigrams from matched historical events to inform live searches")
    parser.add_argument("--top-k", type=int, default=15, help="Number of top keywords when --extract-keywords is set")
    parser.add_argument("--limit", type=int, default=25, help="Maximum sample rows to display")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--export", type=str, help="Optional CSV path to export all matched unified rows")
    args = parser.parse_args()

    cfg = load_config()
    lexicon = load_lexicon()
    df, unified_path = load_unified_events(cfg)

    if df is None:
        print(json.dumps({
            "status": "local_dataset_not_found",
            "message": "Unified historical event table not found in configured WATER_LAW_DATA_DIR or default_data_roots.",
            "tip": "Set WATER_LAW_DATA_DIR to the folder containing TFDD/event files, or use scripts/live_water_events.py for live web/GDELT search."
        }, indent=2, ensure_ascii=False))
        sys.exit(0)

    aliases, inferred_code = infer_basin_aliases(args.basin, args.bcode, lexicon)
    blob = build_text_blob(df)

    mask = pd.Series(True, index=df.index)
    mismatch_audit = None

    if aliases or inferred_code:
        name_mask = pd.Series(False, index=df.index)
        if aliases:
            pattern = "|".join(re.escape(a) for a in aliases)
            name_mask = blob.str.contains(pattern, case=False, regex=True, na=False)
        code_mask = pd.Series(False, index=df.index)
        if inferred_code:
            for col in ["bcode", "basin_code", "bccode"]:
                if col in df.columns:
                    code_mask = code_mask | df[col].fillna("").astype(str).str.upper().str.contains(inferred_code, regex=False)
        union_mask = name_mask | code_mask
        mask = mask & union_mask

        if args.audit_mismatch or (aliases and inferred_code):
            only_name = df[name_mask & ~code_mask]
            only_code = df[code_mask & ~name_mask]
            both = df[name_mask & code_mask]
            other_codes = only_name["bcode"].fillna("MISSING").value_counts().head(8).to_dict() if "bcode" in df.columns else {}
            mismatch_audit = {
                "basin_aliases_used": aliases,
                "basin_code_used": inferred_code,
                "name_matches": int(name_mask.sum()),
                "code_matches": int(code_mask.sum()),
                "both_matches": int(len(both)),
                "union_to_verify": int(union_mask.sum()),
                "name_only_other_bcodes": other_codes,
                "sample_name_only_rows": only_name[["_row_number_1based", "source_name", "event_year", "bcode", "country1", "event_summary_text"]].head(5).to_dict(orient="records"),
            }

    if args.country:
        c_mask = (
            df["country1"].fillna("").astype(str).str.contains(args.country, case=False, regex=False)
            | df["country2"].fillna("").astype(str).str.contains(args.country, case=False, regex=False)
            | df["dyad"].fillna("").astype(str).str.contains(args.country, case=False, regex=False)
            | blob.str.contains(args.country, case=False, regex=False)
        )
        mask = mask & c_mask
    if args.country2:
        c2_mask = (
            df["country1"].fillna("").astype(str).str.contains(args.country2, case=False, regex=False)
            | df["country2"].fillna("").astype(str).str.contains(args.country2, case=False, regex=False)
            | df["dyad"].fillna("").astype(str).str.contains(args.country2, case=False, regex=False)
            | blob.str.contains(args.country2, case=False, regex=False)
        )
        mask = mask & c2_mask
    if args.year_min is not None and "event_year" in df.columns:
        mask = mask & (pd.to_numeric(df["event_year"], errors="coerce") >= args.year_min)
    if args.year_max is not None and "event_year" in df.columns:
        mask = mask & (pd.to_numeric(df["event_year"], errors="coerce") <= args.year_max)
    if args.sign and "event_sign" in df.columns:
        mask = mask & df["event_sign"].fillna("").astype(str).str.lower().str.contains(args.sign.lower(), regex=False)
    if args.source and "source_name" in df.columns:
        mask = mask & df["source_name"].fillna("").astype(str).str.contains(args.source, case=False, regex=False)
    if args.keyword:
        mask = mask & blob.str.contains(args.keyword, case=False, regex=True, na=False)

    matched = df[mask].copy()
    if "event_year" in matched.columns:
        matched = matched.sort_values(by=["event_year", "event_date"], ascending=[False, False], na_position="last")

    if args.export:
        matched.to_csv(args.export, index=False, encoding="utf-8-sig")

    source_counts = matched["source_name"].value_counts(dropna=False).to_dict() if "source_name" in matched.columns else {}
    sign_counts = matched["event_sign"].value_counts(dropna=False).to_dict() if "event_sign" in matched.columns else {}

    keywords_out = None
    if args.extract_keywords and len(matched) > 0:
        keywords_out = extract_top_keywords(matched["event_summary_text"].dropna().tolist(), top_k=args.top_k)

    tfdd_summary = None
    if args.include_tfdd_master:
        tdf, tpath = load_tfdd_event_master(cfg)
        if tdf is not None:
            t_blob = tdf.astype(str).agg(" ".join, axis=1)
            t_mask = pd.Series(True, index=tdf.index)
            if aliases:
                pat = "|".join(re.escape(a) for a in aliases)
                t_mask = t_mask & t_blob.str.contains(pat, case=False, regex=True, na=False)
            if args.country:
                t_mask = t_mask & t_blob.str.contains(args.country, case=False, regex=False, na=False)
            if args.country2:
                t_mask = t_mask & t_blob.str.contains(args.country2, case=False, regex=False, na=False)
            t_matched = tdf[t_mask]
            bar_col = next((c for c in tdf.columns if "bar" in c.lower()), None)
            tfdd_summary = {
                "file": str(tpath),
                "total_matched": int(len(t_matched)),
                "bar_scale_distribution": t_matched[bar_col].value_counts(dropna=False).head(10).to_dict() if bar_col else {},
                "sample_records": t_matched.head(min(10, args.limit)).to_dict(orient="records"),
            }

    display_cols = [c for c in ["_row_number_1based", "source_name", "event_date", "event_year", "bcode", "country1", "country2", "event_sign", "event_scale", "event_type_original", "event_summary_text"] if c in matched.columns]
    sample_rows = matched[display_cols].head(args.limit).fillna("").to_dict(orient="records")

    result = {
        "dataset_path": str(unified_path),
        "total_dataset_rows": int(len(df)),
        "matched_rows": int(len(matched)),
        "source_breakdown": source_counts,
        "sign_breakdown": sign_counts,
        "mismatch_audit": mismatch_audit,
        "learned_keywords": keywords_out,
        "tfdd_event_master": tfdd_summary,
        "sample_records": sample_rows,
        "counting_guardrail": "Positive-event compilation across overlapping snapshots (WCC current + Mendeley 2022) and domestic-inclusive WARICC. Always inspect source breakdown and deduplicate before statistical counting.",
    }

    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
        return

    print(f"# Historical Water Event Query Results")
    print(f"- **Dataset**: `{unified_path}` ({len(df):,} total indexed rows)")
    print(f"- **Matched Records**: **{len(matched):,}**")
    print(f"- **By Source**: {source_counts}")
    print(f"- **By Sign**: {sign_counts}")
    if mismatch_audit:
        print(f"\n## Name vs. Basin-Code Audit (`{mismatch_audit['basin_code_used']}`)")
        print(f"- Name matches: **{mismatch_audit['name_matches']}** | Code matches: **{mismatch_audit['code_matches']}** | Overlap: **{mismatch_audit['both_matches']}** | Union to verify: **{mismatch_audit['union_to_verify']}**")
        if mismatch_audit["name_only_other_bcodes"]:
            print(f"- Name-only records carrying other/missing codes: {mismatch_audit['name_only_other_bcodes']}")
    if keywords_out:
        print(f"\n## Learned Keywords for Live Search (Top {args.top_k})")
        print("- **Top bigrams**: " + ", ".join(f"`{k}` ({v})" for k, v in keywords_out["bigrams"]))
        print("- **Top unigrams**: " + ", ".join(f"`{k}` ({v})" for k, v in keywords_out["unigrams"]))
    if tfdd_summary:
        print(f"\n## TFDD EventMaster (1948–2008 BAR Scale)")
        print(f"- Matched rows: **{tfdd_summary['total_matched']}** | BAR distribution: {tfdd_summary['bar_scale_distribution']}")
    print(f"\n## Sample Matched Records (showing {len(sample_rows)} of {len(matched)})")
    for r in sample_rows:
        summary = str(r.get("event_summary_text", "")).replace("\n", " ")[:220]
        print(f"- **[Row {r.get('_row_number_1based')}]** `{r.get('event_year')}` ({r.get('source_name')}) | `{r.get('bcode')}` | {r.get('country1')}/{r.get('country2')} | sign={r.get('event_sign')} | {summary}")


if __name__ == "__main__":
    main()
