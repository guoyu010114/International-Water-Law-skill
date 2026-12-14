# International Water Law Skill (`international-water-law`)

A standalone, practical AI Agent Skill for **International Water Law (IWL)**, **Transboundary Water Governance**, and **Water–Energy–Food (WEF) Nexus** research — compatible with **Antigravity**, **Codex**, **Claude Code**, and **Cursor**.

> **简体中文简介**：面向跨界流域与水-能-粮（WEF）科研人员的独立国际水法 AI Skill，集**实时涉水事件雷达**、**多源历史事件与司法判例检索**、**国际水法条约与跨界含水层全库**、**RBO 与课题组文献追踪**、**论文/PPT 国际水法视角审阅升级**五大模块于一体，无需付费 API Key，开箱即用。

---

## Quick Install via AI Assistant / 一句话让 AI 自动安装

Paste this into **Codex**, **Antigravity**, **Claude Code**, or **Cursor**:

```text
Install the international-water-law skill from https://github.com/guoyu010114/International-Water-Law-skill.
Follow docs/installation.md, check the Python environment, and verify the skill works.
If international-water-law is already installed, ask before replacing it.
```

> Or install manually: clone or download this repo and copy the `international-water-law/` folder into `.agents/skills/` (project-level) or `~/.gemini/config/skills/` / `~/.codex/skills/` / `~/.claude/skills/` (global). See [docs/installation.md](./docs/installation.md).

---

## Core Capabilities / 五大核心模块

| Module | What It Does | Key Files |
| :--- | :--- | :--- |
| **1. Live Water Events Radar**<br>实时涉水事件雷达 | Tracks recent transboundary disputes, reservoir releases, droughts & spills via GDELT DOC 2.0 + News RSS fallback (with anti-noise filters) + official RBO/UNECE/ICJ query recipes. | `scripts/live_water_events.py`<br>`references/gdelt_query_lexicon.json` |
| **2. Historical Events & Case Law**<br>历史事件与司法判例 | Queries multi-source historical event tables (TFDD, WARICC, WCC/Mendeley, Kåresdotter 1951–2019), audits name-vs-basin-code mismatches, extracts keywords for live search, & summarizes ICJ/PCA water rulings. | `scripts/query_events.py`<br>`references/landmark_judicial_cases.json` |
| **3. Treaties, RBOs & Aquifers**<br>条约、RBO 与含水层全库 | Queries TFDD treaties & RBOs by basin, country, or coded provision (allocation, hydropower, drought, monitoring) + built-in guides to 1997 UNWC, 1992 Water Convention, 2008 ILC Aquifer Draft Articles, and major basin/aquifer treaties. | `scripts/query_treaties.py`<br>`references/legal_foundations_and_principles.md`<br>`references/core_instruments_and_aquifers.md` |
| **4. RBOs & Research Literature**<br>流域委员会与顶刊文献追踪 | Live OpenAlex & Crossref tracker for RBO portals and research groups (`PREP-NexT`, `TFDD-OSU`, `Groundwater-Law`, `RBO-Governance`, `IWL-Core`). | `scripts/query_literature.py`<br>`references/rbos_and_research_hubs.md` |
| **5. Manuscript Legal-Policy Enhancer**<br>论文/文稿/PPT 水法审阅升华 | Extracts `.docx`, `.pptx`, `.pdf`, `.tex`, or `.md` drafts, checks treaty-party & legal accuracy, and generates diff-style Introduction, Methods & Discussion upgrades with verified citations. | `scripts/extract_draft_text.py`<br>`references/manuscript_enhancement_rubric.md` |

---

## Optional: Connect Local TFDD / Historical Event Datasets

The skill works out of the box anywhere (bundled references + live GDELT/News RSS + OpenAlex/Crossref + manuscript review).  
If you also maintain local TFDD / WARICC / WCC / Kåresdotter tables, point `WATER_LAW_DATA_DIR` to your data root (or edit `international-water-law/config.json`):

```bash
export WATER_LAW_DATA_DIR="/path/to/your/water_event_data"
```

---

## Example Prompts / 常用提问示例

1. **Live events**: *"Track transboundary water disputes, dam releases, or pollution alerts in the Mekong and Indus basins over the past 30 days. Separate incident dates from official notice dates."*
2. **Historical & keywords**: *"Query historical events for the Nile and Colorado basins, flag name-vs-basin-code mismatches, and extract top keywords for live monitoring."*
3. **Treaties & aquifers**: *"Compare which international water law rules apply to a river-connected aquifer vs. a confined fossil transboundary aquifer."*
4. **Literature tracking**: *"Pull 2023–2026 peer-reviewed papers from PREP-NexT and IWL-Core on hydropower alternatives, sediment protection, and transboundary governance."*
5. **Manuscript review**: *"Review my attached manuscript (`draft.docx`) as an international water law specialist. Check treaty-party accuracy, keep all numerical results intact, and propose upgraded Introduction & Discussion text with verified citations."*

---

## License

MIT License — see [LICENSE](./LICENSE).
