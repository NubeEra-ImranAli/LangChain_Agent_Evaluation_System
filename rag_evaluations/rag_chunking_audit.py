"""QE Lab 1: Compare all 8 chunking strategies on AWKWARD_POLICY_DOC & audit table header integrity."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from rag_evaluations.chunking_engine import audit_chunks, chunk_document  # noqa: E402
from rag_evaluations.retrieval_lab import retrieve_chunks  # noqa: E402
from rag_evaluations.sample_docs import AWKWARD_POLICY_DOC  # noqa: E402


STRATEGIES = [
    "fixed_size",
    "fixed_overlap",
    "sentence",
    "recursive",
    "heading_section",
    "semantic",
    "parent_child",
    "table_aware",
]


def main() -> None:
    print("=" * 88)
    print("QE LAB 1: DATA CHUNKING & BOUNDARY VALIDATION AUDIT (AWKWARD TABLE POLICY DOC)")
    print("=" * 88)
    test_query = "What is the restocking fee and cash refund window for Flash Sale Electronics E-4021?"
    print(f"Probe Query: {test_query}\n")

    header = f"{'Strategy':<17} | {'Chunks':>6} | {'AvgChr':>6} | {'MidCut':>6} | {'TblSplit':>8} | {'Meta%':>6} | {'Top1Hit':>7} | Verdict"
    print(header)
    print("-" * len(header) + "-" * 24)

    for strat in STRATEGIES:
        chunks = chunk_document(AWKWARD_POLICY_DOC, strategy=strat, chunk_size=280, overlap=50)
        audit = audit_chunks(chunks)
        top = retrieve_chunks(test_query, chunks, mode="hybrid", top_k=1)
        top_ok = "YES" if top and ("E-4021" in top[0]["text"] or "Flash Sale" in top[0]["text"]) else "NO"
        print(
            f"{strat:<17} | {audit['chunk_count']:>6} | {audit['avg_chars']:>6} | "
            f"{audit['mid_sentence_cuts']:>6} | {audit['table_header_splits']:>8} | "
            f"{audit['metadata_completeness_pct']:>5.1f}% | {top_ok:>7} | {audit['severity_verdict']}"
        )

    print("\n--- Opening Actual Chunks for fixed_size (Demonstrating Table Header Split Defect) ---")
    fixed_chunks = chunk_document(AWKWARD_POLICY_DOC, strategy="fixed_size", chunk_size=280)
    for c in fixed_chunks:
        if c["flags"]["orphan_table_rows"]:
            print(f"[DEFECT DETECTED] {c['id']} | Section={c['metadata']['section']} | orphan_table_rows=True")
            print(f"  Snippet: {c['text'][:180].replace(chr(10), ' / ')}...")
            break


if __name__ == "__main__":
    main()
