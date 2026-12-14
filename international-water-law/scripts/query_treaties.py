#!/usr/bin/env python3
"""
International Water Treaties, RBOs, Aquifer Agreements & Landmark Judicial Cases Query CLI.

Combines:
  1. Local TFDD International Freshwater Treaties Database (3,812 treaty rows)
     and TFDD RBO Database (466 RBO rows) with coded governance provisions
  2. Bundled curated landmark judicial cases (ICJ & PCA)
  3. Bundled core instruments & transboundary aquifer agreements catalog
"""

import argparse
import json
import os
import pathlib
import re
import sys
from typing import List, Optional

import pandas as pd

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
CONFIG_PATH = SKILL_DIR / "config.json"
CASES_PATH = SKILL_DIR / "references" / "landmark_judicial_cases.json"
AQUIFERS_DOC = SKILL_DIR / "references" / "core_instruments_and_aquifers.md"

PROVISION_MAP = {
    "allocation": "provision_allocation",
    "monitoring": "provision_monitoring",
    "data_exchange": "provision_data_exchange",
    "dispute_resolution": "provision_dispute_resolution",
    "water_quality": "provision_water_quality",
    "hydropower": "provision_hydropower",
    "dam_reservoir": "provision_dam_reservoir_infrastructure",
    "drought_flood": "provision_drought_flood",
    "environment": "provision_environment",
}


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8")) if CONFIG_PATH.exists() else {}


def resolve_data_file(rel_key: str, cfg: dict) -> Optional[pathlib.Path]:
    rel_path = cfg.get("local_datasets", {}).get(rel_key)
    if not rel_path:
        return None
    roots: List[str] = []
    if os.environ.get("WATER_LAW_DATA_DIR"):
        roots.append(os.environ["WATER_LAW_DATA_DIR"])
    roots.extend(cfg.get("default_data_roots", []))
    for r in roots:
        cand = pathlib.Path(r) / rel_path
        if cand.exists():
            return cand
    return None


def query_cases(query: Optional[str], fmt: str):
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    if query:
        q = query.lower()
        cases = [
            c for c in cases
            if q in json.dumps(c, ensure_ascii=False).lower()
        ]
    if fmt == "json":
        print(json.dumps({"matched_cases": len(cases), "cases": cases}, indent=2, ensure_ascii=False))
        return
    print(f"# Landmark International Water Judicial & Arbitral Cases ({len(cases)} matched)\n")
    for c in cases:
        print(f"## {c['short_name']} ({c['year']} — {c['court']})")
        print(f"- **Basin / Type**: {c['basin']} (`{c['water_type']}`)")
        print(f"- **Parties**: {', '.join(c['parties'])}")
        print(f"- **Core Principles**: {', '.join(c['core_principles'])}")
        print(f"- **Summary**: {c['plain_summary']}")
        print(f"- **Research Takeaway**: {c['research_takeaway']}")
        print(f"- **Official Link**: {c['url']}\n")


def query_aquifers(query: Optional[str]):
    text = AQUIFERS_DOC.read_text(encoding="utf-8")
    sec_idx = text.find("## 3. Transboundary Groundwater")
    section = text[sec_idx:] if sec_idx != -1 else text
    if not query:
        print(section)
        return
    q = query.lower()
    lines = section.splitlines()
    out = [l for l in lines if l.startswith("#") or l.startswith("| Aquifer") or l.startswith("| :---") or q in l.lower()]
    print("\n".join(out))


def main():
    parser = argparse.ArgumentParser(description="Query TFDD treaties, RBOs, aquifer agreements, and ICJ/PCA water cases.")
    parser.add_argument("--basin", type=str, help="Basin name or code (e.g., Mekong, MEKO, Danube, Nile, Indus)")
    parser.add_argument("--country", type=str, help="Party or member country filter")
    parser.add_argument("--country2", type=str, help="Optional second country (shows documents mentioning both)")
    parser.add_argument("--record-type", choices=["treaty", "RBO", "all"], default="all")
    parser.add_argument("--provision", choices=list(PROVISION_MAP.keys()), help="Filter treaties/RBOs containing a specific coded provision")
    parser.add_argument("--year-max", type=int, help="Signed/created on or before this year")
    parser.add_argument("--keyword", type=str, help="Keyword search in title or clause excerpt")
    parser.add_argument("--cases", action="store_true", help="Query landmark ICJ/PCA judicial cases")
    parser.add_argument("--aquifers", action="store_true", help="Query curated transboundary aquifer agreements")
    parser.add_argument("--query", type=str, help="Free-text filter for --cases or --aquifers")
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    args = parser.parse_args()

    if args.cases:
        query_cases(args.query or args.basin or args.keyword, args.format)
        return

    if args.aquifers:
        query_aquifers(args.query or args.basin or args.keyword)
        return

    cfg = load_config()
    path = resolve_data_file("unified_treaty_rbo_table", cfg)
    if not path:
        print("Local TFDD treaty/RBO CSV not found. Falling back to bundled core instruments catalog:\n")
        print(AQUIFERS_DOC.read_text(encoding="utf-8"))
        return

    df = pd.read_csv(path, low_memory=False)
    mask = pd.Series(True, index=df.index)

    if args.record_type != "all" and "record_type" in df.columns:
        mask = mask & (df["record_type"].astype(str).str.lower() == args.record_type.lower())

    blob = (
        df["title"].fillna("").astype(str) + " "
        + df["basin_code"].fillna("").astype(str) + " "
        + df["bcode"].fillna("").astype(str) + " "
        + df["party_country"].fillna("").astype(str) + " "
        + df["member_country"].fillna("").astype(str) + " "
        + df["full_text_or_clause_excerpt"].fillna("").astype(str)
    )

    if args.basin:
        mask = mask & blob.str.contains(re.escape(args.basin), case=False, regex=True, na=False)
    if args.country:
        c_blob = df["party_country"].fillna("").astype(str) + " " + df["member_country"].fillna("").astype(str) + " " + df["title"].fillna("").astype(str)
        mask = mask & c_blob.str.contains(re.escape(args.country), case=False, regex=True, na=False)
    if args.country2:
        c_blob = df["party_country"].fillna("").astype(str) + " " + df["member_country"].fillna("").astype(str) + " " + df["title"].fillna("").astype(str)
        mask = mask & c_blob.str.contains(re.escape(args.country2), case=False, regex=True, na=False)
    if args.keyword:
        mask = mask & blob.str.contains(args.keyword, case=False, regex=True, na=False)
    if args.provision:
        col = PROVISION_MAP[args.provision]
        if col in df.columns:
            mask = mask & (df[col].fillna(0).astype(str).str.lower().isin(["1", "1.0", "true", "yes"]))
    if args.year_max:
        y_signed = pd.to_numeric(df["signed_date"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
        y_created = pd.to_numeric(df["creation_date"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
        yr = y_signed.fillna(y_created)
        mask = mask & (yr <= args.year_max)

    matched = df[mask].copy()

    # Deduplicate by document_id + title so country/BCU links aren't double-counted as distinct treaties
    unique_docs = matched.drop_duplicates(subset=["record_type", "document_id", "title"]) if "document_id" in matched.columns else matched.drop_duplicates(subset=["record_type", "title"])

    prov_cols = [v for v in PROVISION_MAP.values() if v in unique_docs.columns]
    prov_summary = {}
    for k, col in PROVISION_MAP.items():
        if col in unique_docs.columns:
            cnt = int(unique_docs[col].fillna(0).astype(str).str.lower().isin(["1", "1.0", "true", "yes"]).sum())
            if cnt > 0:
                prov_summary[k] = cnt

    # Aggregate party/member countries per unique document
    records = []
    for _, row in unique_docs.head(args.limit).iterrows():
        doc_key = row.get("document_id")
        if pd.notna(doc_key):
            sub = matched[matched["document_id"] == doc_key]
        else:
            sub = matched[matched["title"] == row.get("title")]
        parties = sorted(set(sub["party_country"].dropna().astype(str).tolist() + sub["member_country"].dropna().astype(str).tolist()))
        bcodes = sorted(set(sub["bcode"].dropna().astype(str).tolist()))
        active_provs = [k for k, col in PROVISION_MAP.items() if col in row and str(row[col]).lower() in ("1", "1.0", "true", "yes")]
        records.append({
            "record_type": str(row.get("record_type", "")),
            "document_id": str(row.get("document_id", "")),
            "title": str(row.get("title", "")),
            "signed_or_created": str(row.get("signed_date") if pd.notna(row.get("signed_date")) else row.get("creation_date", "")),
            "bcodes": bcodes,
            "parties_or_members": parties[:12],
            "coded_provisions": active_provs,
            "excerpt": str(row.get("full_text_or_clause_excerpt", ""))[:260] if pd.notna(row.get("full_text_or_clause_excerpt")) else "",
        })

    out = {
        "dataset_path": str(path),
        "matched_link_rows": int(len(matched)),
        "unique_instruments_or_rbos": int(len(unique_docs)),
        "type_breakdown_unique": unique_docs["record_type"].value_counts().to_dict() if "record_type" in unique_docs.columns else {},
        "provision_counts_unique": prov_summary,
        "records": records,
        "guardrail": "Always distinguish total BCU/party link rows from unique instruments, and verify current entry-into-force/party status for binding legal claims.",
    }

    if args.format == "json":
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return

    print("# TFDD Treaties & RBOs Query Results")
    print(f"- **Dataset**: `{path}`")
    print(f"- **Unique Instruments / RBOs**: **{len(unique_docs)}** (from {len(matched)} basin-country link rows)")
    print(f"- **Breakdown**: {out['type_breakdown_unique']}")
    print(f"- **Coded Provisions Present**: {prov_summary}\n")
    for r in records:
        print(f"- **[{r['record_type']}]** `{r['signed_or_created']}` — **{r['title']}**")
        print(f"  - Basins: {', '.join(r['bcodes']) or 'N/A'} | Parties/Members: {', '.join(r['parties_or_members']) or 'N/A'}")
        if r["coded_provs" if "coded_provs" in r else "coded_provisions"]:
            print(f"  - Provisions: {', '.join(r['coded_provisions'])}")
        if r["excerpt"]:
            print(f"  - Excerpt: {r['excerpt']}")


if __name__ == "__main__":
    main()
