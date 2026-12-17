"""Module 05: Stage 5 Validation — Retrieval Quality, IR Metrics Math & Benchmarks."""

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
from styles import AMBER_ORANGE, EMERALD_700, NAVY_900, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=5,
            kicker="PART B · RETRIEVAL QUALITY VALIDATION",
            depth_badge="High Depth  |  IR Metrics & Top-K",
            title="Stage 5 Validation: Top-K Tuning, IR Metrics Math & Search Benchmarks",
            subtitle=(
                "Mastering Hit Rate@K, Recall@K, Precision@K, MRR, nDCG@K, MAP, and Similarity Threshold sweeps "
                "across Vector, BM25 Keyword, and Hybrid RRF search engines."
            ),
            objective_html=(
                "Stage 5 is the bridge between static data storage and LLM reasoning. If retrieval drops key evidence or drowns "
                "the prompt with 15 noisy paragraphs, Stage 7 Generation will inevitably fail or guess. QEs quantify Stage 5 "
                "objectively using standard Information Retrieval (IR) metrics before touching LLM answer judges."
            ),
            outcomes=[
                "Compute Hit Rate@K, Recall@K, Precision@K, MRR, MAP, and nDCG@K by hand and in Python.",
                "Build a balanced 30-question retrieval benchmark across Direct, Reworded, Multi-Part, Exact-Code, and Out-of-Scope categories.",
                "Explain when BM25 Keyword beats Dense Vector search (exact SKUs like E-4021) vs when Vector beats BM25 (paraphrases).",
                "Tune Top-K (3 vs 5 vs 10) and min_score similarity thresholds so out-of-scope questions return 0 weak matches.",
            ],
            styles=styles,
            theme_name="indigo",
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 5 · RETRIEVAL: FINDING THE RIGHT CHUNKS FOR EVERY QUESTION",
            [
                "The ground-truth chunk(s) appear inside the returned Top-K window.",
                "Irrelevant distraction chunks are minimized (high Precision@K).",
                "Reworded &amp; synonym phrasings recover the exact same golden policy chunk.",
                "Out-of-scope questions return zero weak chunks when similarity threshold is applied.",
                "Search mode matches query profile (BM25 for exact codes, Vector for meaning, Hybrid for both).",
            ],
            [
                "<b>Hit Rate@K:</b> 1 if any expected chunk is in top K, else 0.",
                "<b>Recall@K:</b> matched golden chunks / total golden chunks.",
                "<b>Precision@K:</b> matched golden chunks / K returned chunks.",
                "<b>MRR &amp; nDCG@K:</b> rewards ranking the right chunk #1 rather than #5.",
                "<b>Context Precision/Recall + Top-K / Latency:</b> retrieval speed &amp; threshold cutoff.",
            ],
            [
                "Prepare 30 queries with labeled golden chunk IDs: direct, reworded, multi-part, exact SKU, and out-of-scope.",
                "Run K = 3, 5, 10 and tabulate Recall@K vs Precision@K trade-offs.",
                "Compare Vector vs BM25 vs Hybrid on exact code 'E-4021' vs paraphrase queries.",
                "Sweep min_score threshold upward to block weak matches on out-of-scope queries.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.extend(section_header("5.1", "WORKED MATH EXAMPLE", "Hand-Calculating Every IR Retrieval Metric (K = 5)", styles, tag_color=TEAL_700))
    story.append(
        callout_box(
            "STEP-BY-STEP WORKED CALCULATION (FROM TRAINING REFERENCE GUIDE PAGE 3)",
            "Suppose for a multi-part query, the <b>Expected Golden Chunks = {C2, C4}</b> (2 required chunks), and the retriever returns "
            "<b>Top-5 IDs = [C7, C2, C9, C4, C1]</b> in rank order (Ranks 1..5):<br/><br/>"
            "• <b>Hit Rate@5</b> = <b>1.0</b> (at least one expected chunk appeared in top 5).<br/>"
            "• <b>Recall@5</b> = 2 found / 2 expected = <b>1.0</b> (both C2 and C4 were successfully retrieved).<br/>"
            "• <b>Precision@5</b> = 2 relevant / 5 returned = <b>0.40</b> (60% of slots are irrelevant noise: C7, C9, C1).<br/>"
            "• <b>Reciprocal Rank (RR)</b> = 1 / rank_of_first_match = 1 / 2 = <b>0.50</b> (first hit C2 sat at Rank #2, not #1).<br/>"
            "• <b>nDCG@5</b> = (1/log2(2+1) + 1/log2(4+1)) / (1/log2(2) + 1/log2(3)) = <b>0.6509</b> (penalized vs ideal Ranks 1 &amp; 2).",
            styles,
            kind="pass",
        )
    )

    story.extend(
        styled_table(
            "Table 5.1 — Retrieval Mode Comparison & Threshold Tuning Trade-offs",
            ["Mode / Parameter", "Strengths", "Blind Spots / Risks", "QE Recommended Gate"],
            [
                ["BM25 (Keyword)", "Exact match excellence on SKUs ('E-4021'), policy IDs, error codes.", "Fails when users paraphrase without shared keywords ('money back' vs 'refund').", "Always include in Hybrid stack for enterprise docs."],
                ["Dense Vector", "Matches paraphrases, concepts &amp; synonyms without exact keyword overlap.", "Blurs rare IDs/codes; negation phrases share high vector similarity.", "Verify similarity gap between true hit &amp; out-of-scope &gt;= 0.15."],
                ["Hybrid (BM25 + Vector)", "Fuses exact SKU precision with semantic recall via RRF.", "Can amplify weak noise if min_score floor is 0.0.", "Pair Hybrid RRF with calibrated min_score &amp; reranker."],
                ["Top-K Setting", "Higher K improves Recall@K for multi-hop questions.", "Lower Precision@K; higher token cost &amp; 'lost in the middle' prompt drift.", "Sweep K=3, 5, 10; pick smallest K achieving Recall &gt;= 0.90."],
            ],
            [0.20, 0.27, 0.27, 0.26],
            styles,
            header_color=NAVY_900,
        )
    )

    story.append(
        code_block(
            "Observed Threshold Calibration Output (rag_evaluations/rag_retrieval_benchmark.py)",
            '''4) Out-of-Scope Threshold Calibration (Q6: 'employee parental leave policy in Germany'):
   min_score=0.10 -> returned=['C8', 'C5', 'C6'] | FAIL (Leaked 3 weak chunks)
   min_score=0.25 -> returned=['C8', 'C5']       | FAIL (Leaked 2 weak chunks)
   min_score=0.45 -> returned=[]                 | PASS (Cleanly Abstained)''',
            styles,
        )
    )
    story.append(PageBreak())
    return story
