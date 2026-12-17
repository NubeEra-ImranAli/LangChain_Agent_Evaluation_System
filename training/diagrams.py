"""Pure-ReportLab vector diagrams modeling Reference PDF RAG & CSL workflows and QE triage."""

from __future__ import annotations

from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors

from styles import AMBER_ORANGE, EMERALD_700, FONT_BOLD, FONT_REG, NAVY_700, NAVY_900, RED_700, SLATE_500, SLATE_600, TEAL_700, WHITE


def _box(
    d: Drawing,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str,
    fill: colors.Color,
    *,
    stroke: colors.Color | None = None,
    text_col: colors.Color = WHITE,
) -> None:
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke or fill, strokeWidth=0.8))
    if subtitle:
        d.add(String(x + w / 2, y + h * 0.56, title, fontName=FONT_BOLD, fontSize=7.4, fillColor=text_col, textAnchor="middle"))
        d.add(String(x + w / 2, y + h * 0.25, subtitle, fontName=FONT_REG, fontSize=6.2, fillColor=colors.HexColor("#CBD5E1") if text_col == WHITE else SLATE_600, textAnchor="middle"))
    else:
        d.add(String(x + w / 2, y + h * 0.41, title, fontName=FONT_BOLD, fontSize=7.4, fillColor=text_col, textAnchor="middle"))


def _arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, col: colors.Color = SLATE_500, dashed: bool = False) -> None:
    kw = {"strokeDashArray": [3, 2]} if dashed else {}
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=1.0, **kw))
    # Simple chevron head
    if abs(x2 - x1) >= abs(y2 - y1):
        dir_x = 4 if x2 > x1 else -4
        d.add(Line(x2, y2, x2 - dir_x, y2 + 2.5, strokeColor=col, strokeWidth=1.0))
        d.add(Line(x2, y2, x2 - dir_x, y2 - 2.5, strokeColor=col, strokeWidth=1.0))
    else:
        dir_y = 4 if y2 > y1 else -4
        d.add(Line(x2, y2, x2 - 2.5, y2 - dir_y, strokeColor=col, strokeWidth=1.0))
        d.add(Line(x2, y2, x2 + 2.5, y2 - dir_y, strokeColor=col, strokeWidth=1.0))


def rag_and_csl_master_workflow_diagram(width: float = 485.0, height: float = 264.0) -> Drawing:
    """7-Stage RAG (Part A + Part B) + Cross-Cutting Governance + 3-Stage CSL Architecture."""
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=8, ry=8, fillColor=colors.HexColor("#F8FAFC"), strokeColor=colors.HexColor("#CBD5E1"), strokeWidth=0.8))

    # RAG Header Bar
    d.add(Rect(8, height - 24, width - 16, 16, rx=3, ry=3, fillColor=NAVY_900, strokeWidth=0))
    d.add(String(14, height - 19, "RAG (Retrieval-Augmented Generation): 7 Validation Stages Across Indexing & Query", fontName=FONT_BOLD, fontSize=7.8, fillColor=WHITE))

    # Part A label
    d.add(String(10, height - 35, "A. Preparing the Knowledge (Offline Ingestion)", fontName=FONT_BOLD, fontSize=7.0, fillColor=NAVY_700))
    bw, bh, gap = 82, 27, 13
    y_a = height - 66
    stages_a = [
        ("Documents", "PDF / Tables / OCR", SLATE_600),
        ("1 Parsing", "read & extract", NAVY_900),
        ("2 Chunking", "split cleanly", NAVY_900),
        ("3 Embedding", "text -> vectors", NAVY_900),
        ("4 Indexing", "store for search", NAVY_900),
    ]
    for i, (t, s, c) in enumerate(stages_a):
        bx = 10 + i * (bw + gap)
        _box(d, bx, y_a, bw, bh, t, s, c)
        if i < len(stages_a) - 1:
            _arrow(d, bx + bw + 1, y_a + bh / 2, bx + bw + gap - 1, y_a + bh / 2)

    # Part B label (placed cleanly below connector channel)
    d.add(String(10, height - 96, "B. Answering a Question (Online Runtime)", fontName=FONT_BOLD, fontSize=7.0, fillColor=NAVY_700))
    y_b = height - 129
    stages_b = [
        ("Question", "User prompt", SLATE_600),
        ("5 Retrieval", "Top-K & Hybrid", NAVY_700),
        ("6 Prompt Build", "order & guard", NAVY_700),
        ("7 Generation", "LLM response", NAVY_700),
        ("Answer", "Grounded reply", SLATE_600),
    ]
    for i, (t, s, c) in enumerate(stages_b):
        bx = 10 + i * (bw + gap)
        _box(d, bx, y_b, bw, bh, t, s, c)
        if i < len(stages_b) - 1:
            _arrow(d, bx + bw + 1, y_b + bh / 2, bx + bw + gap - 1, y_b + bh / 2)

    # Dashed connector from 4 Indexing -> right side of 5 Retrieval (avoids Part B label cleanly)
    idx_x = 10 + 4 * (bw + gap) + bw / 2
    ret_x = 10 + 1 * (bw + gap) + bw * 0.72
    mid_y = y_a - 11
    d.add(Line(idx_x, y_a, idx_x, mid_y, strokeColor=SLATE_500, strokeWidth=0.9, strokeDashArray=[3, 2]))
    d.add(Line(idx_x, mid_y, ret_x, mid_y, strokeColor=SLATE_500, strokeWidth=0.9, strokeDashArray=[3, 2]))
    _arrow(d, ret_x, mid_y, ret_x, y_b + bh + 1, dashed=True)
    d.add(String((idx_x + ret_x) / 2, mid_y + 3, "index built in Part A is queried", fontName=FONT_REG, fontSize=6.2, fillColor=SLATE_600, textAnchor="middle"))

    # Cross-cutting strip
    d.add(Rect(10, y_b - 22, width - 20, 16, rx=3, ry=3, fillColor=colors.HexColor("#EFF6FF"), strokeColor=colors.HexColor("#BFDBFE"), strokeWidth=0.7))
    d.add(String(16, y_b - 17, "Cross-Cutting QE Gates: Consistency (5-repeat)  |  Speed & Cost (P95 latency / tokens)  |  Prompt Injection & PII  |  RBAC Access Control", fontName=FONT_BOLD, fontSize=6.7, fillColor=NAVY_900))

    # CSL Header Bar
    y_csl_hdr = y_b - 44
    d.add(Rect(8, y_csl_hdr, width - 16, 16, rx=3, ry=3, fillColor=TEAL_700, strokeWidth=0))
    d.add(String(14, y_csl_hdr + 5, "CSL (Calibo Semantic Layer): Governed Ontology -> Knowledge Graph -> Semantic Query", fontName=FONT_BOLD, fontSize=7.8, fillColor=WHITE))

    y_c = y_csl_hdr - 36
    stages_c = [
        ("Business Terms", "Domain classes", SLATE_600),
        ("1 Ontology", "JSON-LD & rules", TEAL_700),
        ("2 Map & Load", "ETL & transforms", TEAL_700),
        ("Knowledge Graph", "Neo4j triples", SLATE_600),
        ("3 Query & Ans", "Cypher + LLM", TEAL_700),
    ]
    for i, (t, s, c) in enumerate(stages_c):
        bx = 10 + i * (bw + gap)
        _box(d, bx, y_c, bw, bh, t, s, c)
        if i < len(stages_c) - 1:
            _arrow(d, bx + bw + 1, y_c + bh / 2, bx + bw + gap - 1, y_c + bh / 2)

    # Source Data arrow into 2 Map & Load
    map_cx = 10 + 2 * (bw + gap) + bw / 2
    _box(d, map_cx - 41, 8, 82, 20, "Source Data", "Tables / Files / Lake", SLATE_600)
    _arrow(d, map_cx, 28, map_cx, y_c - 1)
    return d


def mindset_shift_diagram(width: float = 485.0, height: float = 132.0) -> Drawing:
    """Visual contrast: Deterministic QA (exact ==) vs Probabilistic RAG QE (stage triage + thresholds)."""
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=8, ry=8, fillColor=NAVY_900, strokeWidth=0))

    d.add(Rect(12, height - 22, 165, 13, rx=6, ry=6, fillColor=AMBER_ORANGE, strokeWidth=0))
    d.add(String(94.5, height - 18.5, "QE PARADIGM SHIFT", fontName=FONT_BOLD, fontSize=7.2, fillColor=WHITE, textAnchor="middle"))

    hw = (width - 36) / 2
    # Left Card: Deterministic
    d.add(Rect(12, 12, hw, height - 40, rx=6, ry=6, fillColor=colors.HexColor("#17253B"), strokeColor=colors.HexColor("#334155"), strokeWidth=0.8))
    d.add(String(22, height - 44, "TRADITIONAL DETERMINISTIC QA", fontName=FONT_BOLD, fontSize=8.0, fillColor=colors.HexColor("#93C5FD")))
    for i, ln in enumerate([
        "Input X -> Code -> Exact Output Y",
        "Assertion: assert actual == expected",
        "Repeats: 100% identical bitwise outputs",
        "Failures: Crash, HTTP 500, wrong JSON field",
    ]):
        d.add(String(22, height - 62 - i * 15, "* " + ln, fontName=FONT_REG, fontSize=7.1, fillColor=colors.HexColor("#CBD5E1")))

    # Right Card: Probabilistic AI/RAG
    rx = 24 + hw
    d.add(Rect(rx, 12, hw, height - 40, rx=6, ry=6, fillColor=colors.HexColor("#062A29"), strokeColor=TEAL_700, strokeWidth=0.8))
    d.add(String(rx + 10, height - 44, "PROBABILISTIC AI & RAG VALIDATION", fontName=FONT_BOLD, fontSize=8.0, fillColor=colors.HexColor("#5EEAD4")))
    for i, ln in enumerate([
        "Input -> Stages 1-7 -> Semantic Distribution",
        "Assertions: Thresholds (Faith>=0.90, Rel>=0.85)",
        "Triage: Separate Retrieval vs Generation fault",
        "Fluent wrong answers MUST still FAIL audit!",
    ]):
        d.add(String(rx + 10, height - 62 - i * 15, "* " + ln, fontName=FONT_REG, fontSize=7.1, fillColor=colors.HexColor("#E2E8F0")))

    return d


def table_chunking_defect_diagram(width: float = 485.0, height: float = 128.0) -> Drawing:
    """Illustrates Fixed-Size Table Header Split (Highest Severity) vs Table-Aware Atomic Chunks."""
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=8, ry=8, fillColor=colors.HexColor("#F8FAFC"), strokeColor=colors.HexColor("#CBD5E1"), strokeWidth=0.8))

    hw = (width - 36) / 2
    # Bad Side
    d.add(Rect(12, 10, hw, height - 20, rx=6, ry=6, fillColor=colors.HexColor("#FEF2F2"), strokeColor=RED_700, strokeWidth=0.9))
    d.add(String(22, height - 24, "DEFECT: NAIVE FIXED-SIZE SPLIT (HIGH SEVERITY)", fontName=FONT_BOLD, fontSize=7.4, fillColor=RED_700))
    d.add(Rect(22, height - 60, hw - 20, 26, rx=4, ry=4, fillColor=WHITE, strokeColor=RED_700, strokeWidth=0.6))
    d.add(String(28, height - 44, "Chunk 2: | Category | SKU | Window | Fee |", fontName=FONT_BOLD, fontSize=6.8, fillColor=NAVY_900))
    d.add(String(28, height - 55, "| Books | E-1040 | 30d | $0 | ... [CUT MID-ROW]", fontName=FONT_REG, fontSize=6.6, fillColor=SLATE_600))
    d.add(Rect(22, 18, hw - 20, 32, rx=4, ry=4, fillColor=colors.HexColor("#FEE2E2"), strokeColor=RED_700, strokeWidth=0.7, strokeDashArray=[3, 2]))
    d.add(String(28, 38, "Chunk 3 (Orphan Row): | E-4021 | 14d | 10% |", fontName=FONT_BOLD, fontSize=6.8, fillColor=RED_700))
    d.add(String(28, 25, "-> LLM guesses columns wrong -> Confident Hallucination!", fontName=FONT_REG, fontSize=6.4, fillColor=RED_700))

    # Good Side
    gx = 24 + hw
    d.add(Rect(gx, 10, hw, height - 20, rx=6, ry=6, fillColor=colors.HexColor("#ECFDF5"), strokeColor=EMERALD_700, strokeWidth=0.9))
    d.add(String(gx + 10, height - 24, "PASS: TABLE-AWARE ATOMIC CHUNKING", fontName=FONT_BOLD, fontSize=7.4, fillColor=EMERALD_700))
    d.add(Rect(gx + 10, 42, hw - 20, 52, rx=4, ry=4, fillColor=WHITE, strokeColor=EMERALD_700, strokeWidth=0.7))
    d.add(String(gx + 16, 82, "Chunk 2 (Atomic Table Block + Metadata):", fontName=FONT_BOLD, fontSize=6.8, fillColor=EMERALD_700))
    d.add(String(gx + 16, 70, "| Category | SKU | Window | Fee |", fontName=FONT_BOLD, fontSize=6.6, fillColor=NAVY_900))
    d.add(String(gx + 16, 59, "| Flash Sale Electronics | E-4021 | 14 Days | 10% |", fontName=FONT_REG, fontSize=6.4, fillColor=SLATE_600))
    d.add(String(gx + 16, 48, "Metadata: {source: policy.md, section: Sec 2}", fontName=FONT_REG, fontSize=6.2, fillColor=TEAL_700))
    d.add(String(gx + 10, 22, "-> Header + values travel together; 0 fabricated figures.", fontName=FONT_BOLD, fontSize=6.7, fillColor=EMERALD_700))

    return d
