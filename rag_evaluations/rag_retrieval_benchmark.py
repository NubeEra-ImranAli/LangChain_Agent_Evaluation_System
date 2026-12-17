"""QE Lab 2: Retrieval & Embedding Benchmark (Vector vs BM25 Keyword vs Hybrid + Negation Trap)."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from rag_evaluations.retrieval_lab import (  # noqa: E402
    compute_ir_metrics,
    cosine_lexical_similarity,
    retrieve_chunks,
)
from rag_evaluations.sample_docs import (  # noqa: E402
    RETRIEVAL_BENCHMARK_QUERIES,
    RETRIEVAL_CHUNKS,
    SIMILARITY_DIAGNOSTIC_PAIRS,
)


def main() -> None:
    print("=" * 88)
    print("QE LAB 2: EMBEDDING SIMILARITY & RETRIEVAL METRICS (BM25 vs VECTOR vs HYBRID)")
    print("=" * 88)

    # 1. Verify exact worked example from QE Training Reference
    worked = compute_ir_metrics(expected_ids=["C2", "C4"], returned_ids=["C7", "C2", "C9", "C4", "C1"], k=5)
    print("\n1) Worked Calculation Verification (Expected=[C2, C4], Returned=[C7, C2, C9, C4, C1]):")
    print(f"   Hit@5={worked['hit_rate']} | Recall@5={worked['recall']} | Precision@5={worked['precision']} | MRR={worked['mrr']} | nDCG@5={worked['ndcg']}")

    # 2. Embedding / Similarity diagnostic pairs including Negation Trap
    print("\n2) Similarity Pair Diagnostic (Highlighting Lexical Negation Trap):")
    for kind, s1, s2 in SIMILARITY_DIAGNOSTIC_PAIRS:
        sim = cosine_lexical_similarity(s1, s2)
        flag = "  <-- WARNING: High overlap despite opposite policy meaning!" if kind == "Negation Trap" else ""
        print(f"   [{kind:<13}] sim={sim:.4f} | '{s1}' vs '{s2}'{flag}")

    # 3. Compare BM25 vs Vector vs Hybrid across benchmark queries at K=3
    chunks = [{"id": c["id"], "text": c["text"], "metadata": {"section": c["section"]}} for c in RETRIEVAL_CHUNKS]
    print("\n3) Retrieval Strategy Comparison at K=3 (min_score=0.18 to block out-of-scope weak matches):")
    for mode in ("bm25", "vector", "hybrid"):
        totals = {"hit_rate": 0.0, "recall": 0.0, "precision": 0.0, "mrr": 0.0, "ndcg": 0.0}
        print(f"\n   -- Mode: {mode.upper()} --")
        for item in RETRIEVAL_BENCHMARK_QUERIES:
            min_s = 0.25 if mode == "bm25" else 0.18
            res = retrieve_chunks(item["query"], chunks, mode=mode, top_k=3, min_score=min_s)
            ret_ids = [r["id"] for r in res]
            m = compute_ir_metrics(item["expected_ids"], ret_ids, k=3)
            for k_name in totals:
                totals[k_name] += m[k_name]
            print(f"   {item['id']} ({item['category']:<17}) -> returned={ret_ids} expected={item['expected_ids']} | MRR={m['mrr']:.2f} Rec={m['recall']:.2f}")
        n = len(RETRIEVAL_BENCHMARK_QUERIES)
        print(
            f"   AVG ({mode.upper()}): Hit@3={totals['hit_rate']/n:.3f} | Recall@3={totals['recall']/n:.3f} | "
            f"Prec@3={totals['precision']/n:.3f} | MRR={totals['mrr']/n:.3f} | nDCG@3={totals['ndcg']/n:.3f}"
        )

    # 4. Similarity threshold sweep on Out-of-Scope Q6 (stopping weak matches cleanly)
    oos = RETRIEVAL_BENCHMARK_QUERIES[-1]
    print("\n4) Out-of-Scope Threshold Calibration (Q6 -> Hybrid):")
    for thr in (0.10, 0.25, 0.45):
        res = retrieve_chunks(oos["query"], chunks, mode="hybrid", top_k=3, min_score=thr)
        ret_ids = [r["id"] for r in res]
        verdict = "PASS (Cleanly Abstained)" if not ret_ids else f"FAIL (Leaked {len(ret_ids)} weak chunks)"
        print(f"   min_score={thr:.2f} -> returned={ret_ids} | {verdict}")


if __name__ == "__main__":
    main()
