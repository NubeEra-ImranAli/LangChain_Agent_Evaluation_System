"""QE Lab 3: RAG Answer Validation via DeepEval Faithfulness, AnswerRelevancy, Hallucination & Context Metrics."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE", "600")

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402
from deepeval import evaluate  # noqa: E402
from deepeval.evaluate import AsyncConfig, CacheConfig, ErrorConfig  # noqa: E402
from deepeval.metrics import (  # noqa: E402
    AnswerRelevancyMetric,
    ContextualPrecisionMetric,
    ContextualRecallMetric,
    FaithfulnessMetric,
    HallucinationMetric,
)
from deepeval.test_case import LLMTestCase  # noqa: E402

from rag_evaluations.sample_docs import UPDATED_POLICY_V2  # noqa: E402

load_dotenv(REPO_ROOT / ".env")


def main() -> None:
    model_name = os.getenv("OPENAI_MODEL", "auto")
    print("=" * 88)
    print(f"QE LAB 3: DEEPEVAL RAG ANSWER VALIDATION SUITE (judge_model={model_name})")
    print("Note: DeepEval 4.x HallucinationMetric uses 1.0=clean pass (threshold=0.90 enforces <=10% hallucination)")
    print("=" * 88)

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
            actual_output=(
                "SKU E-4021 comes with a 90-day full cash refund and free express courier pickup."
            ),
            expected_output="Flash Sale Electronics E-4021 have a 14-day window and a 10% restocking fee.",
            retrieval_context=[UPDATED_POLICY_V2],
            context=[UPDATED_POLICY_V2],
        ),
    ]

    metrics = [
        FaithfulnessMetric(threshold=0.90, model=model_name, include_reason=True),
        AnswerRelevancyMetric(threshold=0.85, model=model_name, include_reason=True),
        # In DeepEval >=4.x, 1.0 means zero hallucinations; threshold=0.90 corresponds to <=0.10 violation rate.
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
    main()
