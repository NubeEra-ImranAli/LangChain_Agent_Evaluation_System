# LangChain Agent Evaluation System — Training Manual Builder

Pure Python + ReportLab modular training manual generator producing a comprehensive 100+ page PDF handbook (Basic to Advanced) for Trainers and AI Engineers.

## Folder Structure

- `build_manual.py` — Main CLI script (multi-pass `multiBuild` with automatic Table of Contents & `Page X of Y` numbering).
- `styles.py` — Typography, color palette, chapter themes, and ReportLab `ParagraphStyle` definitions.
- `components.py` — Reusable ReportLab Flowables: cover hero, section headers, step cards, callout boxes, `DO THIS` / `AVOID THIS` comparison cards, styled multi-page tables, code blocks, sign-off checklists, and back cover.
- `diagrams.py` — Pure ReportLab vector `Drawing` diagrams and embedded visual helpers.
- `chapters/` — Individual chapter modules (`ch01_*.py` through `ch17_*.py`). Edit any chapter independently and re-run `build_manual.py`.
- `assets/` — Supporting charts and screenshots embedded in the PDF.

## Regenerating the PDF

```bash
python -m pip install -r requirements.txt
python build_manual.py
```

By default, this outputs `LangChain_Agent_Evaluation_System_Training_Manual.pdf` inside `training_manual/` (or pass `--output path/to/file.pdf`).
