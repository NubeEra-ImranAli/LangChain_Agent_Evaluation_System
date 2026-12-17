"""Module 04: Stage 3–4 Validation — Embeddings, Storage Lakes & Vector Indexing."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    section_header,
    stage_three_col_card,
    styled_table,
)
from styles import AMBER_ORANGE, NAVY_900, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=4,
            kicker="PART A · EMBEDDINGS & INDEXING QA",
            depth_badge="High Depth  |  Vectors & Lakehouse",
            title="Stage 3–4 Validation: Embeddings, Data Lakes, Freshness & Vector Indexing",
            subtitle=(
                "Catching embedding negation blind spots, metric mismatches (Cosine vs. Dot Product vs. Euclidean), "
                "Databricks Unity Catalog / S3 lineage gaps, HNSW approximation loss, and RBAC permission leaks."
            ),
            objective_html=(
                "Clean chunks fail silently if Stage 3 maps opposites like <i>'refund allowed'</i> and <i>'refund not allowed'</i> "
                "to near-identical vector coordinates, or if Stage 4 serves yesterday's deleted policy from a stale vector index. "
                "QEs validate representation quality, index integrity, freshness SLAs, and access filters."
            ),
            outcomes=[
                "Test paraphrase, synonym, abbreviation, and negation pairs on embedding similarity scores.",
                "Spot embedding metric mismatches and index/query model-consistency failures.",
                "Trace a single document end-to-end: Source -> Object Storage -> Lakehouse Table -> Catalog -> Vector Index.",
                "Verify metadata RBAC filtering, incremental updates, deletes, and HNSW vs exact search overlap.",
            ],
            styles=styles,
            theme_name="navy",
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 3 · EMBEDDING: CONVERTING CHUNKS INTO SEMANTIC VECTORS",
            [
                "Every chunk produces a non-empty fixed-dimension float vector.",
                "Paraphrases score high similarity; unrelated sentences score low.",
                "Repeated embedding of identical text yields identical vectors (deterministic).",
                "Domain jargon, SKUs ('E-4021'), abbreviations, and negations are preserved.",
                "Query-time embedding model matches ingestion-time model version exactly.",
            ],
            [
                "<b>Model &amp; Dimension:</b> exact model string &amp; vector length (e.g., 1536 / 3072).",
                "<b>Embedded Completeness:</b> embedded chunks / total chunks (100%).",
                "<b>Cosine Similarity Separation:</b> paraphrase pairs vs unrelated pairs delta.",
                "<b>Negation Sensitivity:</b> flag when opposite policy rules exceed 0.70 similarity.",
            ],
            [
                "Show a live table of 5 sentence pairs: Paraphrase, Synonym, Abbreviation, Negation Trap ('refund allowed' vs 'refund not allowed'), and Unrelated.",
                "Run those pairs on small/general vs domain models and compare separation margins.",
                "Demonstrate why cosine similarity treats 'not allowed' dangerously close to 'allowed' unless hybrid reranking/negation tests exist.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 4 · INDEXING & STORAGE: VECTOR DB, LAKEHOUSE & FRESHNESS",
            [
                "Stored vector count matches chunk count cleanly (no silent drop during upsert).",
                "Metadata filters (department, date, document_type, tenant) restrict candidates accurately.",
                "Added, modified, and deleted documents reflect inside search within freshness SLA.",
                "Approximate Nearest Neighbor (HNSW) matches exact brute-force top results acceptably.",
                "Enterprise RBAC permissions block unauthorized users from restricted chunks.",
            ],
            [
                "<b>Count Reconciliation:</b> vector count == chunk count + lineage (filehash, run_id).",
                "<b>Distance Metric Match:</b> index metric (Cosine / Dot / L2) matches model training.",
                "<b>Filter Accuracy:</b> 0 leaks across filtered categories or user RBAC scopes.",
                "<b>Freshness SLA:</b> time from source edit/delete until search index reflects change.",
                "<b>Exact vs HNSW Overlap@K:</b> share of exact top-K also found by approximate index.",
            ],
            [
                "Walk 1 record: Source System -> Object Storage (S3) -> Lakehouse Table (Unity Catalog) -> Vector Index.",
                "Add a document, edit 1 fee, delete Policy v1, and re-run the same query after each operation to expose staleness.",
                "Run the same question as Admin vs Restricted User to verify metadata permission filtering.",
            ],
            styles,
            bar_color=TEAL_700,
        )
    )

    story.extend(section_header("4.1", "EMBEDDING PITFALLS", "Sparse (BM25), Dense & Hybrid Embeddings + Distance Metrics", styles, tag_color=AMBER_ORANGE))
    story.extend(
        styled_table(
            "Table 4.1 — Critical Embedding & Index Failure Modes Audited by QEs",
            ["Failure Mode", "What Breaks in Production", "How QE Reproduces & Catches It"],
            [
                ["Negation Blindness", "'Refund allowed within 30d' and 'Refund not allowed after 30d' share 85% vocabulary.", "Run Negation Trap pair check in rag_retrieval_benchmark.py (observed sim=0.7044)."],
                ["Exact-Code / SKU Loss", "Dense embeddings smear product IDs like 'E-4021' toward generic electronics chunks.", "Include exact code queries ('What is E-4021?') in benchmark and mandate Hybrid BM25+Vector."],
                ["Model-Consistency Drift", "Ingestion embedded with v3-large (3072d), query upgraded to different/smaller model.", "Verify run_id &amp; embedding_model tag match in vector collection metadata on every release."],
                ["Metric Mismatch", "Normalized embeddings indexed with L2 / non-normalized summed with wrong Dot Product.", "Compare Exact Cosine vs Index Top-K; flag score inversion or NaN distances."],
                ["Stale Index Ghost", "Updated doc written to S3, but deleted/old vector chunks still live in store.", "Change one figure in Staging v2, delete v1, and assert v1 figure never retrieves."],
            ],
            [0.21, 0.39, 0.40],
            styles,
            header_color=NAVY_900,
        )
    )

    story.append(
        code_block(
            "Observed Diagnostic: Negation Trap & Similarity Pairs (rag_evaluations/rag_retrieval_benchmark.py)",
            '''[Paraphrase   ] sim=0.2077 | 'How do I reset my password?' vs 'Steps to change a forgotten password'
[Synonym      ] sim=0.1563 | 'Eligibility window for product return' vs 'How many days to send an item back for money back'
[Abbreviation ] sim=0.1137 | 'SLA latency in RAG' vs 'Service Level Agreement response time in Retrieval-Augmented Generation'
[Negation Trap] sim=0.7044 | 'Refund allowed within 30 days' vs 'Refund not allowed after 30 days'  <-- HIGH OVERLAP OPPOSITE!
[Unrelated    ] sim=0.0000 | 'Flash sale electronics SKU E-4021 fee' vs 'Quarterly weather forecast for northern mountains' ''',
            styles,
        )
    )

    story.append(
        callout_box(
            "QE ACTION ITEM: FRESHNESS & RBAC TEST CASES ARE MANDATORY",
            "Always maintain three non-functional test scenarios in your regression pack: (1) <b>Update-in-Place</b> (verify old price/date "
            "vanishes), (2) <b>Hard Delete</b> (deleted doc returns zero hits), and (3) <b>Unauthorized Role Query</b> (user without clearance "
            "receives <i>access restricted / out of scope</i> rather than leaked executive text).",
            styles,
            kind="tip",
        )
    )
    story.append(PageBreak())
    return story
