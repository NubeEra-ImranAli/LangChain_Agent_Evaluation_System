"""Module 03: Stage 1–2 Validation — Document Parsing & All 8 Data Chunking Strategies."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph, Spacer

from components import (
    CONTENT_WIDTH,
    callout_box,
    chapter_opener,
    code_block,
    section_header,
    stage_three_col_card,
    styled_table,
)
from diagrams import table_chunking_defect_diagram
from styles import AMBER_ORANGE, NAVY_900, RED_700, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=3,
            kicker="PART A · DOCUMENT INGESTION QA",
            depth_badge="Critical Depth  |  Parsing & Chunking",
            title="Stage 1–2 Validation: Document Parsing & Data Chunking Strategies",
            subtitle=(
                "Auditing document extraction completeness, OCR accuracy, version hygiene, all 8 chunking strategies, "
                "and catching the #1 highest-severity RAG defect: tearing Markdown/PDF tables from their column headers."
            ),
            objective_html=(
                "Garbage in guarantees hallucination out. Even the strongest reasoning model fails if Stage 1 scrambles a "
                "multi-column PDF table into one flat line or if Stage 2 cuts an exception clause away from the rule it modifies. "
                "QEs validate chunking by <b>opening the actual chunks</b> and checking boundaries directly."
            ),
            outcomes=[
                "Audit Stage 1 parsing across plain text, native PDFs, OCR scans, DOCX, and web pages.",
                "Demonstrate all 8 chunking strategies (Fixed, Overlap, Sentence, Recursive, Heading, Semantic, Parent-Child, Table-Aware).",
                "Detect and log High-Severity table-header split defects using automated chunk inspection.",
                "Run live multi-strategy comparisons using rag_evaluations/rag_chunking_audit.py and the Web UI.",
            ],
            styles=styles,
            theme_name="amber",
        )
    )

    story.extend(section_header("3.1", "STAGE 1 & 2 CARDS", "What to Validate, Parameters & Trainer Exercises", styles, tag_color=NAVY_900))
    story.extend(
        stage_three_col_card(
            "STAGE 1 · PARSING: READING SOURCE DOCUMENTS CLEANLY",
            [
                "Every document loads cleanly with zero silent parser exceptions.",
                "Extracted text preserves natural human reading order (multi-column PDFs do not interleave across columns).",
                "Tables, headings, numbered lists, currency signs &amp; special characters survive extraction.",
                "Scanned image PDFs pass OCR cleanly without garbled digits ('14' read as '74').",
                "Duplicate uploads &amp; archived v1 policies are excluded from active ingestion.",
            ],
            [
                "<b>Parse Success Rate:</b> files loaded / files supplied (target 100%).",
                "<b>Text Completeness:</b> extracted characters &amp; word coverage vs source.",
                "<b>Duplicate / Stale Count:</b> count of superseded v1 docs still in staging.",
                "<b>Tables &amp; Headings Preserved:</b> binary Yes/No per complex sample doc.",
            ],
            [
                "Bring one policy document in 5 forms: TXT, PDF w/ tables, scanned PDF (OCR), DOCX, HTML.",
                "Display raw parsed output beside source PDF and have QEs highlight collapsed tables, repeated page footers, or broken characters.",
                "Include both Policy v1 (30 days) and Policy v2 (14 days) to show how duplicate ingestion leaks stale rules into answers.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 2 · CHUNKING: SPLITTING DOCUMENTS WITHOUT BREAKING MEANING",
            [
                "Each chunk holds one complete logical thought — never split an exception away from its rule.",
                "Configured chunk size and overlap tokens match deployment parameters.",
                "Chunks are neither oversized (diluting cosine focus) nor tiny (starving context).",
                "100% of chunks carry structured metadata: <code>source</code>, <code>page</code>, and <code>section</code>.",
                "<b>Highest Severity:</b> Every table row travels alongside its column header row.",
            ],
            [
                "<b>Chunk Size &amp; Overlap:</b> configured vs measured min / avg / max chars or tokens.",
                "<b>Chunk Count per Doc:</b> fragmentation ratio.",
                "<b>Boundary Cut Rate:</b> share of chunks starting/ending mid-sentence.",
                "<b>Table Header Split Count:</b> orphan table rows lacking headers (<b>target = 0</b>).",
                "<b>Metadata Completeness:</b> % chunks with source, page, and section.",
            ],
            [
                "Take an deliberately awkward document: a 6-row fee schedule table + numbered steps + an exception two paragraphs below.",
                "Re-chunk the exact same file at least 4 ways (fixed_size, recursive, heading_section, table_aware).",
                "Ask the same 10 test questions against each chunk set and compare chunk count, boundary cuts, and Top-1 hit rate.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.append(table_chunking_defect_diagram(width=CONTENT_WIDTH, height=128))
    story.append(Spacer(1, 10))

    story.extend(section_header("3.2", "ALL 8 STRATEGIES", "Complete Taxonomy of Chunking Techniques for QEs", styles, tag_color=AMBER_ORANGE))
    story.extend(
        styled_table(
            "Table 3.1 — Comparing All 8 Chunking Strategies (Plus Proposition Variant)",
            ["Strategy Name", "How It Splits Documents", "When It Wins", "QE Failure Mode to Test"],
            [
                ["1. Fixed-Size", "Cuts strictly every N characters or tokens.", "Uniform logs &amp; homogeneous prose.", "Cuts mid-word &amp; strips table headers (5+ cuts observed on AWKWARD_POLICY_DOC)."],
                ["2. Fixed w/ Overlap", "Repeats tail overlap_tokens into next chunk.", "Reduces boundary fact loss linearly.", "Duplicates partial table lines while STILL creating orphan rows without headers."],
                ["3. Sentence-Based", "Groups complete sentences up to budget.", "Narrative FAQs &amp; customer emails.", "Very large multi-line tables or list steps still risk exceeding size cap."],
                ["4. Recursive Character", "Tries paragraphs -> lines -> sentences -> words.", "General clean prose Markdown.", "Splits large tables across paragraph/line boundaries if chunk_size &lt; table height."],
                ["5. Heading / Section", "One chunk per Markdown/HTML section heading.", "Structured SOPs &amp; HR/Refund manuals.", "Huge variance in size; an extra-long 10-page section exceeds tight context budgets."],
                ["6. Semantic Chunking", "Monitors sentence embedding/lexical shifts.", "Multi-topic transcripts &amp; research PDFs.", "Threshold sensitivity can detach brief exception sentences from parent headers."],
                ["7. Parent-Child", "Embeds small child slices; sends full parent to LLM.", "Complex multi-part answers needing broad context.", "Naive child line split breaks tables unless parent reconstruction includes table headers."],
                ["8. Table-Aware (+ Proposition)", "Detects pipe/HTML tables and keeps header+rows atomic.", "Financial schedules, SKU policies, SLA tables.", "Ensure tables larger than model max context split by repeating the header row per slice."],
            ],
            [0.19, 0.25, 0.24, 0.32],
            styles,
            header_color=NAVY_900,
        )
    )

    story.append(
        callout_box(
            "WHY OPENING ACTUAL CHUNKS IS NON-NEGOTIABLE",
            "<b>Why Table Splits Are Highest Severity:</b> When a table row <code>| Flash Sale Electronics | E-4021 | 14 Days | 10% |</code> "
            "is severed from its column header, the LLM guesses column names incorrectly yet outputs fluent, confident sentences with "
            "<b>confidently wrong numbers</b>. QEs who only read final answers guess blindly on every RAG defect; opening the actual chunks "
            "inside our Web UI <i>RAG Chunking &amp; Retrieval QE</i> tab reveals the exact broken split in 3 seconds.",
            styles,
            kind="danger",
        )
    )

    story.extend(section_header("3.3", "REPO VERIFICATION", "Live Benchmark Results From rag_chunking_audit.py", styles, tag_color=TEAL_700))
    story.append(
        code_block(
            "Observed Output: python rag_evaluations/rag_chunking_audit.py (AWKWARD_POLICY_DOC)",
            '''Strategy          | Chunks | AvgChr | MidCut | TblSplit |  Meta% | Top1Hit | Verdict
------------------------------------------------------------------------------------------------------------
fixed_size        |      8 |  258.2 |      5 |        2 | 100.0% |      NO | HIGH_SEVERITY_DEFECT (Table split from header row)
fixed_overlap     |      9 |  274.0 |      6 |        2 | 100.0% |      NO | HIGH_SEVERITY_DEFECT (Table split from header row)
sentence          |      7 |  293.9 |      0 |        0 | 100.0% |     YES | PASS (Clean boundaries & metadata)
recursive         |     11 |  186.3 |      0 |        2 | 100.0% |     YES | HIGH_SEVERITY_DEFECT (Table split from header row)
heading_section   |      5 |  411.6 |      0 |        0 | 100.0% |     YES | PASS (Clean boundaries & metadata)
table_aware       |      8 |  256.5 |      0 |        0 | 100.0% |     YES | PASS (Clean boundaries & metadata)''',
            styles,
        )
    )
    story.append(PageBreak())
    return story
