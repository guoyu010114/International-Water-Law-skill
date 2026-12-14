# Installation Guide (`international-water-law`)

This guide is designed for both human users and AI coding assistants (Codex, Antigravity, Claude Code, Cursor) to install and verify the `international-water-law` skill cleanly.

---

## 1. Choose Target Skill Directory

Copy the `international-water-law/` directory from this repository to one of the following locations:

- **Project-scoped (recommended for shared repos)**:
  `<project-root>/.agents/skills/international-water-law/`
- **Antigravity (global)**:
  `~/.gemini/config/skills/international-water-law/`
- **Codex (global)**:
  `~/.codex/skills/international-water-law/`
- **Claude Code / Cursor (global)**:
  `~/.claude/skills/international-water-law/`

> **Safety check**: If `international-water-law/` already exists in the target location, ask the user before overwriting it.

---

## 2. Check Python Environment

- **Required**: Python 3.8+ (standard library covers `live_water_events.py`, `query_literature.py`, `extract_draft_text.py`, and bundled `--cases` / `--aquifers` lookups).
- **Optional (for querying local TFDD / WCC / WARICC CSV/Excel tables)**:
  ```bash
  pip install pandas openpyxl xlrd
  ```
- **Optional (for `.pdf` manuscript extraction)**: `pdftotext` (from Poppler).

No paid API keys are required. Live queries use free public endpoints (GDELT DOC 2.0, Google News RSS, OpenAlex, Crossref).

---

## 3. Optional Local Dataset Configuration

The skill works out of the box without local CSV files. To enable offline querying across local TFDD / WARICC / WCC / Kåresdotter tables, either:

1. Set environment variable `WATER_LAW_DATA_DIR` to the root folder containing your dataset files, **or**
2. Update `default_data_roots` / `local_datasets` in `international-water-law/config.json`.

---

## 4. Verify Installation

Run one quick offline self-check from inside the installed skill folder:

```bash
python scripts/query_treaties.py --cases --query Silala
```

Expected result: prints a structured summary of *Dispute over the Status and Use of the Waters of the Silala (Chile v. Bolivia)* (ICJ, 2022) with zero errors.

Optionally test live academic search (requires internet):

```bash
python scripts/query_literature.py --group PREP-NexT --year-min 2023 --limit 3
```
