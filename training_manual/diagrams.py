"""Pure ReportLab vector diagrams matching the reference PDF visual style."""

from __future__ import annotations

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import Flowable, KeepTogether, Paragraph, Spacer, Table, TableStyle

from styles import (
    AMBER_600,
    BLUE_600,
    EMERALD_600,
    FONT_BOLD,
    FONT_REGULAR,
    INDIGO_50,
    INDIGO_600,
    NAVY_DARK,
    PURPLE_700,
    SLATE_50,
    SLATE_300,
    SLATE_600,
    SLATE_700,
    SLATE_800,
    SLATE_900,
    TEAL_600,
    WHITE,
)

CONTENT_WIDTH = 7.05 * inch


def _draw_arrow(d: Drawing, x1: float, y1: float, x2: float, color: colors.Color) -> None:
    d.add(Line(x1, y1, x2 - 4, y1, strokeColor=color, strokeWidth=1.5))
    d.add(
        Polygon(
            [x2 - 5, y1 + 3.5, x2, y1, x2 - 5, y1 - 3.5],
            fillColor=color,
            strokeColor=color,
        )
    )


def cover_hero_diagram(width: float = CONTENT_WIDTH, height: float = 215) -> Drawing:
    """Dark navy rounded hero workflow graphic matching Reference Page 1."""
    d = Drawing(width, height)
    # Dark outer rounded canvas
    d.add(
        Rect(
            0, 0, width, height, rx=10, ry=10,
            fillColor=NAVY_DARK, strokeColor=SLATE_700, strokeWidth=1.0,
        )
    )

    # Top header pills inside hero
    d.add(Rect(14, height - 28, 178, 16, rx=8, ry=8, fillColor=colors.HexColor("#312E81"), strokeWidth=0))
    d.add(String(24, height - 23, "UNIFIED AGENT + EVAL WORKFLOW", fontName=FONT_BOLD, fontSize=7.2, fillColor=colors.HexColor("#C7D2FE")))

    d.add(Rect(width - 156, height - 28, 142, 16, rx=8, ry=8, fillColor=colors.HexColor("#064E3B"), strokeWidth=0))
    d.add(String(width - 144, height - 23, "AGENT + DEEPEVAL + WEB UI", fontName=FONT_BOLD, fontSize=7.0, fillColor=colors.HexColor("#A7F3D0")))

    # Three dark inner stage cards
    card_w = (width - 68) / 3
    card_h = 128
    card_y = 42
    xs = [16, 16 + card_w + 18, 16 + 2 * (card_w + 18)]

    stages = [
        ("1. BUILD AGENT", INDIGO_600, "LangChain + Tools", [
            "* System Prompt (6 Rules)",
            "* 4 Refund Tools + Data",
            "* InMemorySaver Threads",
            "* Pydantic Answer Schema",
        ]),
        ("2. TRACE & JUDGE", PURPLE_700, "DeepEval (7 Metrics)", [
            "* CallbackHandler Trace",
            "* 4 Trace Behavioral Judges",
            "* 3 Output & Tool Judges",
            "* GEval Custom Rubrics",
        ]),
        ("3. SERVE & DEPLOY", EMERALD_600, "Web UI + Gateway", [
            "* aiohttp UI on Port 3000",
            "* Live SSE Eval Stream",
            "* apigw.nubeera.com /v1",
            "* systemd + GitHub CI",
        ]),
    ]

    for idx, (st_title, col, sub, lines) in enumerate(stages):
        cx = xs[idx]
        d.add(Rect(cx, card_y, card_w, card_h, rx=7, ry=7, fillColor=colors.HexColor("#172033"), strokeColor=SLATE_700, strokeWidth=0.8))
        d.add(Rect(cx + 8, card_y + card_h - 24, card_w - 16, 16, rx=4, ry=4, fillColor=col, strokeWidth=0))
        d.add(String(cx + card_w / 2, card_y + card_h - 19, st_title, fontName=FONT_BOLD, fontSize=8.0, fillColor=WHITE, textAnchor="middle"))
        d.add(String(cx + 12, card_y + card_h - 39, sub, fontName=FONT_BOLD, fontSize=8.2, fillColor=colors.HexColor("#E2E8F0")))
        ly = card_y + card_h - 56
        for line in lines:
            d.add(String(cx + 12, ly, line, fontName=FONT_REGULAR, fontSize=7.4, fillColor=colors.HexColor("#CBD5E1")))
            ly -= 15

        if idx < 2:
            _draw_arrow(d, cx + card_w + 3, card_y + card_h / 2, xs[idx + 1] - 3, colors.HexColor("#34D399"))

    # Bottom lifecycle pill inside hero
    d.add(Rect(16, 12, width - 32, 18, rx=9, ry=9, fillColor=colors.HexColor("#1E293B"), strokeColor=SLATE_700, strokeWidth=0.6))
    d.add(
        String(
            width / 2, 18,
            "Prompt  ->  Tool Calls  ->  Trace Capture  ->  7-Metric Scoring  ->  Diagnostic Reasons  ->  Web UI & Cloud Deployment",
            fontName=FONT_BOLD, fontSize=7.3, fillColor=colors.HexColor("#E2E8F0"), textAnchor="middle",
        )
    )
    return d


def four_step_diagram(
    fig_title: str,
    steps: list[tuple[str, list[str], colors.Color]],
    caption: str,
    styles: dict,
) -> list[Flowable]:
    """4-column pipeline diagram styled identically to Figure 2.1 / 3.1 / 4.1."""
    d_w = CONTENT_WIDTH - 16
    d_h = 110
    d = Drawing(d_w, d_h)

    box_w = (d_w - 54) / 4
    box_h = 92
    by = 9
    xs = [4 + i * (box_w + 15) for i in range(4)]

    for i, (head, lines, col) in enumerate(steps):
        bx = xs[i]
        d.add(Rect(bx, by, box_w, box_h, rx=6, ry=6, fillColor=SLATE_50, strokeColor=SLATE_300, strokeWidth=0.8))
        d.add(Rect(bx, by + box_h - 22, box_w, 22, rx=4, ry=4, fillColor=col, strokeWidth=0))
        d.add(String(bx + box_w / 2, by + box_h - 14.5, head, fontName=FONT_BOLD, fontSize=7.6, fillColor=WHITE, textAnchor="middle"))
        ly = by + box_h - 37
        for line in lines[:4]:
            d.add(String(bx + box_w / 2, ly, line, fontName=FONT_REGULAR, fontSize=7.1, fillColor=SLATE_700, textAnchor="middle"))
            ly -= 13
        if i < 3:
            _draw_arrow(d, bx + box_w + 2, by + box_h / 2, xs[i + 1] - 2, INDIGO_600)

    outer = Table(
        [
            [Paragraph(f"<b>{fig_title}</b>", styles["callout_title"])],
            [d],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    outer.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.85, SLATE_300),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (0, 0), 7),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
            ]
        )
    )
    return [KeepTogether([outer, Paragraph(caption, styles["caption"])])]


def agent_loop_diagram(styles: dict) -> list[Flowable]:
    """ReAct / Tool-Use Agent execution cycle diagram."""
    return four_step_diagram(
        "Figure 1.1 — Tool-Using LangChain Agent Reasoning & Action Loop",
        [
            ("1. USER INPUT", ["HumanMessage sent", "with thread_id", "Loads conversation", "state from memory"], BLUE_600),
            ("2. LLM REASONING", ["Reads 6 policy rules", "Inspects tool schemas", "Selects next tool", "and parameters"], INDIGO_600),
            ("3. TOOL EXECUTION", ["Runs Python @tool", "get_user_purchase...", "get_today_date / calc", "Returns ToolMessage"], PURPLE_700),
            ("4. STRUCTURED REPLY", ["Repeats until ready", "Validates Answer", "answer + conversation", "Logged for DeepEval"], EMERALD_600),
        ],
        "Each tool call is recorded in response['messages'] and traced by DeepEval CallbackHandler.",
        styles,
    )


def two_stage_eval_diagram(styles: dict) -> list[Flowable]:
    """Two-stage eval_all.py execution flow diagram."""
    return four_step_diagram(
        "Figure 5.1 — Two-Stage Evaluation Pipeline (Single-Run Trace + Output Reuse)",
        [
            ("1. GOLDEN INPUT", ["Load 7 goldens from", "evaluations/dataset.py", "expected_output &", "expected_tools"], INDIGO_600),
            ("2. SINGLE INVOKE", ["agent.invoke() once", "with CallbackHandler()", "& fresh thread_id", "Captures full trace"], BLUE_600),
            ("3. TRACE METRICS", ["evals_iterator() runs:", "TaskCompletion", "StepEfficiency", "PlanQual & Adherence"], PURPLE_700),
            ("4. OUTPUT METRICS", ["Build LLMTestCase", "Reuses tools & answer", "ArgumentCorrectness", "Tool & GEval Judges"], EMERALD_600),
        ],
        "Single-run reuse avoids double API cost and keeps trace and output metrics perfectly aligned.",
        styles,
    )


def gateway_topology_diagram(styles: dict) -> list[Flowable]:
    """NubeEra Gateway + GCP Cloud VM access topology diagram."""
    return four_step_diagram(
        "Figure 10.1 — Production Cloud Topology, SSH Tunnel & NubeEra Gateway",
        [
            ("1. TRAINER BROWSER", ["http://127.0.0.1:3000", "via SSH -L tunnel OR", "34.42.242.53:3000", "via GCP VPC rule"], BLUE_600),
            ("2. UBUNTU VM + WEB", ["systemd service", "aiohttp web/server.py", "UFW tcp:3000 open", "Python 3.12 + uv"], TEAL_600),
            ("3. AGENT & DEEPEVAL", ["agent/agent.py", "evaluations/eval_all", "Reads .env config", "SSE live streaming"], INDIGO_600),
            ("4. NUBEERA GATEWAY", ["apigw.nubeera.com/v1", "Bearer gw-u_...", "OPENAI_MODEL='auto'", "Tool + JSON routing"], EMERALD_600),
        ],
        "All secrets stay exclusively in server-side .env (chmod 600) and are masked in /api/health.",
        styles,
    )
