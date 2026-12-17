"""Module 02: End-to-End 7-Stage RAG & 3-Stage CSL Architecture + Role Depth Matrix."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph, Spacer

from components import (
    CONTENT_WIDTH,
    callout_box,
    chapter_opener,
    section_header,
    styled_table,
)
from diagrams import rag_and_csl_master_workflow_diagram
from styles import AMBER_ORANGE, NAVY_900, TEAL_700


def build_chapter(styles: dict, _assets_dir: Path) -> list:
    story = []
    story.extend(
        chapter_opener(
            chapter_num=2,
            kicker="SYSTEM ARCHITECTURE & CURRICULUM MAP",
            depth_badge="Core Map  |  RAG + CSL + Agentic AI",
            title="End-to-End RAG & CSL Workflows and QE Training Depth Matrix",
            subtitle=(
                "Unified visual blueprint across offline document preparation (Stages 1–4), online query answering "
                "(Stages 5–7), Calibo Semantic Layer (CSL) knowledge graphs, and required QE skill depths."
            ),
            objective_html=(
                "Before touching individual metrics, a QE team must agree on a shared architecture diagram. Whether evaluating "
                "enterprise Calibo Semantic Layer (CSL) knowledge graphs, Databricks Unity Catalog/Snowflake RAG lakes, or "
                "our repository's LangChain Agent + DeepEval stack, every validation activity maps to one exact stage below."
            ),
            outcomes=[
                "Trace data across Part A (Parsing -> Chunking -> Embedding -> Indexing) and Part B (Retrieval -> Prompt -> Generation).",
                "Distinguish Structured RAG (tables/schemas), Unstructured RAG (PDFs), Hybrid RAG, Agentic RAG, and Corrective RAG.",
                "Map CSL (Ontology -> Mapping &amp; Loading -> Query &amp; Answer) onto enterprise Knowledge Graph testing.",
                "Use the Depth Matrix (Low / Medium / High / Critical) to plan onboarding for QEs joining automation.",
            ],
            styles=styles,
            theme_name="teal",
        )
    )

    story.append(rag_and_csl_master_workflow_diagram(width=CONTENT_WIDTH, height=264))
    story.append(Spacer(1, 10))

    story.extend(section_header("2.1", "RAG TAXONOMY", "5 Enterprise RAG Patterns Every QE Must Recognize", styles, tag_color=NAVY_900))
    story.extend(
        styled_table(
            "Table 2.1 — Types of RAG & What Changes in QE Validation",
            ["RAG Pattern", "Source Material & Mechanism", "Primary QE Validation Risk"],
            [
                ["Unstructured RAG", "PDFs, Word docs, policies split into chunks &amp; vector-indexed.", "Mid-sentence cuts, table headers torn off, stale policy v1 leaking."],
                ["Structured / Text-to-SQL", "Database tables &amp; schemas indexed (no prose to chunk); generates SQL/Cypher.", "Wrong JOIN keys, wrong relationship direction, schema drift after column renames."],
                ["Hybrid RAG", "Combines dense vector search + sparse BM25 + Knowledge Graph triples.", "Mode mismatch between document evidence &amp; structured row totals."],
                ["Agentic RAG", "LangChain/CrewAI agent routes queries dynamically across tools &amp; retrievers.", "Wrong tool routing, missing parameters, redundant loops (StepEfficiency)."],
                ["Corrective RAG (CRAG)", "Self-evaluates retrieved chunks; triggers web/fallback lookup if weak.", "Threshold miscalibration causing silent fallback hallucinations."],
            ],
            [0.22, 0.40, 0.38],
            styles,
            header_color=NAVY_900,
        )
    )

    story.extend(section_header("2.2", "TRAINING NEEDS BY ROLE", "QE Depth Matrix Across CSL, RAG, and Agentic AI", styles, tag_color=AMBER_ORANGE))
    story.append(
        Paragraph(
            "In enterprise delivery programs (such as Altimetrik's CSL &amp; RAG automation teams), <b>Depth</b> measures what "
            "a QE must master to <i>maintain and extend automated test suites independently</i> — not merely click Run:",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 2.2 — QE Mastery Depth Matrix (CSL + RAG + Agentic AI)",
            ["Track & Component", "Core Validation Focus", "Tools & Technical Skills", "Depth"],
            [
                ["CSL: Ontology Creation", "Classes, triples, 4 creation routes (system, upload, generate, dict).", "JSON-LD syntax vs product dialect.", "Medium"],
                ["CSL: Ontology Validation", "Entity coverage (&gt;=90%), Attr coverage (&gt;=85%), Rel density.", "Apache Jena / RDF / OWL 2 Primer.", "Medium"],
                ["CSL: Data Ingestion", "Structured vs unstructured branches; filehash &amp; run_id lineage.", "Databricks Unity Catalog, S3, cluster.", "High"],
                ["CSL: Semantic Query", "PlainRAG vs GraphRAG vs HybridRAG evidence tabs &amp; Neo4j Cypher.", "Cypher reading clinic &amp; graph model.", "High"],
                ["RAG Fundamentals", "Retrieval -&gt; Context -&gt; Generation; structured vs unstructured.", "Chunking, Embeddings, Context Window.", "Critical"],
                ["RAG Storage & Lakes", "Object storage -&gt; Lakehouse table -&gt; Catalog -&gt; Vector index.", "Snowflake Cortex Search/Analyst, Unity.", "High"],
                ["RAG Answer Validation", "Faithfulness, Relevancy, Hallucination why fluent answers still fail.", "DeepEval, Ollama / OpenAI Gateway.", "High"],
                ["Agentic AI Execution", "LangChain/CrewAI routing, chain/tool/prompt structure &amp; K8s.", "LangChain, Git/GitHub, K8s pods/RBAC.", "High"],
            ],
            [0.23, 0.37, 0.28, 0.12],
            styles,
            header_color=TEAL_700,
        )
    )

    story.append(
        callout_box(
            "PREREQUISITE SEQUENCING RULE FOR TRAINERS",
            "<b>RAG Fundamentals come BEFORE any tool or DeepEval UI training.</b> QEs who skip Stages 1–5 cannot interpret "
            "why a DeepEval <code>FaithfulnessMetric</code> score dropped: they will blame DeepEval or the LLM judge instead "
            "of inspecting chunking boundaries, stale storage versions, or Top-K thresholds.",
            styles,
            kind="info",
        )
    )
    story.append(PageBreak())
    return story
