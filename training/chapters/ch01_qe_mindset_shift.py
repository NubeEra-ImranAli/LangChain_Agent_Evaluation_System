"""Module 01: The QE Mindset Shift — Deterministic Testing vs. Probabilistic RAG Validation."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph, Spacer

from components import (
    CONTENT_WIDTH,
    callout_box,
    chapter_opener,
    do_avoid_pair,
    section_header,
    styled_table,
)
from diagrams import mindset_shift_diagram
from styles import AMBER_ORANGE, NAVY_700, NAVY_900, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=1,
            kicker="THE QE MINDSET FOR AI",
            depth_badge="Foundation  |  All QE Roles",
            title="From Deterministic Assertions to Probabilistic RAG Validation",
            subtitle=(
                "Why traditional pass/fail string equality breaks on Generative AI, how Quality Engineers "
                "separate retrieval failures from generation failures, and how to anchor every defect to evidence."
            ),
            objective_html=(
                "Software Quality Engineers entering AI testing must unlearn one deeply rooted habit: expecting identical "
                "inputs to produce byte-for-byte identical outputs. An LLM or Retrieval-Augmented Generation (RAG) system "
                "combines probabilistic retrieval rankings with non-deterministic token sampling. Fluent, polite English "
                "can still carry a fatal factual hallucination. This module installs the mental model behind AI QE."
            ),
            outcomes=[
                "Contrast deterministic unit assertions (==) against probabilistic distribution thresholds (0.0 to 1.0).",
                "Separate failures across Ingestion, Chunking, Retrieval, Prompt Construction, and LLM Generation.",
                "Apply the golden root-cause tracing rule: trace backwards from Stage 7 -> Stage 1 and log exact evidence.",
                "Recognize why 'fluent but ungrounded' answers represent higher business risk than crashes.",
            ],
            styles=styles,
            theme_name="navy",
        )
    )

    story.append(mindset_shift_diagram(width=CONTENT_WIDTH, height=132))
    story.append(Spacer(1, 10))

    story.extend(section_header("1.1", "PARADIGM SHIFT", "Deterministic Testing vs. Probabilistic Validation", styles, tag_color=NAVY_700))
    story.append(
        Paragraph(
            "In classical API QA, sending <code>GET /orders/123</code> returns JSON that is either strictly valid or invalid. "
            "By contrast, asking a RAG assistant <i>'What is the cash refund deadline for E-4021?'</i> involves semantic similarity "
            "ranking, token-window assembly, and temperature-governed wording. One valid phrasing says <i>'14 calendar days'</i> while "
            "an equally valid phrasing says <i>'two weeks from purchase date.'</i> Exact equality checks trigger false failures, "
            "whereas blind human 'vibe checks' miss subtle policy fabrications.",
            styles["body"],
        )
    )

    story.extend(
        styled_table(
            "Table 1.1 — Classical Software QA vs. AI / RAG Quality Engineering",
            ["Testing Dimension", "Traditional Software QA", "AI / LLM & RAG QE Perspective"],
            [
                ["Expected Output", "Exact value, schema, or HTTP status code.", "Range of semantically equivalent, grounded statements."],
                ["Failure Manifestation", "Stack trace, exception, 500 error, UI crash.", "Fluent, grammatical sentence citing a wrong fee or stale policy."],
                ["Pass / Fail Oracle", "assert actual == expected (Boolean).", "Metric score >= Gate (e.g., Faithfulness >= 0.90, Relevancy >= 0.85)."],
                ["Reproducibility", "Single run proves behavior reliably.", "Requires N-repeat consistency runs (e.g., 5x) &amp; seed controls."],
                ["Defect Triage Scope", "Check API payload or database row.", "Inspect chunks returned, prompt built, citations &amp; judge trace."],
            ],
            [0.20, 0.36, 0.44],
            styles,
            header_color=NAVY_900,
        )
    )

    story.extend(section_header("1.2", "FAULT ISOLATION", "Separating Retrieval Failure from Generation Failure", styles, tag_color=AMBER_ORANGE))
    story.append(
        Paragraph(
            "The single most common mistake new QEs make is reporting <i>'The LLM gave a wrong answer'</i> without inspecting what chunks "
            "the retriever fed into the prompt. Without opening the retrieved context, nobody knows whether to assign the defect to "
            "Data Engineering (bad chunking/missing document), Search/ML (embedding/Top-K failure), or Prompt Engineering (LLM ignored context).",
            styles["body"],
        )
    )

    story.extend(
        styled_table(
            "Table 1.2 — The 4-Bucket Root-Cause Diagnosis Matrix for Wrong RAG Answers",
            ["What Actually Happened Under the Hood", "True Failing Stage", "QE Classification & Evidence to Attach"],
            [
                ["PDF table split mid-row during ingestion; LLM saw $0 fee next to E-4021 row.", "Stage 1–2 (Parsing / Chunking)", "Chunking Defect — Attach raw chunk showing missing table header row."],
                ["Relevant policy existed cleanly in index, but Top-K=3 returned unrelated chunks.", "Stage 3–5 (Embedding / Retrieval)", "Retrieval Failure — Attach query + Top-K IDs vs expected golden chunk IDs."],
                ["Correct chunk was retrieved &amp; placed in prompt, but prompt lacked 'answer only from context'.", "Stage 6 (Prompt Building)", "Prompt Construction Defect — Attach assembled system + context prompt."],
                ["Correct chunk was in prompt with strict rules, yet LLM invented '90-day free courier pickup'.", "Stage 7 (Answer Generation)", "Hallucination / Faithfulness Failure — Fail DeepEval Faithfulness (&lt;0.90)."],
            ],
            [0.42, 0.24, 0.34],
            styles,
            header_color=TEAL_700,
        )
    )

    story.append(
        callout_box(
            "GOLDEN QE TRIAGE RULE",
            "<b>Every numbered stage in the RAG &amp; CSL pipeline is a place where a fault can start.</b> Whenever an answer is wrong "
            "or incomplete, trace backwards through the stages (7 -> 6 -> 5 -> 4 -> 3 -> 2 -> 1), name the <b>earliest stage</b> that "
            "failed, and attach the raw evidence (the broken chunk, the Top-K list, the assembled prompt, or the Cypher query).",
            styles,
            kind="warn",
        )
    )

    story.append(
        do_avoid_pair(
            "First-Principles AI Quality Engineering Habits",
            [
                "Always inspect retrieved chunks and metadata <b>before</b> blaming the language model.",
                "Require three quantitative evidence artifacts per bug: Input Query, Retrieved Chunks, and Ground-Truth Context.",
                "Treat fluent confident numbers outside retrieved context as <b>Critical / High Severity</b> defects.",
            ],
            [
                "Never rely on 'looks right' casual visual reading during sign-off reviews.",
                "Never test RAG only with happy-path short prompts that match keyword phrasing verbatim.",
                "Never judge RAG faithfulness against the generated SQL/Cypher query instead of the retrieved context itself.",
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
