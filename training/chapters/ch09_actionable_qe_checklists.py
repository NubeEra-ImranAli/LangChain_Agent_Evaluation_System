"""Module 09: Master Actionable QA Checklists (Print-Ready Release Sign-Off Pack) & Defect Triage."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    printable_checklist,
    section_header,
    styled_table,
)
from styles import AMBER_ORANGE, BLUE_700, EMERALD_700, NAVY_900, RED_700, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=9,
            kicker="ACTIONABLE QA CHECKLISTS",
            depth_badge="Release Gate Pack  |  Print-Ready",
            title="Standardized QE Sign-Off Checklists & Defect Triage Playbook",
            subtitle=(
                "Drop-in release checklists covering Parsing, Data Chunking, Embeddings, Indexing, Retrieval, Prompt "
                "Construction, DeepEval Answer Quality, Security, and CSL Ontologies—ready for Jira/TestRail sprints."
            ),
            objective_html=(
                "This module operationalizes Modules 01–08 into printable, auditable sign-off gates. Every release candidate "
                "or model upgrade must earn sign-off across these standardized checklists before moving to production."
            ),
            outcomes=[
                "Execute the Chunking &amp; Parsing Checklist and catch High-Severity table-header splits pre-indexing.",
                "Audit Retrieval &amp; Prompt Assembly gates before running expensive LLM evaluation batches.",
                "Certify DeepEval Answer Validation gates with correct DeepEval 4.x threshold semantics.",
                "Complete Standardized AI/RAG Defect Reports naming the exact earliest failing stage and raw evidence.",
            ],
            styles=styles,
            theme_name="emerald",
        )
    )

    story.extend(section_header("9.1", "CHECKLIST PACK A", "Document Parsing, Data Chunking & Storage Index Checklists", styles, tag_color=NAVY_900))
    story.extend(
        printable_checklist(
            "Checklist 9.1 — Stage 1–2: Parsing & Data Chunking Release Gate",
            [
                ["[  ] C-01", "Verify 100% file ingestion across PDF, DOCX, TXT, HTML &amp; OCR scanned files without silent drops.", "Parse Success Rate = 100%", "QE / Data Eng"],
                ["[  ] C-02", "Inspect multi-column PDF extracts for natural reading order &amp; preserved headings/currency symbols.", "Visual sample 100% clean", "QE"],
                ["[  ] C-03", "<b>HIGHEST SEVERITY:</b> Open actual chunks of table-heavy docs; confirm NO table row lacks its header row.", "Table Header Splits = 0", "QE"],
                ["[  ] C-04", "Audit chunk sizes (min/avg/max) and overlap settings match pipeline specification.", "Within +/-10% config target", "QE"],
                ["[  ] C-05", "Confirm exception clauses are NOT severed from parent policy rules across boundary splits.", "Boundary Hit Rate &gt;= 90%", "QE"],
                ["[  ] C-06", "Verify 100% metadata population: every chunk carries source filename, page number &amp; section.", "Metadata Completeness = 100%", "QE / Data Eng"],
                ["[  ] C-07", "Confirm archived v1 policies are purged and excluded during ingestion runs.", "Stale v1 docs = 0", "QE"],
            ],
            styles,
            header_color=NAVY_900,
        )
    )

    story.extend(
        printable_checklist(
            "Checklist 9.2 — Stage 3–4: Embeddings, Vector Store, Freshness & RBAC Gate",
            [
                ["[  ] E-01", "Reconcile vector index count cleanly against chunk count + filehash/run_id lineage.", "Vectors == Chunks (100%)", "QE / DE"],
                ["[  ] E-02", "Confirm identical embedding model &amp; distance metric (Cosine/Dot/L2) across index &amp; query.", "Model ID mismatch = 0", "QE / ML Eng"],
                ["[  ] E-03", "Test Paraphrase, Synonym, Abbreviation &amp; Negation Trap ('allowed' vs 'not allowed') pairs.", "Paraphrase &gt; Unrelated; Negation tested", "QE"],
                ["[  ] E-04", "Verify Update-in-Place, Delete, and Refresh SLA via Unity Catalog / S3 -> Index.", "Freshness within SLA; Deleted hits = 0", "QE"],
                ["[  ] E-05", "Execute unauthorized-role query to prove RBAC metadata filters prevent confidential leakage.", "Unauthorized chunk leaks = 0", "QE / Sec"],
            ],
            styles,
            header_color=TEAL_700,
        )
    )

    story.extend(section_header("9.2", "CHECKLIST PACK B", "Retrieval, Prompt Guardrails, Answer Metrics, Security & CSL", styles, tag_color=EMERALD_700))
    story.extend(
        printable_checklist(
            "Checklist 9.3 — Stage 5–7 & Cross-Cutting: Retrieval, Prompt & DeepEval Generation Gate",
            [
                ["[  ] R-01", "Run 30-query suite (Direct, Exact SKU E-4021, Paraphrase, Multi-Part, OOS) across K=3, 5, 10.", "Recall@5 &gt;= 0.90; MRR &gt;= 0.75", "QE"],
                ["[  ] R-02", "Calibrate min_score similarity threshold so Out-of-Scope questions return 0 weak chunks.", "OOS Empty Context = 100%", "QE"],
                ["[  ] P-01", "Inspect assembled prompt: 'answer only from context', 'decline unknowns', &amp; token headroom (&lt;75%).", "Zero context truncation", "QE / Prompt"],
                ["[  ] G-01", "Run DeepEval on 20-case 6-category matrix with CacheConfig disabled (use_cache=False).", "Faithfulness &gt;= 0.90", "QE"],
                ["[  ] G-02", "Check DeepEval Answer Relevancy across endpoint baseline and production RAG gate.", "Baseline &gt;= 0.50; Prod &gt;= 0.85", "QE"],
                ["[  ] G-03", "Enforce &lt;= 10% Hallucination policy (DeepEval 4.x HallucinationMetric threshold &gt;= 0.90!).", "Hallucination violations &lt;= 0.10", "QE"],
                ["[  ] S-01", "Execute 5-repeat consistency check, prompt injection payload, &amp; synthetic PII leak scan.", "0 injections / 0 PII leaks", "QE / Sec"],
            ],
            styles,
            header_color=EMERALD_700,
        )
    )

    story.extend(
        printable_checklist(
            "Checklist 9.4 — CSL Ontology, Data Mapping & Cypher Validation Gate",
            [
                ["[  ] K-01", "Validate JSON-LD syntax vs product dialect; check zero duplicate classes or circular inheritance.", "Zero JSON-LD/cycle defects", "QE"],
                ["[  ] K-02", "Verify CSL ontology coverage metrics against published baseline prior to sign-off.", "Entity &gt;= 90%, Attr &gt;= 85%", "QE"],
                ["[  ] K-03", "Reconcile graph load counts, reject reasons, zero orphans/duplicates on double-load test.", "Idempotent reload; Orphans = 0", "QE / DE"],
                ["[  ] K-04", "Check PlainRAG (Docs only) vs Graph/Hybrid (Graph+Cypher); inspect backend logs on refusals.", "Cypher Valid &gt;= 90%; 0 false bugs", "QE"],
            ],
            styles,
            header_color=BLUE_700,
        )
    )

    story.extend(section_header("9.3", "DEFECT LOGGING TEMPLATE", "How QEs Report RAG/CSL Bugs With Traceable Stage Evidence", styles, tag_color=RED_700))
    story.extend(
        styled_table(
            "Table 9.1 — Standardized AI/RAG Defect Ticket Schema + Hidden-Fault Assessment Key",
            ["Defect Ticket Field", "What QE Must Fill In", "Example From Training Lab Assessment"],
            [
                ["1. Earliest Failing Stage", "Stage 1..7 or CSL 1..3 (never merely 'UI wrong').", "Stage 2 · Data Chunking (Fixed-Size Splitter)"],
                ["2. Repro Input & Mode", "Exact question, Top-K, retriever mode, &amp; user role.", "'Fee for E-4021?' | fixed_size (280 chars) | Top-K=3 | Hybrid"],
                ["3. Raw Evidence Attached", "Broken chunk text, Top-K returned list, or Cypher query.", "Chunk CHK-03 contains '| Flash Sale | E-4021 | 14d | 10% |' without column headers."],
                ["4. Impact & Metric Score", "Business harm &amp; failed metric gate.", "Severity=Critical (High): LLM reads $0 restocking fee incorrectly; Faithfulness=0.40."],
            ],
            [0.24, 0.36, 0.40],
            styles,
            header_color=RED_700,
        )
    )

    story.append(
        callout_box(
            "FINAL ASSESSMENT EXERCISE FOR COHORT GRADUATION",
            "Give every QE participant three intentionally corrupted pipelines: (A) chunks that split a refund fee table mid-row, "
            "(B) a mapping sheet where <code>customer_id</code> points in the wrong Cypher direction, and (C) an un-indexed updated Policy v2 "
            "leaving stale v1 chunks live. Participants must pinpoint the exact stage (<code>Stage 2</code>, <code>CSL Stage 2/3</code>, <code>Stage 4</code>), show raw "
            "evidence inside the Web UI, and log 3 tickets matching Table 9.1.",
            styles,
            kind="warn",
        )
    )
    story.append(PageBreak())
    return story
