# Manuscript, Proposal & Slide Deck Legal-Policy Enhancement Rubric

Use this 4-stage protocol whenever a user supplies a manuscript, outline, abstract, or presentation (`.docx`, `.pptx`, `.pdf`, `.tex`, `.md`) and asks to elevate it from an International Water Law (IWL) and transboundary water governance perspective.

---

## Stage A — Extract Study Scope & Physical Claims

From the extracted draft (`scripts/extract_draft_text.py`), build a quick structured inventory:
1. **Basins / Aquifers**: Exact river basins, sub-basins, or transboundary aquifers studied.
2. **Riparian States & Time Window**: Which countries are upstream/downstream, and what historical/future period is modeled?
3. **Physical / Quantitative Core**: What variables are modeled or measured? (e.g., hydropower generation, monthly discharge, sediment load, reservoir storage, groundwater head, water withdrawal, irrigation deficit, thermal cooling water, VRE solar/wind substitution, salinity, carbon emissions).
4. **Current Policy/Governance Framing**: Does the draft already cite treaties, RBOs, or water law? Are any claims legally inaccurate or overly vague ("better cooperation is needed")?

---

## Stage B — Evidence Cross-Check (Run Modules 1–4)

Before proposing any edits, gather verified legal & institutional facts for the study basin(s):
1. **Treaties & Party Status**: Run `scripts/query_treaties.py` + check whether the studied riparians are Parties to the 1997 UNWC, 1992 Water Convention, or a specific basin agreement (e.g., 1995 Mekong Agreement, 1960 IWT, 1944 US–Mexico Treaty, 2010 Guarani Agreement).
2. **Customary Law Bridge**: If riparians are NOT parties to a shared treaty (e.g., China & Lower Mekong states under the 1995 Mekong Agreement, or Egypt & Ethiopia under the Nile CFA), ground the legal analysis in **customary international law** (equitable & reasonable utilization, due diligence to prevent significant harm, transboundary EIA, good-faith notification) plus active cooperative mechanisms (e.g., LMC, MRC dialogue partnership).
3. **Recent Events & Literature**: Run `scripts/query_events.py`, `scripts/live_water_events.py`, and `scripts/query_literature.py` to pull recent 2023–2026 basin events, RBO initiatives, and citable IWL/WEF literature.

---

## Stage C — Legal Accuracy Audit (Check for Common Scientific Pitfalls)

Flag and fix these 6 recurring mistakes in hydrology/engineering manuscripts:

| Pitfall in Hydrology/WEF Drafts | Why Reviewers Push Back | Correct Legal Framing |
| :--- | :--- | :--- |
| **"Under the 1995 Mekong Agreement, China must..."** | China and Myanmar are **Dialogue Partners**, NOT Parties to the 1995 Agreement. | Cite **customary international law**, the **Lancang–Mekong Cooperation (LMC)** mechanism, or voluntary MRC–China data-sharing/joint observation arrangements. |
| **"Under the 1997 UN Convention, Country X is legally required to..."** | Only **43 states** are Parties (as of late 2026); many major basin states (e.g., China, India, USA, Egypt, Ethiopia, Brazil) are NOT Parties. | Specify whether the rule applies as a **treaty obligation** (for Parties) or as **customary international law** reflected in UNWC Arts. 5–7 & ICJ jurisprudence (*Pulp Mills*, *Silala*). |
| **"Our model proves Country A violated Art. 7 (No Significant Harm)."** | Art. 7 is a **due diligence** obligation of conduct, not strict liability for every hydrological change. | Frame modeling outputs as **quantifying foreseeable transboundary risk**, identifying **feasible safeguards**, or evaluating **comparable alternatives (Art. 6(1)(g))** to inform due diligence. |
| **"The 2008 UN Aquifer Convention requires..."** | The 2008 ILC **Draft Articles** on Transboundary Aquifers are **non-binding** soft law (not a ratified convention). | Refer accurately to the **2008 ILC Draft Articles** (UNGA Res. 63/124) as authoritative guidance; cite **1992 Water Convention** (for Parties) or specific aquifer treaties (Guarani, Disi, Genevese, Minute 242). |
| **"Prior consultation gives downstream countries a veto over dams."** | Under *Lake Lanoux* (1957), 1997 UNWC Arts. 11–19, and 1995 Mekong Agreement Art. 5 (PNPCA), prior consultation aims at agreement but confers **no unilateral veto**. | Frame prior consultation accurately as a **procedural good-faith mechanism** requiring timely notice, impact data sharing, and negotiation. |
| **"Annual water availability is sufficient to evaluate fairness."** | Ignores seasonal dry/wet timing, flood-pulse ecosystems, and **Art. 10 vital human needs**. | Connect sub-annual/monthly modeling directly to **Arts. 5–6, 10, and 20** (seasonal dependence, ecosystem integrity, vital human needs). |

---

## Stage D — High-Impact Elevation Playbook (How to Upgrade Each Section)

### 1. Introduction (Elevate Significance Beyond Technical Optimization)
- **Hook with the global governance gap**: 153 UN Member States share transboundary waters, yet only **43** have operational arrangements covering >=90% of their shared basin area (UNECE & UNESCO SDG 6.5.2 Report, 2024); of **426 transboundary aquifers** (IGRAC 2025), fewer than ~10 have dedicated treaties.
- **Bridge engineering & law**: Frame the paper's technical modeling gap as an **institutional/legal implementation gap** (e.g., "While international water law requires states to weigh 'alternatives of comparable value' [1997 UNWC Art. 6(1)(g)] and prevent significant ecosystem harm [Arts. 7, 20], quantitative pathways operationalizing these legal principles across coupled water–energy–food systems remain scarce.").

### 2. Methods & Scenarios (Translate Legal Clauses into Model Constraints)
Map quantitative variables explicitly to legal concepts:
- **Solar/wind/storage replacing high-impact hydropower** -> Operationalizes **1997 UNWC Art. 6(1)(g)** (*availability of comparable alternatives*) & **Art. 7** (*due diligence*).
- **Monthly/dry-season minimum flow constraints** -> Directly tests **1995 Mekong Agreement Art. 6 & PMFM**, or **Kishenganga (2013)** customary e-flow duties.
- **Sediment / wetland / fishery / salinity indicators** -> Operationalizes **1997 UNWC Art. 20** (*ecosystem protection*) & **Art. 23** (*marine/estuarine protection*).
- **Drinking water / basic food priority constraints** -> Operationalizes **1997 UNWC Art. 10(2)** (*vital human needs*).
- **Border pumping buffer zones / capture zones / recharge protection** -> Operationalizes **IBWC Minute 242**, **2015 Disi Agreement**, & **2008 ILC Draft Arts. 11 & 13**.

### 3. Discussion & Policy Implications (Replace Generic "Need More Cooperation" With Concrete Actionable Policy)
- Tie findings to **specific RBO procedures** (e.g., MRC PNPCA / PMFM review cycles, IBWC Minute negotiations, ICPDR River Basin Management Plans, NBI/CFA transition, LMC working groups).
- Invoke **benefit-sharing beyond volumetric water sharing** (Sadoff & Grey 2002; Belinskij 2015): showing how cross-border power grids, coordinated reservoir storage, or joint VRE investments turn zero-sum water allocation into positive-sum energy-water-food cooperation.
- Cite **recent real-world governance inflection points** (e.g., 2024 Nile CFA entry into force, 2025–2026 Indus Waters Treaty crisis & PCA ruling, 2026 Ganges Treaty renewal, 2022 ICJ *Silala* judgment) to show urgent policy timeliness.

---

## Required Output Structure for Manuscript Review

Always deliver the review in this crisp format:
1. **Legal & Governance Snapshot**: Basins identified, applicable binding treaties (with party check), customary rules, and RBOs.
2. **Accuracy Corrections (Must-Fix)**: Exact quotes from draft -> factual/legal issue -> corrected phrasing.
3. **High-Leverage Elevation Edits (Intro / Methods / Discussion)**: For each recommendation:
   - *Target location* (section/paragraph/slide),
   - *Original text* (or insertion point),
   - *Proposed upgraded text* (preserving every numerical result verbatim),
   - *Why it strengthens international & policy impact*,
   - *Verified citations* (treaty articles, ICJ/PCA cases, and peer-reviewed DOIs).
4. **Curated Reading / Citation Pack**: 5–8 top IWL + WEF references tailored directly to the manuscript's exact topic.
