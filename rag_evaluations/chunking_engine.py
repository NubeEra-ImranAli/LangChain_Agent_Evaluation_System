"""Document parsing checks and 8 chunking strategies with QE defect auditing."""

from __future__ import annotations

import math
import re
from typing import Any


def _tokenize_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _extract_section_for_offset(text: str, pos: int) -> str:
    headings = list(re.finditer(r"^#{1,3}\s+(.+)$", text[: max(1, pos)], flags=re.MULTILINE))
    return headings[-1].group(1).strip() if headings else "Root / Preamble"


def chunk_document(
    text: str,
    strategy: str = "table_aware",
    *,
    chunk_size: int = 320,
    overlap: int = 60,
    source: str = "policy_doc.md",
) -> list[dict[str, Any]]:
    """Split text using one of 8 QE-comparable chunking strategies."""
    clean = text.replace("\r\n", "\n").strip()
    if not clean:
        return []

    raw_chunks: list[tuple[str, str, str | None]] = []  # (chunk_text, section, parent_id)

    if strategy == "fixed_size":
        step = max(20, chunk_size)
        for i in range(0, len(clean), step):
            seg = clean[i : i + step]
            raw_chunks.append((seg, _extract_section_for_offset(clean, i), None))

    elif strategy == "fixed_overlap":
        step = max(20, chunk_size - min(overlap, chunk_size // 2))
        for i in range(0, len(clean), step):
            seg = clean[i : i + chunk_size]
            raw_chunks.append((seg, _extract_section_for_offset(clean, i), None))
            if i + chunk_size >= len(clean):
                break

    elif strategy == "sentence":
        sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9#|])", clean)
        buf = ""
        offset = 0
        for s in sents:
            s = s.strip()
            if not s:
                continue
            candidate = f"{buf} {s}".strip() if buf else s
            if len(candidate) <= chunk_size or not buf:
                buf = candidate
            else:
                raw_chunks.append((buf, _extract_section_for_offset(clean, offset), None))
                offset += len(buf)
                buf = s
        if buf:
            raw_chunks.append((buf, _extract_section_for_offset(clean, offset), None))

    elif strategy == "recursive":
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", clean) if p.strip()]
        buf = ""
        for p in paragraphs:
            if len(p) > chunk_size:
                if buf:
                    raw_chunks.append((buf, _extract_section_for_offset(clean, clean.find(buf)), None))
                    buf = ""
                sub_buf = ""
                for line in p.splitlines():
                    cand = f"{sub_buf}\n{line}".strip() if sub_buf else line
                    if len(cand) <= chunk_size or not sub_buf:
                        sub_buf = cand
                    else:
                        raw_chunks.append((sub_buf, _extract_section_for_offset(clean, clean.find(sub_buf)), None))
                        sub_buf = line
                if sub_buf:
                    raw_chunks.append((sub_buf, _extract_section_for_offset(clean, clean.find(sub_buf)), None))
            else:
                cand = f"{buf}\n\n{p}".strip() if buf else p
                if len(cand) <= chunk_size or not buf:
                    buf = cand
                else:
                    raw_chunks.append((buf, _extract_section_for_offset(clean, clean.find(buf)), None))
                    buf = p
        if buf:
            raw_chunks.append((buf, _extract_section_for_offset(clean, clean.find(buf)), None))

    elif strategy == "heading_section":
        sections = re.split(r"(?=^#{1,3}\s+)", clean, flags=re.MULTILINE)
        for sec in sections:
            sec = sec.strip()
            if not sec:
                continue
            first_line = sec.splitlines()[0].lstrip("#").strip()
            raw_chunks.append((sec, first_line, None))

    elif strategy == "semantic":
        # Lightweight lexical-cohesion segmentation (splits when adjacent sentences shift topic)
        sents = _tokenize_sentences(clean)
        def _words(s: str) -> set[str]:
            return {w for w in re.findall(r"[a-z0-9_-]{3,}", s.lower())}

        groups: list[list[str]] = []
        cur: list[str] = []
        for s in sents:
            if not cur:
                cur = [s]
                continue
            w_prev = _words(cur[-1])
            w_curr = _words(s)
            sim = len(w_prev & w_curr) / math.sqrt(max(1, len(w_prev) * len(w_curr)))
            cur_len = sum(len(x) for x in cur)
            is_heading = s.startswith("#")
            if is_heading or (sim < 0.08 and cur_len >= chunk_size * 0.55) or cur_len + len(s) > chunk_size * 1.4:
                groups.append(cur)
                cur = [s]
            else:
                cur.append(s)
        if cur:
            groups.append(cur)
        for g in groups:
            joined = "\n".join(g)
            raw_chunks.append((joined, _extract_section_for_offset(clean, max(0, clean.find(g[0]))), None))

    elif strategy == "parent_child":
        sections = [s.strip() for s in re.split(r"(?=^#{1,3}\s+)", clean, flags=re.MULTILINE) if s.strip()]
        child_size = max(110, chunk_size // 2)
        for p_idx, sec in enumerate(sections, start=1):
            heading = sec.splitlines()[0].lstrip("#").strip()
            parent_id = f"PARENT-{p_idx}"
            lines = [ln.strip() for ln in sec.splitlines() if ln.strip()]
            buf = ""
            for ln in lines:
                cand = f"{buf}\n{ln}".strip() if buf else ln
                if len(cand) <= child_size or not buf:
                    buf = cand
                else:
                    raw_chunks.append((buf, heading, parent_id))
                    buf = ln
            if buf:
                raw_chunks.append((buf, heading, parent_id))

    else:  # "table_aware" (default best-practice for structured policy docs)
        blocks = re.split(r"\n\s*\n", clean)
        buf = ""
        for blk in blocks:
            blk = blk.strip()
            if not blk:
                continue
            is_table = bool(re.search(r"^\|.+\|\s*$", blk, flags=re.MULTILINE))
            if is_table:
                if buf:
                    raw_chunks.append((buf, _extract_section_for_offset(clean, max(0, clean.find(buf))), None))
                    buf = ""
                raw_chunks.append((blk, _extract_section_for_offset(clean, max(0, clean.find(blk))), None))
            else:
                cand = f"{buf}\n\n{blk}".strip() if buf else blk
                if len(cand) <= chunk_size or not buf:
                    buf = cand
                else:
                    raw_chunks.append((buf, _extract_section_for_offset(clean, max(0, clean.find(buf))), None))
                    buf = blk
        if buf:
            raw_chunks.append((buf, _extract_section_for_offset(clean, max(0, clean.find(buf))), None))

    out: list[dict[str, Any]] = []
    for idx, (c_text, section, parent_id) in enumerate(raw_chunks, start=1):
        lines = [ln for ln in c_text.splitlines() if ln.strip()]
        has_pipe_rows = any(ln.strip().startswith("|") for ln in lines)
        has_table_header = any(re.match(r"^\|\s*[-: ]+\|", ln.strip()) for ln in lines)
        orphan_table = has_pipe_rows and not has_table_header
        starts_mid_word = bool(idx > 1 and c_text and c_text[0].islower())
        ends_mid_sentence = bool(
            c_text
            and not c_text.rstrip().endswith((".", "!", "?", "|", ")"))
            and not c_text.strip().startswith("#")
        )
        out.append(
            {
                "id": f"CHK-{idx:02d}",
                "text": c_text,
                "char_count": len(c_text),
                "approx_tokens": max(1, len(c_text.split())),
                "metadata": {
                    "source": source,
                    "page": 1,
                    "section": section,
                    **({"parent_id": parent_id} if parent_id else {}),
                },
                "flags": {
                    "orphan_table_rows": orphan_table,
                    "starts_mid_sentence": starts_mid_word,
                    "ends_mid_sentence": ends_mid_sentence,
                },
            }
        )
    return out


def audit_chunks(chunks: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute QE validation metrics over produced chunks (including highest-severity table splits)."""
    if not chunks:
        return {"chunk_count": 0, "severity_verdict": "FAIL (No chunks produced)"}

    lengths = [c["char_count"] for c in chunks]
    mid_cuts = sum(1 for c in chunks if c["flags"]["starts_mid_sentence"] or c["flags"]["ends_mid_sentence"])
    table_splits = sum(1 for c in chunks if c["flags"]["orphan_table_rows"])
    meta_ok = sum(
        1
        for c in chunks
        if all(c["metadata"].get(k) for k in ("source", "page", "section"))
    )
    if table_splits > 0:
        verdict = "HIGH_SEVERITY_DEFECT (Table split from header row)"
    elif mid_cuts > max(1, len(chunks) // 2):
        verdict = "WARN (Excessive mid-sentence boundary cuts)"
    else:
        verdict = "PASS (Clean boundaries & metadata)"

    return {
        "chunk_count": len(chunks),
        "min_chars": min(lengths),
        "avg_chars": round(sum(lengths) / len(lengths), 1),
        "max_chars": max(lengths),
        "mid_sentence_cuts": mid_cuts,
        "table_header_splits": table_splits,
        "metadata_completeness_pct": round(100.0 * meta_ok / len(chunks), 1),
        "severity_verdict": verdict,
    }
