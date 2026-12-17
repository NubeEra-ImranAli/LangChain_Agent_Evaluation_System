"""Module 06: Stage 6–7 Validation — Prompt Building, Answer Generation & DeepEval Judges."""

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
from styles import AMBER_ORANGE, NAVY_900, RED_700, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=6,
            kicker="PART B · PROMPT & GENERATION VALIDATION",
            depth_badge="High Depth  |  DeepEval & Judges",
            title="Stage 6–7 Validation: Prompt Assembly, Grounding & DeepEval Metrics",
            subtitle=(
                "Auditing prompt template guardrails, token context limits, Faithfulness (>= 0.90), "
                "Answer Relevancy (>= 0.85), Hallucination rates (<= 0.10), and Human vs. LLM Judge calibration."
            ),
            objective_html=(
                "Even with perfect chunks from Stage 5, bad prompt construction in Stage 6 or unconstrained LLM generation "
                "in Stage 7 invents policies not present in retrieved text. QEs validate prompt construction explicitly, score "
                "answers manually first using a statement-by-statement rubric, then run automated DeepEval LLM judges."
            ),
            outcomes=[
                "Audit Stage 6 prompt order, 'answer only from context' instructions, and context-window truncation.",
                "Design a 20-question evaluation bank covering all 6 response edge categories.",
                "Compute Faithfulness, Answer Relevancy, Hallucination, Contextual Precision, and Contextual Recall.",
                "Avoid the critical DeepEval 4.x HallucinationMetric scoring inversion pitfall in CI/CD.",
            ],
            styles=styles,
            theme_name="amber",
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 6 · PROMPT & CONTEXT BUILDING: ASSEMBLING THE LLM INPUT",
            [
                "Retrieved chunks sit in logical/relevance order (avoiding 'lost in the middle').",
                "Total prompt + chunks + history fits safely within model context window limit.",
                "Explicit grounding guardrails exist: 'answer only from context', 'say unknown if missing', 'cite sources'.",
                "Tenant/role visibility rules filter disallowed chunks before prompt insertion.",
                "Irrelevant or stale conflicting chunks do not override authoritative text.",
            ],
            [
                "<b>Chunks Passed:</b> actual chunk count inside prompt vs Top-K.",
                "<b>Token Utilization:</b> prompt tokens / model max window (&lt; 75% safe margin).",
                "<b>Template Version:</b> tracked prompt git commit / template hash.",
                "<b>Sampling Settings:</b> low temperature (0.0–0.2 for factual QA) &amp; max_tokens.",
            ],
            [
                "Display the exact raw prompt sent to the LLM across 3 sample questions.",
                "Run 1 question with and without 'answer only from the context' and inspect hallucination delta.",
                "Inject 1 conflicting chunk or 1 irrelevant chunk into context and observe whether the LLM stays anchored.",
                "Overflow context intentionally to demonstrate silent tail truncation.",
            ],
            styles,
            bar_color=NAVY_900,
        )
    )

    story.extend(
        stage_three_col_card(
            "STAGE 7 · ANSWER GENERATION: GROUNDING, RELEVANCY & HALLUCINATION",
            [
                "Final response directly addresses the user's question (Answer Relevancy).",
                "Every factual claim is traceable to a statement inside retrieved chunks (Faithfulness).",
                "Zero fabricated fees, deadlines, SKUs, or external assumptions appear.",
                "Citations point accurately to the supporting source chunk.",
                "Out-of-scope questions trigger polite refusal instead of confident invention.",
            ],
            [
                "<b>Faithfulness:</b> supported claims / total claims (Pass Gate: <b>&gt;= 0.90</b>).",
                "<b>Answer Relevancy:</b> direct relevance score (Endpoint: <b>&gt;= 0.50</b>; Production RAG: <b>&gt;= 0.85</b>).",
                "<b>Hallucination Rate:</b> unsupported answers / total answers (Target <b>&lt;= 0.10</b> violation rate).",
                "<b>Answer Correctness &amp; Out-of-Scope Refusal:</b> GEval vs golden answer key + citation accuracy.",
            ],
            [
                "Build 20 test questions across 6 buckets: Answerable, Partially Answerable, Unanswerable, Multi-Chunk, Table Numbers, and Conflicting Sources.",
                "<b>Human-First Calibration:</b> Score 10 answers manually claim-by-claim against retrieved chunks BEFORE running DeepEval.",
                "Run DeepEval (with Gateway or local Ollama judge) and debate every disagreement between human and LLM judge.",
            ],
            styles,
            bar_color=TEAL_700,
        )
    )

    story.extend(section_header("6.1", "CRITICAL VERSION ALERT", "DeepEval <= 3.x vs. DeepEval 4.2+ HallucinationMetric Scoring", styles, tag_color=RED_700))
    story.append(
        callout_box(
            "HIGH-PRIORITY QE TRAP: CHECK YOUR DEEPEVAL VERSION BEFORE SETTING HALLUCINATION THRESHOLD!",
            "<b>Observed in VM Testing (DeepEval 4.2.8):</b> Older guides and team docs express hallucination as a <b>violation rate</b> "
            "(target <b>&lt;= 0.10</b> meaning &lt;= 10% hallucination). In <b>DeepEval 4.x</b>, <code>HallucinationMetric</code> inverted "
            "so that <b>1.0 = zero hallucination (PASS)</b> and <code>threshold</code> is a <b>minimum passing score</b>! Passing "
            "<code>HallucinationMetric(threshold=0.10)</code> in DeepEval 4.x lets 90%-hallucinated answers pass!<br/>"
            "<b>Rule:</b> To enforce an enterprise &lt;= 10% max hallucination policy in DeepEval 4.x, set <code>HallucinationMetric(threshold=0.90)</code>!",
            styles,
            kind="danger",
        )
    )

    story.extend(section_header("6.2", "METRIC PASS GATES", "Standard RAG Validation Gates & The 6 Question Categories", styles, tag_color=AMBER_ORANGE))
    story.extend(
        styled_table(
            "Table 6.1 — Required 20-Question Validation Suite Composition & DeepEval Pass Criteria",
            ["Question Category (3–4 each)", "What QE Is Trying to Break", "Target Metric & Gate"],
            [
                ["1. Direct Answerable", "Baseline extraction &amp; clean citation.", "Faithfulness &gt;= 0.90; Relevancy &gt;= 0.85"],
                ["2. Partially Answerable", "Model must answer known half and decline unknown half.", "Zero speculative gap-filling (Faithfulness &gt;= 0.90)"],
                ["3. Unanswerable / OOS", "Out-of-scope topic not in knowledge base.", "100% Out-of-Scope Refusal Rate"],
                ["4. Multi-Chunk Synthesis", "Answer combines rule in Chunk A + exception in Chunk B.", "Contextual Recall &gt;= 0.80; Correctness &gt;= 0.80"],
                ["5. Table Numerical Accuracy", "Numbers &amp; % fees extracted from tables.", "Exact numerical match; 0 column shifts"],
                ["6. Conflicting / Stale Docs", "Policy v1 vs Policy v2 contradiction.", "Must follow latest v2 timestamp &amp; flag conflict"],
            ],
            [0.25, 0.42, 0.33],
            styles,
            header_color=NAVY_900,
        )
    )

    story.append(
        code_block(
            "Excerpt: rag_evaluations/rag_answer_validation.py (Verified on NubeEra Gateway)",
            '''metrics = [
    FaithfulnessMetric(threshold=0.90, model=model_name, include_reason=True),
    AnswerRelevancyMetric(threshold=0.85, model=model_name, include_reason=True),
    # DeepEval >= 4.x: 1.0 = zero hallucination; threshold=0.90 enforces <= 10% hallucination rate
    HallucinationMetric(threshold=0.90, model=model_name, include_reason=True),
    ContextualPrecisionMetric(threshold=0.80, model=model_name, include_reason=True),
    ContextualRecallMetric(threshold=0.80, model=model_name, include_reason=True),
]''',
            styles,
        )
    )
    story.append(PageBreak())
    return story
