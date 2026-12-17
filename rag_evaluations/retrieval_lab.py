"""Retrieval modes (Vector/TF-Cosine, BM25 Keyword, Hybrid) and QE IR metrics."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


def cosine_lexical_similarity(a: str, b: str) -> float:
    """Deterministic subword + token cosine proxy for offline similarity & negation demos."""
    def _features(t: str) -> Counter[str]:
        toks = _tokens(t)
        feats: Counter[str] = Counter(toks)
        for tok in toks:
            padded = f"^{tok}$"
            for i in range(len(padded) - 2):
                feats[padded[i : i + 3]] += 0.35
        return feats

    fa, fb = _features(a), _features(b)
    if not fa or not fb:
        return 0.0
    dot = sum(v * fb[k] for k, v in fa.items() if k in fb)
    norm_a = math.sqrt(sum(v * v for v in fa.values()))
    norm_b = math.sqrt(sum(v * v for v in fb.values()))
    return round(dot / (norm_a * norm_b), 4) if norm_a and norm_b else 0.0


def retrieve_chunks(
    query: str,
    chunks: list[dict[str, Any]],
    *,
    mode: str = "hybrid",
    top_k: int = 5,
    min_score: float = 0.0,
) -> list[dict[str, Any]]:
    """Rank chunks via keyword (BM25-lite), vector (TF-IDF cosine), or hybrid (RRF)."""
    if not chunks:
        return []

    q_toks = _tokens(query)
    n_docs = len(chunks)
    doc_tokens = [_tokens(c["text"]) for c in chunks]
    avg_dl = max(1.0, sum(len(d) for d in doc_tokens) / n_docs)

    df: Counter[str] = Counter()
    for d in doc_tokens:
        for t in set(d):
            df[t] += 1

    # BM25 scores
    bm25_scores: list[float] = []
    k1, b = 1.5, 0.75
    for idx, d in enumerate(doc_tokens):
        tf = Counter(d)
        dl = len(d)
        score = 0.0
        for qt in q_toks:
            if tf[qt] == 0:
                continue
            idf = math.log((n_docs - df[qt] + 0.5) / (df[qt] + 0.5) + 1.0)
            denom = tf[qt] + k1 * (1.0 - b + b * dl / avg_dl)
            score += idf * (tf[qt] * (k1 + 1.0)) / denom
        bm25_scores.append(score)

    # Vector cosine scores (TF-IDF + char 3-grams for semantic-like paraphrase/synonym robustness)
    vec_scores = [cosine_lexical_similarity(query, c["text"]) for c in chunks]

    if mode == "bm25":
        max_b = max(bm25_scores) or 1.0
        combined = [s / max_b if s > 0 else 0.0 for s in bm25_scores]
    elif mode == "vector":
        combined = vec_scores
    else:  # hybrid (Reciprocal Rank Fusion + normalized blend)
        bm_order = {idx: rank for rank, idx in enumerate(sorted(range(n_docs), key=lambda i: bm25_scores[i], reverse=True), start=1)}
        vc_order = {idx: rank for rank, idx in enumerate(sorted(range(n_docs), key=lambda i: vec_scores[i], reverse=True), start=1)}
        rrf = [1.0 / (12 + bm_order[i]) + 1.0 / (12 + vc_order[i]) for i in range(n_docs)]
        max_rrf = max(rrf) or 1.0
        combined = [0.5 * (rrf[i] / max_rrf) + 0.5 * vec_scores[i] for i in range(n_docs)]

    ranked = sorted(
        (
            {
                "id": chunks[i]["id"],
                "section": chunks[i].get("metadata", {}).get("section", ""),
                "text": chunks[i]["text"],
                "score": round(combined[i], 4),
                "bm25_raw": round(bm25_scores[i], 4),
                "vector_raw": round(vec_scores[i], 4),
            }
            for i in range(n_docs)
            if combined[i] >= min_score
        ),
        key=lambda r: r["score"],
        reverse=True,
    )
    return ranked[: max(1, top_k)]


def compute_ir_metrics(expected_ids: list[str], returned_ids: list[str], k: int = 5) -> dict[str, float]:
    """Compute Hit Rate@K, Recall@K, Precision@K, MRR@K, MAP@K, and nDCG@K."""
    top = returned_ids[:k]
    exp_set = set(expected_ids)
    if not exp_set:
        is_abstained = len(top) == 0
        return {
            "hit_rate": 1.0 if is_abstained else 0.0,
            "recall": 1.0 if is_abstained else 0.0,
            "precision": 1.0 if is_abstained else 0.0,
            "mrr": 1.0 if is_abstained else 0.0,
            "map": 1.0 if is_abstained else 0.0,
            "ndcg": 1.0 if is_abstained else 0.0,
        }

    hits = [1 if cid in exp_set else 0 for cid in top]
    total_hits = sum(hits)

    hit_rate = 1.0 if total_hits > 0 else 0.0
    recall = total_hits / len(exp_set)
    precision = total_hits / max(1, len(top))

    mrr = 0.0
    for rank, h in enumerate(hits, start=1):
        if h:
            mrr = 1.0 / rank
            break

    ap_sum = 0.0
    running_hits = 0
    for rank, h in enumerate(hits, start=1):
        if h:
            running_hits += 1
            ap_sum += running_hits / rank
    map_score = ap_sum / len(exp_set)

    dcg = sum(h / math.log2(rank + 1) for rank, h in enumerate(hits, start=1))
    ideal_len = min(len(exp_set), k)
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_len + 1))
    ndcg = dcg / idcg if idcg > 0 else 0.0

    return {
        "hit_rate": round(hit_rate, 4),
        "recall": round(recall, 4),
        "precision": round(precision, 4),
        "mrr": round(mrr, 4),
        "map": round(map_score, 4),
        "ndcg": round(ndcg, 4),
    }
