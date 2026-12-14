---
name: international-water-law
description: >-
  Comprehensive international water law (IWL), transboundary water governance,
  and hydro-diplomacy research skill. Use when the user asks to: (1) track live
  or recent transboundary water events, disputes, reservoir releases, or RBO
  notices; (2) query historical water conflict/cooperation event datasets (TFDD,
  WCC/Mendeley, WARICC, Karesdotter, GDELT) or landmark ICJ/arbitral water cases;
  (3) look up international water treaties, conventions, basin agreements,
  transboundary aquifer arrangements, MoUs, or legal principles; (4) track river
  basin organizations (RBOs), international water bodies, or recent academic
  publications from transboundary water/WEF nexus research groups; or (5) review,
  fact-check, and elevate a manuscript, draft, abstract, or presentation from
  international water law and transboundary governance perspectives.
---

# International Water Law & Transboundary Governance Research Skill

An agentic research toolkit and intelligence engine for transboundary surface water and groundwater governance — combining local structured databases (TFDD, WCC, WARICC, Karesdotter, curated treaties & judicial cases), empirically validated GDELT/web live event tracking, live academic literature APIs (OpenAlex/Crossref), and a publication-grade manuscript legal-policy review protocol.

---

## Core Capability Router

Determine which module(s) the user's request requires and combine them as needed:

| User Intent | Primary Module | Scripts & References |
| :--- | :--- | :--- |
| Recent/live transboundary water news, reservoir releases, drought/pollution alerts, treaty tensions | **Module 1: Live Events Radar** | `scripts/live_water_events.py`, `references/gdelt_query_lexicon.json`, plus web search |
| Historical conflict/cooperation counts, basin event timelines, keyword learning from past events, ICJ/arbitral cases | **Module 2: Historical Events & Case Law** | `scripts/query_events.py`, `references/landmark_judicial_cases.json` |
| Treaty lookup, convention articles, party status, basin agreements, groundwater/aquifer treaties & soft law | **Module 3: Treaties, Conventions & Aquifers** | `scripts/query_treaties.py`, `references/legal_foundations_and_principles.md`, `references/core_instruments_and_aquifers.md` |
| RBO mandates/reports, UNECE/UNESCO/IGRAC updates, latest journal papers by basin or research group | **Module 4: RBOs, Orgs & Research Literature** | `scripts/query_literature.py`, `references/rbos_and_research_hubs.md` |
| Elevate a paper, outline, or slide deck (Intro, Methods, Discussion) with IWL & governance rigor | **Module 5: Manuscript Legal-Policy Enhancer** | `scripts/extract_draft_text.py`, `references/manuscript_enhancement_rubric.md` |

All paths below are relative to this skill's directory (`<SKILL_DIR>`).

---

## Mandatory Legal & Empirical Guardrails

Apply these rules on **every** task without exception:

1. **Verify Treaty Participation & Temporal Scope**: Never assert that a country is legally bound by a treaty without checking whether it is a Party (ratified/acceded) and whether the treaty was in force during the study period. Distinguish clearly between:
   - **Binding treaties** (only bind parties, *pacta tertiis*, VCLT Art. 34),
   - **Customary international law** (binds states generally, e.g., equitable & reasonable utilization, due diligence to prevent significant harm, EIA/notification for risky planned projects — even for non-parties to the 1997 UNWC),
   - **Soft law & expert drafts** (1966 Helsinki Rules, 2004 Berlin Rules, 2008 ILC Draft Articles on Transboundary Aquifers — authoritative guidance, NOT standalone treaty obligations).
2. **Separate Physical Impact from Legal Breach**: Hydrological modeling or monitoring data can show physical alteration (e.g., dry-season flow drop, sediment trapping, salinity change), but proving a breach of due diligence (Art. 7) or procedural notice (Art. 12) requires documentary/institutional evidence.
3. **Never Conflate Event Rows with Denominator Rates**: Historical event databases (WCC, WARICC, TFDD, Karesdotter) are positive-event compilations with reporting bias and overlapping snapshots. Always report source breakdown, flag name-vs-basin-code mismatches, and never claim zero events = zero conflict.
4. **Separate Event Dates**: For live or recent events, always separate **incident/physical onset date**, **official notice/RBO announcement date**, and **media publication date**.
5. **No Fabricated Citations**: Every treaty article, ICJ paragraph, RBO report, or academic DOI cited must be verified from bundled references, local databases, or live web/API queries. If a live query fails or returns nothing, state explicitly what sources were checked.

---

## Module Workflows

### Module 1 — Live Global Water Events Radar
Use for recent transboundary water events, disputes, diplomatic talks, dam/reservoir releases, droughts, or pollution alerts.

1. **Learn basin keywords first (optional but recommended)** if investigating a specific basin:
   ```bash
   python scripts/query_events.py --basin "<Basin>" --extract-keywords --top-k 15
   ```
2. **Query live GDELT DOC 2.0 + ReliefWeb / official feeds** using the empirically validated V5 strict transboundary water governance lexicon (avoids false positives like generic "agreement" or air haze):
   ```bash
   python scripts/live_water_events.py --basin "<Basin>" --days 30 --max-records 25
   ```
   Or by topic/theme (`--topic "dam OR hydropower"`, `--topic "pollution OR spill"`, `--topic "treaty OR dispute"`).
3. **Supplement with targeted web search** using the structured queries printed by `live_water_events.py --print-search-queries` (covering official RBO portals, UNECE, ICJ, ReliefWeb, and regional news).
4. **Output format**: Structured event brief separating *Event Date*, *Notice/Official Date*, *Publication Date*, *Actors/Riparians*, *Governance Category* (Cooperation / Conflict / Allocation / Infrastructure / Quality / Drought), *Relevant Legal Hook*, and *Primary Source URL*.

### Module 2 — Historical Water Events & Landmark Case Law
Use for long-term basin conflict/cooperation history, event dataset auditing, keyword extraction, or judicial precedents.

1. **Query local historical event databases** (auto-discovers configured TFDD, unified 16,549-row 5-source long table [WARICC, WCC current, WCC Mendeley, Karesdotter 1951–2019], and TFDD EventMaster):
   ```bash
   python scripts/query_events.py --basin "Mekong" --year-min 1990 --year-max 2024 --limit 30
   ```
   - Supports `--basin`, `--bcode` (e.g. `MEKO`, `INDU`, `NILE`, `COLO`, `DANU`, `RHIN`), `--country`, `--sign` (`conflict`/`cooperation`), `--keyword`, `--extract-keywords`, `--audit-mismatch`, and `--export out.csv`.
   - Always run dual **name + basin-code** search (`--audit-mismatch`) when counting basin records, because basin-code assignments occasionally mis-tag or omit named events.
2. **Query landmark judicial & arbitral water cases**:
   Read [references/landmark_judicial_cases.json](./references/landmark_judicial_cases.json) or run:
   ```bash
   python scripts/query_treaties.py --cases --query "<basin or principle>"
   ```

### Module 3 — International Water Law Instruments (Treaties, Conventions, Aquifers, Soft Law)
Use for identifying applicable treaties, checking specific articles, comparing conventions, or researching transboundary aquifers.

1. **Query local TFDD Treaty & RBO databases + bundled core catalog**:
   ```bash
   python scripts/query_treaties.py --basin "Mekong" --provision allocation
   python scripts/query_treaties.py --country "China" --country2 "Kazakhstan"
   python scripts/query_treaties.py --aquifers --query "Guarani"
   ```
   Supported `--provision` filters: `allocation`, `monitoring`, `data_exchange`, `dispute_resolution`, `water_quality`, `hydropower`, `dam_reservoir`, `drought_flood`, `environment`.
2. **Consult detailed legal references** as needed:
   - Core theory, sources of law, 1997 UNWC & 1992 UNECE Water Convention article-by-article map: [references/legal_foundations_and_principles.md](./references/legal_foundations_and_principles.md)
   - Major basin treaties, bilateral accords, MoUs & transboundary aquifer agreements: [references/core_instruments_and_aquifers.md](./references/core_instruments_and_aquifers.md)
3. **Verify current ratification/party status online** via UN Treaty Collection (`treaties.un.org`) or UNECE if the user needs exact current party status for a specific state/year.

### Module 4 — RBOs, International Water Organizations & Research Literature
Use for finding RBO technical reports/data portals, tracking international water institutions, or pulling recent high-impact papers from transboundary water & WEF nexus research groups.

1. **Consult curated institutional & research-group directory**: [references/rbos_and_research_hubs.md](./references/rbos_and_research_hubs.md)
2. **Query live academic literature via OpenAlex & Crossref**:
   ```bash
   python scripts/query_literature.py --query "Mekong hydropower sediment water law" --year-min 2022 --limit 15
   python scripts/query_literature.py --group "PREP-NexT" --year-min 2023
   python scripts/query_literature.py --group "IWL-core" --topic "groundwater" --year-min 2020
   ```
   Preset `--group` profiles include: `PREP-NexT` (Xiaogang He et al.), `TFDD-OSU` (Aaron Wolf et al.), `Groundwater-Law` (Gabriel Eckstein et al.), `RBO-Governance` (Susanne Schmeier, Shlomi Dinar), `IWL-Core` (Alistair Rieu-Clarke, Owen McIntyre, Laurence Boisson de Chazournes, Otto Spijkers).

### Module 5 — Manuscript, Draft & Slide Legal-Policy Enhancer
Use when the user supplies a paper, outline, proposal, abstract, or PPT (`.docx`, `.pptx`, `.pdf`, `.tex`, `.md`, or pasted text) and wants to strengthen its international water law, governance, and policy resonance.

1. **Extract text cleanly** (if given a file path):
   ```bash
   python scripts/extract_draft_text.py "<path_to_file>" --output-json draft_extracted.json
   ```
2. **Follow the 4-stage diagnostic rubric** in [references/manuscript_enhancement_rubric.md](./references/manuscript_enhancement_rubric.md):
   - **Stage A — Scope & Basin Extraction**: Identify study basins/aquifers, riparian countries, study years, physical variables (flow, sediment, hydropower, groundwater head, water quality), and policy claims.
   - **Stage B — Legal & Empirical Cross-Check**: Run Modules 1–4 for the study basin(s) to pull applicable treaties/articles, party status, RBO procedures, recent events (last 1–3 years), and citable IWL/WEF literature.
   - **Stage C — Diagnostic Audit**: Flag (i) any legal/factual overclaims (wrong party status, overstated binding force, conflated physical vs legal breach) and (ii) missed elevation opportunities across **Introduction**, **Methods/Scenarios**, and **Discussion/Policy Implications**.
   - **Stage D — Concrete Publication-Ready Upgrades**: Deliver a structured review report with:
     1. *Executive Assessment* (top 3 high-leverage governance upgrades),
     2. *Legal Accuracy Corrections* (if any),
     3. *Section-by-Section Rewrite Suggestions* (`Original` -> `Suggested Upgrade` -> `Why It Elevates the Paper` -> `Verified Legal/Literature Citations`), preserving 100% of the author's numerical results.

---

## Local Data Configuration

This skill works out-of-the-box anywhere (bundled references + live GDELT/OpenAlex/Crossref/web queries) and automatically unlocks full historical multi-source querying when local TFDD/event files are present. Configure or override dataset paths in `config.json` or via environment variable `WATER_LAW_DATA_DIR`.
