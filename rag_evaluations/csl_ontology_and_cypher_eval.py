"""QE Lab 4: CSL Ontology Quality Audit (90%/85% Thresholds), Retriever Evidence Check & Cypher GEval."""

from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402
from deepeval import evaluate  # noqa: E402
from deepeval.evaluate import AsyncConfig, CacheConfig  # noqa: E402
from deepeval.metrics import GEval  # noqa: E402
from deepeval.test_case import LLMTestCase, SingleTurnParams  # noqa: E402

from rag_evaluations.csl_validator import evaluate_retriever_evidence, validate_ontology  # noqa: E402
from rag_evaluations.sample_docs import (  # noqa: E402
    CSL_CYPHER_CASES,
    CSL_RETRIEVER_MODE_CASES,
    DEFECTIVE_ONTOLOGY_JSONLD,
    VALID_ONTOLOGY_JSONLD,
)

load_dotenv(REPO_ROOT / ".env")


def main() -> None:
    print("=" * 88)
    print("QE LAB 4: CSL ONTOLOGY, RETRIEVER MODE EVIDENCE & CYPHER CORRECTNESS LAB")
    print("=" * 88)

    print("\n1) JSON-LD Ontology Validation Audit (Thresholds: Entity>=90%, Attribute>=85%):")
    for ont in (VALID_ONTOLOGY_JSONLD, DEFECTIVE_ONTOLOGY_JSONLD):
        res = validate_ontology(ont)
        print(
            f"   Ontology: {res['ontology_name']} | Entity={res['entity_coverage_pct']}% | "
            f"Attr={res['attribute_coverage_pct']}% | RelDensity={res['relationship_density']} | "
            f"PublishReady={res['ready_to_publish']}"
        )
        for d in res["defects"]:
            print(f"      - DEFECT: {d}")

    print("\n2) Retriever Mode Evidence Verification (PlainRAG vs GraphRAG vs HybridRAG):")
    for case in CSL_RETRIEVER_MODE_CASES:
        ver = evaluate_retriever_evidence(case)
        print(f"   [{ver['status']}] {ver['case']}: {ver['explanation']}")

    model_name = os.getenv("OPENAI_MODEL", "auto")
    print(f"\n3) Cypher Semantic Query Validation via DeepEval GEval (judge_model={model_name}):")
    cypher_judge = GEval(
        name="Cypher Semantic Correctness",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        evaluation_steps=[
            "Check whether the generated Cypher query matches schema direction (Customer)-[:PLACES]->(Order)-[:CONTAINS]->(Product).",
            "Verify that node labels, relationship direction arrows, filters, and RETURN fields accurately answer the business question.",
            "Give score <= 0.3 if a relationship arrow points the wrong way or uses nonexistent labels.",
        ],
        threshold=0.75,
        model=model_name,
    )
    tcs = [
        LLMTestCase(input=c["question"], actual_output=c["cypher"])
        for c in CSL_CYPHER_CASES
    ]
    evaluate(
        test_cases=tcs,
        metrics=[cypher_judge],
        async_config=AsyncConfig(run_async=False),
        cache_config=CacheConfig(use_cache=False, write_cache=False),
    )


if __name__ == "__main__":
    main()
