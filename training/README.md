# AI/LLM, RAG & CSL Quality Engineering (QE) — Training Manual Builder

Pure Python + ReportLab (zero HTML) modular PDF generator producing `QE_RAG_CSL_Validation_Training_Manual.pdf` for Quality Engineers, QA Leads, and Trainers.

## Folder Structure

- `build_training_pdf.py` — Two-pass compiler generating Cover, dynamic Table of Contents, 10 curriculum modules, Checklists, and Back Cover (`Page X of Y`).
- `styles.py` — Corporate QE design palette, typography tokens, and chapter accent presets.
- `components.py` — Reusable ReportLab Flowables: `stage_three_col_card` (What to Validate | Parameters | Trainer Exercises), `printable_checklist`, `worked_math_box`, `do_avoid_pair`, splittable `code_block`, and `styled_table`.
- `diagrams.py` — Pure ReportLab vector `Drawing` flowcharts (7-Stage Part A/Part B RAG workflow, 3-Stage CSL workflow, Deterministic vs Probabilistic QA triage diagram).
- `chapters/` — Modular chapters `ch01_*.py` through `ch10_*.py`.

## Regenerating the PDF

```bash
python -m pip install -r requirements.txt
python build_training_pdf.py
```

By default, this outputs `training/QE_RAG_CSL_Validation_Training_Manual.pdf` (or pass `--output custom.pdf`).
