"""Main builder for the 100+ page LangChain Agent Evaluation System Training Manual."""

from __future__ import annotations

import argparse
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

from chapters import CHAPTER_BUILDERS
from components import (
    CONTENT_WIDTH,
    AccentRule,
    PillBadge,
    _TOCParagraphMarker,
    make_qr_drawing,
)
from diagrams import cover_hero_diagram
from styles import (
    AMBER_50,
    AMBER_600,
    BLUE_50,
    BLUE_600,
    EMERALD_50,
    EMERALD_600,
    FONT_BOLD,
    FONT_REGULAR,
    INDIGO_50,
    INDIGO_600,
    NAVY_DARK,
    PURPLE_50,
    PURPLE_700,
    PURPLE_900,
    RAINBOW_BAR,
    SLATE_100,
    SLATE_300,
    SLATE_500,
    SLATE_600,
    SLATE_700,
    SLATE_900,
    TEAL_50,
    TEAL_600,
    WHITE,
    get_styles,
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DEFAULT_OUTPUT = BASE_DIR / "LangChain_Agent_Evaluation_System_Training_Manual.pdf"
REPO_URL = "https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System"


class NumberedManualDocTemplate(BaseDocTemplate):
    """Two-pass DocTemplate tracking exact Table of Contents & total page count."""

    def __init__(self, filename: str, **kwargs) -> None:
        super().__init__(filename, **kwargs)
        self.total_pages = 0
        self._seen_pages = 0

    def handle_documentBegin(self) -> None:
        if self._seen_pages > 0:
            self.total_pages = self._seen_pages
        self._seen_pages = 0
        super().handle_documentBegin()

    def afterPage(self) -> None:
        self._seen_pages = max(self._seen_pages, self.page)
        super().afterPage()

    def afterFlowable(self, flowable) -> None:
        if isinstance(flowable, _TOCParagraphMarker):
            self.notify("TOCEntry", (flowable.level, flowable.text, self.page, flowable.key))

    def handle_documentEnd(self) -> None:
        self.total_pages = max(self.total_pages, self._seen_pages, self.page)
        super().handle_documentEnd()


def _draw_rainbow_bar(canvas, page_w: float, page_h: float) -> None:
    seg_w = page_w / len(RAINBOW_BAR)
    for idx, col in enumerate(RAINBOW_BAR):
        canvas.setFillColor(col)
        canvas.rect(idx * seg_w, page_h - 4.5, seg_w + 0.5, 4.5, fill=1, stroke=0)


def _draw_cover_page(canvas, doc) -> None:
    canvas.saveState()
    pw, ph = A4
    _draw_rainbow_bar(canvas, pw, ph)
    # Subtle soft pastel corner orbs matching reference Page 1
    canvas.setFillColor(colors.HexColor("#F3E8FF"))
    canvas.circle(pw - 35, ph - 120, 95, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#EFF6FF"))
    canvas.circle(20, ph - 260, 75, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#ECFDF5"))
    canvas.circle(40, 120, 80, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#FEF3C7"))
    canvas.circle(pw - 40, 95, 70, fill=1, stroke=0)
    canvas.restoreState()


def _draw_content_page(canvas, doc) -> None:
    canvas.saveState()
    pw, ph = A4
    _draw_rainbow_bar(canvas, pw, ph)

    # Top running header
    margin_x = 0.61 * inch
    header_y = ph - 28
    canvas.setFont(FONT_BOLD, 7.6)
    canvas.setFillColor(INDIGO_600)
    canvas.drawString(margin_x, header_y, "LANGCHAIN AGENT EVALUATION SYSTEM  ·  TRAINER & LEARNER MANUAL")
    canvas.setFont(FONT_REGULAR, 7.6)
    canvas.setFillColor(SLATE_600)
    canvas.drawRightString(pw - margin_x, header_y, "BASIC TO ADVANCED EDITION")
    canvas.setStrokeColor(SLATE_300)
    canvas.setLineWidth(0.5)
    canvas.line(margin_x, header_y - 6, pw - margin_x, header_y - 6)

    # Bottom footer
    footer_y = 22
    canvas.line(margin_x, footer_y + 16, pw - margin_x, footer_y + 16)

    # Purple page pill badge on bottom-left
    pill_w = 34
    pill_h = 15
    canvas.setFillColor(PURPLE_900)
    canvas.roundRect(margin_x, footer_y - 3, pill_w, pill_h, 7.5, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont(FONT_BOLD, 8)
    canvas.drawCentredString(margin_x + pill_w / 2, footer_y + 1.5, str(doc.page))

    total = getattr(doc, "total_pages", 0) or doc.page
    canvas.setFont(FONT_REGULAR, 7.8)
    canvas.setFillColor(SLATE_500)
    canvas.drawRightString(
        pw - margin_x,
        footer_y + 1.5,
        f"LangChain Agent Evaluation System — Complete Training Manual  ·  Page {doc.page} of {total}",
    )
    canvas.restoreState()


def _draw_back_cover(canvas, doc) -> None:
    canvas.saveState()
    pw, ph = A4
    canvas.setFillColor(NAVY_DARK)
    canvas.rect(0, 0, pw, ph, fill=1, stroke=0)
    _draw_rainbow_bar(canvas, pw, ph)
    canvas.restoreState()


def build_cover_story(styles: dict) -> list:
    """Build Page 1 Cover matching the reference layout."""
    story = []

    # Top brand box & edition badge
    brand_card = Table(
        [
            [
                PillBadge("LC", bg=INDIGO_600, fg=WHITE, font_size=9.5, height=22),
                Paragraph(
                    "<b>LangChain Eval Lab</b><br/><font size='7' color='#64748B'>AI AGENT TRAINING &amp; EVALUATION SUITE</font>",
                    styles["body_small"],
                ),
            ]
        ],
        colWidths=[0.58 * inch, 2.52 * inch],
    )
    brand_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300),
                ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    top_row = Table(
        [
            [
                brand_card,
                PillBadge("TRAINER EDITION  ·  BASIC TO ADVANCED", bg=PURPLE_900, fg=WHITE, font_size=7.6, height=19),
            ]
        ],
        colWidths=[CONTENT_WIDTH * 0.52, CONTENT_WIDTH * 0.48],
    )
    top_row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.extend([top_row, Spacer(1, 24)])

    # Title block (left) + QR block (right)
    left_title = [
        [PillBadge("COMPLETE TRAINING & ENGINEERING HANDBOOK (MODULES 01–17)", bg=PURPLE_50, fg=PURPLE_700, border=colors.HexColor("#DDD6FE"))],
        [Spacer(1, 6)],
        [Paragraph("LangChain Agent Evaluation System — Complete Training Manual", styles["cover_title"])],
        [Spacer(1, 5)],
        [AccentRule(width=145, height=3.2)],
        [Spacer(1, 7)],
        [
            Paragraph(
                "Comprehensive Basic-to-Advanced curriculum for building tool-using LangChain agents, "
                "tracing execution with DeepEval CallbackHandler, mastering all 7 evaluation metrics, "
                "operating the interactive Web UI, and deploying with NubeEra API Gateway.",
                styles["cover_sub"],
            )
        ],
    ]
    left_tbl = Table(left_title, colWidths=[CONTENT_WIDTH - 1.48 * inch])
    left_tbl.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    qr_box = Table(
        [
            [make_qr_drawing(REPO_URL, size=76)],
            [Paragraph("<b>GITHUB REPO ACCESS</b>", styles["caption"])],
        ],
        colWidths=[1.38 * inch],
    )
    qr_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.85, SLATE_300),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (0, 0), 8),
                ("BOTTOMPADDING", (0, 1), (0, 1), 4),
            ]
        )
    )

    hero_split = Table([[left_tbl, qr_box]], colWidths=[CONTENT_WIDTH - 1.42 * inch, 1.42 * inch])
    hero_split.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.extend([hero_split, Spacer(1, 16)])

    # Dark hero architecture diagram
    story.append(cover_hero_diagram(width=CONTENT_WIDTH, height=215))
    story.append(Spacer(1, 16))

    # 4 KPI Cards matching reference Page 1
    kpi_defs = [
        ("17 Modules", "Basic to Advanced", PURPLE_700, PURPLE_50, colors.HexColor("#DDD6FE")),
        ("4 Tools", "Refund Agent Core", BLUE_600, BLUE_50, colors.HexColor("#BFDBFE")),
        ("7 Metrics", "Trace + Output Judges", TEAL_600, TEAL_50, colors.HexColor("#99F6E4")),
        ("8 Labs", "Hands-On + Answer Key", EMERALD_600, EMERALD_50, colors.HexColor("#A7F3D0")),
    ]
    kw = (CONTENT_WIDTH - 0.36 * inch) / 4
    kpi_cells = []
    for big, small, col, bg, brd in kpi_defs:
        c = Table(
            [
                [Paragraph(f"<font color='{col.hexval()}'><b>{big}</b></font>", styles["h2_section"])],
                [Paragraph(small, styles["body_small"])],
            ],
            colWidths=[kw],
        )
        c.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), bg),
                    ("BOX", (0, 0), (-1, -1), 0.9, brd),
                    ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (0, 0), 8),
                    ("BOTTOMPADDING", (0, 1), (0, 1), 8),
                ]
            )
        )
        kpi_cells.append(c)

    kpi_row = Table(
        [[kpi_cells[0], "", kpi_cells[1], "", kpi_cells[2], "", kpi_cells[3]]],
        colWidths=[kw, 0.12 * inch, kw, 0.12 * inch, kw, 0.12 * inch, kw],
    )
    kpi_row.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([kpi_row, Spacer(1, 30)])

    # Bottom audience bar matching reference Page 1
    bottom_bar = Table(
        [
            [
                Paragraph(
                    "<b>Audience:</b> AI Trainers, Python Developers, QA / Evaluation Engineers, Prompt Engineers &amp; Cloud Leads<br/>"
                    "<font color='#475569'>Covers LangChain 1.4.4 · DeepEval 4.2.8 · aiohttp Web UI · NubeEra Gateway (apigw.nubeera.com/v1) · GCP Deployment</font><br/>"
                    "<font size='8' color='#64748B'>Generated purely in Python + ReportLab · Modular Source in training_manual/</font>",
                    styles["body_small"],
                )
            ]
        ],
        colWidths=[CONTENT_WIDTH],
    )
    bottom_bar.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_100),
                ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300),
                ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(bottom_bar)
    story.extend([NextPageTemplate("content"), PageBreak()])
    return story


def build_toc_story(styles: dict) -> list:
    """Build automatic Table of Contents populated on multiBuild pass 2."""
    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [styles["toc_l0"], styles["toc_l1"]]

    return [
        PillBadge("NAVIGATION INDEX", bg=PURPLE_700, fg=WHITE),
        Spacer(1, 4),
        Paragraph("Table of Contents", styles["h1_chapter"]),
        Spacer(1, 6),
        toc,
        PageBreak(),
    ]


def build_back_cover_story(styles: dict) -> list:
    """Build Dark Navy Back Cover matching Reference Page 43."""
    story = [NextPageTemplate("back_cover"), PageBreak()]

    top_row = Table(
        [
            [
                PillBadge("LANGCHAIN AGENT EVALUATION SYSTEM", bg=SLATE_900, fg=WHITE, border=SLATE_600, font_size=8.0, height=22),
                PillBadge("TRAINER & OPERATIONS SUMMARY", bg=TEAL_600, fg=WHITE, font_size=7.6, height=19),
            ]
        ],
        colWidths=[CONTENT_WIDTH * 0.58, CONTENT_WIDTH * 0.42],
    )
    top_row.setStyle(TableStyle([("ALIGN", (1, 0), (1, 0), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))

    from reportlab.lib.styles import ParagraphStyle

    headline_style = ParagraphStyle(
        "BackHeadline",
        fontName=FONT_BOLD,
        fontSize=22,
        leading=28,
        textColor=WHITE,
        spaceAfter=8,
    )
    sub_headline_style = ParagraphStyle(
        "BackSubHeadline",
        fontName=FONT_REGULAR,
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#93C5FD"),
    )

    headline = Table(
        [
            [Paragraph("Every Agent Action. Verified Before Production.", headline_style)],
            [Paragraph("Key engineering invariants and trainer delivery shortcuts for teaching trustworthy AI agents.", sub_headline_style)],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    headline.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )

    rules_box = Table(
        [
            [PillBadge("FOUR NON-NEGOTIABLE AGENT & EVAL RULES", bg=PURPLE_700, fg=WHITE)],
            [Paragraph("<font color='#E2E8F0'>•  Always isolate agent conversations using a fresh <b>thread_id</b> per test case.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Pass <b>tools_called</b> &amp; <b>INPUT_PARAMETERS</b> so tool arguments are verified—not just names.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Align sample dates in <b>agent/data.py</b> with your evaluation reference date before grading runs.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Enforce policy checks inside Python tools before moving from educational prototypes to production.</font>", styles["body_small"])],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    rules_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#17153B")),
                ("BOX", (0, 0), (-1, -1), 0.9, PURPLE_700),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 10),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
            ]
        )
    )

    shortcuts_box = Table(
        [
            [PillBadge("TRAINER DELIVERY & SERVER SHORTCUTS", bg=TEAL_600, fg=WHITE)],
            [Paragraph("<font color='#E2E8F0'>•  Teach <b>understanding_metrics/</b> first (2-case math) before full 7-metric refund runs.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Use the <b>aiohttp Web UI</b> on port 3000 so trainees inspect Tool Traces &amp; SSE logs visually.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Use <b>apigw.nubeera.com/v1</b> with <b>OPENAI_MODEL='auto'</b> across all scripts.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  Edit any file in <b>training_manual/chapters/</b> and run <b>python build_manual.py</b> to rebuild this PDF.</font>", styles["body_small"])],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    shortcuts_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#06292B")),
                ("BOX", (0, 0), (-1, -1), 0.9, TEAL_600),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 10),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
            ]
        )
    )

    footer_card = Table(
        [
            [
                Paragraph(
                    "<font color='#FFFFFF' size='10.5'><b>LangChain Agent Evaluation System · Trainer Manual</b></font><br/>"
                    "<font color='#94A3B8' size='8.5'>Repository: https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System</font><br/>"
                    "<font color='#94A3B8' size='8.5'>Gateway: https://apigw.nubeera.com/v1  |  Web UI Port: 3000</font><br/>"
                    "<font color='#5EEAD4' size='8.5'>Document Built Purely with Python + ReportLab Vector Graphics</font>",
                    styles["body_small"],
                ),
                make_qr_drawing(REPO_URL, size=66),
            ]
        ],
        colWidths=[CONTENT_WIDTH - 1.15 * inch, 1.15 * inch],
    )
    footer_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#172033")),
                ("BOX", (0, 0), (-1, -1), 0.8, SLATE_700),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )

    story.extend(
        [
            top_row,
            Spacer(1, 24),
            headline,
            Spacer(1, 20),
            rules_box,
            Spacer(1, 14),
            shortcuts_box,
            Spacer(1, 120),
            footer_card,
        ]
    )
    return story


def generate_pdf(output_path: Path = DEFAULT_OUTPUT) -> Path:
    styles = get_styles()
    pw, ph = A4
    margin_x = 0.61 * inch

    cover_frame = Frame(margin_x, 0.45 * inch, pw - 2 * margin_x, ph - 0.72 * inch, id="cover_frame")
    content_frame = Frame(margin_x, 0.62 * inch, pw - 2 * margin_x, ph - 1.18 * inch, id="content_frame")
    back_frame = Frame(margin_x, 0.45 * inch, pw - 2 * margin_x, ph - 0.72 * inch, id="back_frame")

    doc = NumberedManualDocTemplate(
        str(output_path),
        pagesize=A4,
        title="LangChain Agent Evaluation System — Complete Training Manual",
        author="NubeEra Training Suite",
        subject="Basic to Advanced Training Manual for LangChain Agent Evaluation System",
    )
    doc.addPageTemplates(
        [
            PageTemplate(id="cover", frames=[cover_frame], onPage=_draw_cover_page),
            PageTemplate(id="content", frames=[content_frame], onPage=_draw_content_page),
            PageTemplate(id="back_cover", frames=[back_frame], onPage=_draw_back_cover),
        ]
    )

    story = []
    story.extend(build_cover_story(styles))
    story.extend(build_toc_story(styles))
    for builder in CHAPTER_BUILDERS:
        story.extend(builder(styles, ASSETS_DIR))
    story.extend(build_back_cover_story(styles))

    doc.multiBuild(story)
    print(f"GENERATED_PDF: {output_path} ({doc.total_pages} pages)")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the Training Manual PDF.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output PDF path")
    args = parser.parse_args()
    generate_pdf(args.output)


if __name__ == "__main__":
    main()
