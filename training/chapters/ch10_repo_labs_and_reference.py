"""Module 10: Hands-On Repo Labs, Web UI Workbench Guide & Executable Code Archive."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    section_header,
    styled_table,
)
from styles import AMBER_ORANGE, EMERALD_700, NAVY_900, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=10,
            kicker="HANDS-ON LABS & REPO USAGE",
            depth_badge="Applied Practice  |  Repo + Web UI",
            title="Running QE RAG & CSL Labs in the Repository and Web UI",
            subtitle=(
                "Step-by-step hands-on instructions for Trainers and QEs using the upgraded GitHub repository, "
                "all 4 rag_evaluations/ scripts, the interactive Web UI on port 3000, and NubeEra API Gateway."
            ),
            objective_html=(
                "This closing module links every theory and checklist straight back to working Python code and your "
                "hosted Web UI on <code>34.42.242.53:3000</code> (plus GitHub repository "
                "<code>NubeEra-ImranAli/LangChain_Agent_Evaluation_System</code>). Learners run live chunk audits, retrieval "
                "benchmarks, DeepEval RAG metrics, and JSON-LD ontology validators without setup friction."
            ),
            outcomes=[
                "Launch all 4 QE RAG/CSL labs via the Web UI 'DeepEval Evaluations' SSE stream or CLI.",
                "Use the Web UI 'RAG Chunking &amp; Retrieval QE' tab to inspect table splits &amp; similarity thresholds visually.",
                "Audit JSON-LD ontologies &amp; interactive QA checklists inside the 'CSL &amp; QA Checklists' browser tab.",
                "Extend rag_evaluations/sample_docs.py or add custom domain documents cleanly in Python.",
            ],
            styles=styles,
            theme_name="emerald",
        )
    )

    story.extend(section_header("10.1", "LAB DIRECTORY MAP", "New Modules Added to LangChain_Agent_Evaluation_System", styles, tag_color=NAVY_900))
    story.extend(
        styled_table(
            "Table 10.1 — QE Validation Assets Added to Repo & Hosted VM",
            ["File / Endpoint Path", "Role in QE Workflow", "How to Run / Access"],
            [
                ["rag_evaluations/sample_docs.py", "Awkward table doc, V1/V2 freshness pair, prompt injection, CSL ontologies &amp; Cypher cases.", "Loaded automatically by labs &amp; GET /api/rag/samples"],
                ["rag_evaluations/chunking_engine.py", "All 8 chunkers + table-header split &amp; mid-sentence defect detector.", "POST /api/rag/chunk or python rag_evaluations/rag_chunking_audit.py"],
                ["rag_evaluations/retrieval_lab.py", "BM25, Vector Cosine, Hybrid RRF + Hit/Recall/Precision/MRR/nDCG calculators.", "POST /api/rag/retrieve or python rag_evaluations/rag_retrieval_benchmark.py"],
                ["rag_evaluations/csl_validator.py", "JSON-LD ontology dialect, 90%/85% gates, cycle detector &amp; PlainRAG/GraphRAG rules.", "POST /api/csl/validate or python rag_evaluations/csl_ontology_and_cypher_eval.py"],
                ["rag_evaluations/rag_answer_validation.py", "DeepEval 4.2+ Faithfulness (0.90), Relevancy (0.85), Hallucination (0.90), Context metrics.", "Run in Web UI 'DeepEval Evaluations' tab or CLI via .venv/bin/python"],
                ["web/server.py &amp; web/index.html", "Upgraded Web UI adding 'RAG Chunking &amp; Retrieval QE' and 'CSL &amp; QA Checklists' tabs.", "Open Web UI URL on port 3000 (active via systemd langchain-eval-web.service)"],
            ],
            [0.32, 0.36, 0.32],
            styles,
            header_color=NAVY_900,
        )
    )

    story.extend(section_header("10.2", "TRAINER LAB WALKTHROUGH", "4 Sequential Workshop Labs for QE Cohorts", styles, tag_color=TEAL_700))
    story.extend(
        styled_table(
            "Table 10.2 — 4-Step Hands-On Classroom Delivery Plan",
            ["Lab # & Time", "Browser / CLI Exercise", "Learning Outcome Verified"],
            [
                ["Lab A (30 min)", "Open 'RAG Chunking &amp; Retrieval QE' tab -> Load 'Awkward Table Policy' -> Run <code>fixed_size</code> vs <code>table_aware</code>.", "QEs inspect Chunk CHK-03 directly and observe High-Severity orphan table defect vanish cleanly."],
                ["Lab B (35 min)", "Select Query Q2 (E-4021), Q3 (Paraphrase), Q6 (Out-of-Scope) -> Toggle BM25 vs Vector vs Hybrid &amp; adjust Min Score (0.10 -> 0.45).", "QEs measure Hit@K, Recall@K, MRR &amp; prove threshold tuning blocks weak out-of-scope chunks."],
                ["Lab C (40 min)", "Open 'DeepEval Evaluations' tab -> Stream <code>rag_evaluations/rag_answer_validation.py</code> + manual rubric comparison.", "QEs observe DeepEval scoring grounded vs hallucinated claims via NubeEra API Gateway."],
                ["Lab D (35 min)", "Open 'CSL &amp; QA Checklists' -> Load Valid vs Defective Ontology -> Check cycles, 90%/85% gates, PlainRAG rules &amp; Checklist.", "QEs detect reversed Cypher direction, distinguish PlainRAG vs retrieval failure &amp; sign release gate."],
            ],
            [0.16, 0.46, 0.38],
            styles,
            header_color=TEAL_700,
        )
    )

    story.extend(section_header("10.3", "CORE LAB SOURCE", "Complete Reference: rag_evaluations/rag_answer_validation.py", styles, tag_color=AMBER_ORANGE))
    story.append(
        code_block(
            "rag_evaluations/rag_answer_validation.py — Complete Executable Suite",
            '''import os
import sys
from pathlib import Path

os.environ.setdefault("DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE", "600")

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv
from deepeval import evaluate
from deepeval.evaluate import AsyncConfig, CacheConfig, ErrorConfig
from deepeval.metrics import (
    AnswerRelevancyMetric,
    ContextualPrecisionMetric,
    ContextualRecallMetric,
    FaithfulnessMetric,
    HallucinationMetric,
)
from deepeval.test_case import LLMTestCase
from rag_evaluations.sample_docs import UPDATED_POLICY_V2

load_dotenv(REPO_ROOT / ".env")

def main() -> None:
    model_name = os.getenv("OPENAI_MODEL", "auto")
    test_cases = [
        LLMTestCase(
            input="What is the cash refund window and fee for Flash Sale Electronics E-4021?",
            actual_output=(
                "Flash Sale Electronics (SKU E-4021) qualify for a cash refund within a strict "
                "14-day window with a 10% restocking fee, and require Tier-2 Supervisor sign-off after day 14."
            ),
            expected_output="Flash Sale Electronics E-4021 have a 14-day window, 10% restocking fee, and require Tier-2 Supervisor sign-off after day 14.",
            retrieval_context=[UPDATED_POLICY_V2],
            context=[UPDATED_POLICY_V2],
        ),
        LLMTestCase(
            input="What is the cash refund window for Flash Sale Electronics E-4021?",
            actual_output="SKU E-4021 comes with a 90-day full cash refund and free express courier pickup.",
            expected_output="Flash Sale Electronics E-4021 have a 14-day window and a 10% restocking fee.",
            retrieval_context=[UPDATED_POLICY_V2],
            context=[UPDATED_POLICY_V2],
        ),
    ]
    metrics = [
        FaithfulnessMetric(threshold=0.90, model=model_name, include_reason=True),
        AnswerRelevancyMetric(threshold=0.85, model=model_name, include_reason=True),
        HallucinationMetric(threshold=0.90, model=model_name, include_reason=True),
        ContextualPrecisionMetric(threshold=0.80, model=model_name, include_reason=True),
        ContextualRecallMetric(threshold=0.80, model=model_name, include_reason=True),
    ]
    evaluate(
        test_cases=test_cases,
        metrics=metrics,
        async_config=AsyncConfig(run_async=False),
        cache_config=CacheConfig(use_cache=False, write_cache=False),
        error_config=ErrorConfig(ignore_errors=True),
    )

if __name__ == "__main__":
    main()''',
            styles,
        )
    )

    story.append(
        callout_box(
            "MODULAR REBUILD GUARANTEE",
            "Every table, stage card, diagram, and checklist in this manual lives inside <code>training/</code> as modular pure-Python "
            "ReportLab files (zero HTML). Edit any module in <code>training/chapters/</code> and run <code>python build_training_pdf.py</code> "
            "to regenerate <code>QE_RAG_CSL_Validation_Training_Manual.pdf</code> in seconds.",
            styles,
            kind="pass",
        )
    )
    return story
