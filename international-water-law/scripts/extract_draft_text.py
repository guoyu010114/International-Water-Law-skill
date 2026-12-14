#!/usr/bin/env python3
"""
Extract structured text from manuscripts, outlines, or presentations
(.docx, .pptx, .pdf, .tex, .md, .txt) for International Water Law review.

Uses Python standard library for .docx/.pptx/.md/.txt/.tex and pdftotext (if present) for .pdf.
"""

import argparse
import json
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import List


def extract_docx(path: pathlib.Path) -> List[dict]:
    blocks = []
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        idx = 0
        for p in root.iter(ns + "p"):
            txt = "".join(t.text for t in p.iter(ns + "t") if t.text).strip()
            if txt:
                idx += 1
                blocks.append({"unit": f"paragraph_{idx}", "text": txt})
    return blocks


def extract_pptx(path: pathlib.Path) -> List[dict]:
    blocks = []
    with zipfile.ZipFile(path) as z:
        slides = sorted(
            [f for f in z.namelist() if f.startswith("ppt/slides/slide") and f.endswith(".xml")],
            key=lambda x: int(x.replace("ppt/slides/slide", "").replace(".xml", "")),
        )
        for i, s in enumerate(slides, 1):
            root = ET.fromstring(z.read(s))
            texts = [el.text.strip() for el in root.iter() if el.tag.endswith("}t") and el.text and el.text.strip()]
            note_path = f"ppt/notesSlides/notesSlide{i}.xml"
            notes = ""
            if note_path in z.namelist():
                nroot = ET.fromstring(z.read(note_path))
                notes = " ".join(el.text.strip() for el in nroot.iter() if el.tag.endswith("}t") and el.text and el.text.strip())
            blocks.append({
                "unit": f"slide_{i}",
                "text": " | ".join(texts),
                "speaker_notes": notes,
            })
    return blocks


def extract_pdf(path: pathlib.Path) -> List[dict]:
    try:
        proc = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True, check=True)
        pages = [p.strip() for p in proc.stdout.split("\f") if p.strip()]
        return [{"unit": f"page_{i}", "text": p} for i, p in enumerate(pages, 1)]
    except Exception as e:
        return [{"unit": "error", "text": f"PDF extraction requires pdftotext (poppler) or pypdf: {e}"}]


def extract_plain(path: pathlib.Path) -> List[dict]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
    return [{"unit": f"block_{i}", "text": c} for i, c in enumerate(chunks, 1)]


def main():
    parser = argparse.ArgumentParser(description="Extract structured text from .docx, .pptx, .pdf, .tex, .md, or .txt.")
    parser.add_argument("path", type=str, help="Path to manuscript or slide deck")
    parser.add_argument("--output-json", type=str, help="Optional JSON output file path")
    parser.add_argument("--max-chars", type=int, default=25000, help="Max characters to print to stdout")
    args = parser.parse_args()

    p = pathlib.Path(args.path)
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        sys.exit(1)

    ext = p.suffix.lower()
    if ext == ".docx":
        blocks = extract_docx(p)
    elif ext == ".pptx":
        blocks = extract_pptx(p)
    elif ext == ".pdf":
        blocks = extract_pdf(p)
    else:
        blocks = extract_plain(p)

    payload = {
        "file": str(p),
        "format": ext,
        "unit_count": len(blocks),
        "blocks": blocks,
    }

    if args.output_json:
        pathlib.Path(args.output_json).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Extracted {len(blocks)} units to {args.output_json}")
        return

    printed = 0
    print(f"# Extracted Draft: {p.name} ({len(blocks)} units)\n")
    for b in blocks:
        line = f"## {b['unit']}\n{b['text']}\n"
        if b.get("speaker_notes"):
            line += f"_Notes_: {b['speaker_notes']}\n"
        if printed + len(line) > args.max_chars:
            print(f"\n... [Truncated at {args.max_chars} chars; use --output-json for full content]")
            break
        print(line)
        printed += len(line)


if __name__ == "__main__":
    main()
