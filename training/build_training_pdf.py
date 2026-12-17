"""Main builder for the AI/LLM, RAG & CSL Quality Engineering Validation Training Manual."""

from __future__ import annotations

import argparse
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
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
from components import CONTENT_WIDTH, PillBadge, _TOCMarker, make_qr_drawing
from diagrams import rag_and_csl_master_workflow_diagram
from styles import (
    AMBER_BORDER,
    AMBER_ORANGE,
    AMBER_SOFT,
    BLUE_50,
    BLUE_BORDER,
    EMERALD_50,
    EMERALD_700,
    EMERALD_BORDER,
    FONT_BOLD,
    FONT_REG,
    NAVY_700,
    NAVY_900,
    SLATE_100,
    SLATE_300,
    SLATE_500,
    SLATE_600,
    SLATE_700,
    SLATE_900,
    TEAL_50,
    TEAL_700,
    TEAL_BORDER,
    TOP_ACCENT_BAR,
    WHITE,
    get_styles,
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT = BASE_DIR / "QE_RAG_CSL_Validation_Training_Manual.pdf"
REPO_URL = "https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System"


class NumberedTrainingDocTemplate(BaseDocTemplate):
    """Two-pass DocTemplate tracking exact Table of Contents & Page X of Y numbering."""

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
        if isinstance(flowable, _TOCMarker):
            self.notify("TOCEntry", (flowable.level, flowable.text, self.page, flowable.key))

    def handle_documentEnd(self) -> None:
        self.total_pages = max(self.total_pages, self._seen_pages, self.page)
        super().handle_documentEnd()


def _draw_top_bar(canvas, pw: float, ph: float) -> None:
    seg_w = pw / len(TOP_ACCENT_BAR)
    for idx, col in enumerate(TOP_ACCENT_BAR):
        canvas.setFillColor(col)
        canvas.rect(idx * seg_w, ph - 4.5, seg_w + 0.5, 4.5, fill=1, stroke=0)


def _draw_cover_page(canvas, _doc) -> None:
    canvas.saveState()
    pw, ph = A4
    canvas.setFillColor(WHITE)
    canvas.rect(0, 0, pw, ph, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#EFF6FF"))
    canvas.circle(pw - 55, ph - 95, 110, fill=1, stroke=0)
    canvas.setFillColor(AMBER_SOFT)
    canvas.circle(pw - 40, 55, 85, fill=1, stroke=0)
    canvas.setFillColor(TEAL_50)
    canvas.circle(60, 75, 72, fill=1, stroke=0)
    _draw_top_bar(canvas, pw, ph)
    canvas.restoreState()


def _draw_content_page(canvas, doc) -> None:
    canvas.saveState()
    pw, ph = A4
    mx = 0.56 * inch
    _draw_top_bar(canvas, pw, ph)

    canvas.setFont(FONT_BOLD, 7.5)
    canvas.setFillColor(NAVY_700)
    canvas.drawString(mx, ph - 21, "AI/LLM, RAG & CSL QUALITY ENGINEERING  ·  VALIDATION MANUAL & CHECKLISTS")
    canvas.setFont(FONT_REG, 7.5)
    canvas.setFillColor(SLATE_600)
    canvas.drawRightString(pw - mx, ph - 21, "QE PRACTICAL GUIDE")
    canvas.setStrokeColor(SLATE_300)
    canvas.setLineWidth(0.5)
    canvas.line(mx, ph - 27, pw - mx, ph - 27)

    fy = 0.44 * inch
    canvas.line(mx, fy + 14, pw - mx, fy + 14)

    canvas.setFillColor(NAVY_900)
    canvas.roundRect(mx, fy - 2, 34, 13, 6.5, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont(FONT_BOLD, 7.5)
    canvas.drawCentredString(mx + 17, fy + 1.8, str(doc.page))

    total = doc.total_pages or doc._seen_pages or doc.page
    canvas.setFillColor(SLATE_500)
    canvas.setFont(FONT_REG, 7.5)
    canvas.drawRightString(
        pw - mx,
        fy + 1.5,
        f"QE RAG & CSL Validation Manual (Modules 01–10)  ·  Page {doc.page} of {total}",
    )
    canvas.restoreState()


def _draw_back_cover(canvas, _doc) -> None:
    canvas.saveState()
    pw, ph = A4
    canvas.setFillColor(NAVY_900)
    canvas.rect(0, 0, pw, ph, fill=1, stroke=0)
    _draw_top_bar(canvas, pw, ph)
    canvas.restoreState()


def build_cover_story(styles: dict) -> list:
    story = []
    brand_card = Table(
        [
            [
                PillBadge("QE", bg=AMBER_ORANGE, fg=WHITE, font_size=9.5, height=22),
                Paragraph(
                    "<b>AI Quality Engineering Lab</b><br/><font size='7' color='#64748B'>RAG, CHUNKING, CSL &amp; DEEPEVAL VALIDATION SUITE</font>",
                    styles["body_small"],
                ),
            ]
        ],
        colWidths=[0.54 * inch, 2.75 * inch],
    )
    brand_card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.8, SLATE_300),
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
        [[brand_card, PillBadge("QE PERSPECTIVE  ·  MINDSET TO CHECKLISTS", bg=NAVY_900, fg=WHITE, font_size=7.4, height=19)]],
        colWidths=[CONTENT_WIDTH * 0.54, CONTENT_WIDTH * 0.46],
    )
    top_row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (1, 0), (1, 0), "RIGHT"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([top_row, Spacer(1, 20)])

    left_tbl = Table(
        [
            [PillBadge("COMPREHENSIVE QE TRAINING HANDBOOK (10 MODULES + CHECKLISTS)", bg=AMBER_SOFT, fg=AMBER_ORANGE, border=AMBER_BORDER)],
            [Spacer(1, 5)],
            [Paragraph("Validating AI, RAG &amp; Semantic Layer Systems — The QE Playbook", styles["cover_title"])],
            [Spacer(1, 6)],
            [
                Paragraph(
                    "Practical Quality Engineering framework for transitioning from deterministic testing to "
                    "probabilistic validation across document parsing, 8 data chunking strategies, embeddings, "
                    "retrieval math, DeepEval prompt/answer judges, CSL Knowledge Graphs, and printable QA sign-off gates.",
                    styles["cover_sub"],
                )
            ],
        ],
        colWidths=[CONTENT_WIDTH - 1.48 * inch],
    )
    left_tbl.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 10)]))

    qr_box = Table(
        [
            [make_qr_drawing(REPO_URL, size=68)],
            [Paragraph("<b>LIVE REPO &amp; LABS</b><br/>GitHub + Web UI", ParagraphStyle("QRSub", fontName=FONT_REG, fontSize=7, leading=9, alignment=1, textColor=SLATE_600))],
        ],
        colWidths=[1.34 * inch],
    )
    qr_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.8, SLATE_300),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    hero_split = Table([[left_tbl, qr_box]], colWidths=[CONTENT_WIDTH - 1.45 * inch, 1.45 * inch])
    hero_split.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([hero_split, Spacer(1, 14)])

    story.append(rag_and_csl_master_workflow_diagram(width=CONTENT_WIDTH, height=264))
    story.append(Spacer(1, 14))

    kpi_defs = [
        ("7 + 3 Stages", "RAG & CSL End-to-End", NAVY_900, BLUE_50, BLUE_BORDER),
        ("8 Splitters", "Chunking Defect Audit", AMBER_ORANGE, AMBER_SOFT, AMBER_BORDER),
        ("0.90 / 0.85", "Faith & Relevancy Gates", TEAL_700, TEAL_50, TEAL_BORDER),
        ("4 Checklists", "Print-Ready Sign-Off", EMERALD_700, EMERALD_50, EMERALD_BORDER),
    ]
    kw = (CONTENT_WIDTH - 0.36 * inch) / 4
    kcells = []
    for big, small, col, bg, brd in kpi_defs:
        c = Table(
            [[Paragraph(f"<font color='{col.hexval()}'><b>{big}</b></font>", styles["h2_section"])], [Paragraph(small, styles["body_small"])]],
            colWidths=[kw],
        )
        c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.9, brd), ("ROUNDEDCORNERS", [7, 7, 7, 7]), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (0, 0), 7), ("BOTTOMPADDING", (0, 1), (0, 1), 7)]))
        kcells.append(c)
    krow = Table([[kcells[0], "", kcells[1], "", kcells[2], "", kcells[3]]], colWidths=[kw, 0.12 * inch, kw, 0.12 * inch, kw, 0.12 * inch, kw])
    krow.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.extend([krow, Spacer(1, 18)])

    bottom_bar = Table(
        [
            [
                Paragraph(
                    "<b>Designed For:</b> Quality Engineers (QE / SDET), QA Leads, Data Validation Engineers, &amp; AI Trainers<br/>"
                    "<font color='#475569'>Aligned with Altimetrik CSL/RAG Training Depth &amp; Stage-by-Stage Validation Methodology · Integrated with Repo Labs</font>",
                    styles["body_small"],
                )
            ]
        ],
        colWidths=[CONTENT_WIDTH],
    )
    bottom_bar.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SLATE_100), ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300), ("ROUNDEDCORNERS", [7, 7, 7, 7]), ("LEFTPADDING", (0, 0), (-1, -1), 12), ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
    story.append(bottom_bar)
    story.extend([NextPageTemplate("content"), PageBreak()])
    return story


def build_toc_story(styles: dict) -> list:
    toc = TableOfContents()
    toc.dotsMinLevel = 0
    toc.levelStyles = [styles["toc_l0"], styles["toc_l1"]]
    return [
        PillBadge("CURRICULUM INDEX", bg=NAVY_900, fg=WHITE),
        Spacer(1, 4),
        Paragraph("Table of Contents", styles["h1_chapter"]),
        Spacer(1, 6),
        toc,
        PageBreak(),
    ]


def build_back_cover_story(styles: dict) -> list:
    story = [NextPageTemplate("back_cover"), PageBreak()]
    h_style = ParagraphStyle("BkH", fontName=FONT_BOLD, fontSize=21, leading=27, textColor=WHITE, spaceAfter=6)
    sub_style = ParagraphStyle("BkS", fontName=FONT_REG, fontSize=10.5, leading=14.5, textColor=colors.HexColor("#93C5FD"))

    box1 = Table(
        [
            [PillBadge("FIVE NON-NEGOTIABLE QE INVARIANTS", bg=AMBER_ORANGE, fg=WHITE)],
            [Paragraph("<font color='#E2E8F0'>•  <b>Trace Backwards:</b> Name the earliest failing stage (1..7 or CSL 1..3) with raw evidence.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  <b>Open the Chunks:</b> Never let table headers tear from data rows (Highest Severity).</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  <b>Calibrate Retrieval:</b> Measure Hit@K, Recall@K, MRR &amp; min_score before blaming the LLM.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  <b>Verify DeepEval 4.x Signs:</b> HallucinationMetric(threshold=0.90) enforces &lt;= 10% violations.</font>", styles["body_small"])],
            [Paragraph("<font color='#E2E8F0'>•  <b>Distinguish Modes:</b> PlainRAG legitimately produces no Graph/Cypher — avoid false defects.</font>", styles["body_small"])],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    box1.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#17253B")), ("BOX", (0, 0), (-1, -1), 0.9, AMBER_ORANGE), ("ROUNDEDCORNERS", [8, 8, 8, 8]), ("LEFTPADDING", (0, 0), (-1, -1), 13), ("TOPPADDING", (0, 0), (0, 0), 10), ("BOTTOMPADDING", (0, -1), (-1, -1), 10)]))

    footer = Table(
        [
            [
                Paragraph(
                    "<font color='#FFFFFF' size='10'><b>AI/LLM, RAG &amp; CSL Quality Engineering Handbook</b></font><br/>"
                    "<font color='#94A3B8' size='8.2'>Repository: https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System</font><br/>"
                    "<font color='#5EEAD4' size='8.2'>Built Purely in Python + ReportLab · Modular Source Inside training/</font>",
                    styles["body_small"],
                ),
                make_qr_drawing(REPO_URL, size=62),
            ]
        ],
        colWidths=[CONTENT_WIDTH - 1.15 * inch, 1.15 * inch],
    )
    footer.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#132038")), ("BOX", (0, 0), (-1, -1), 0.8, SLATE_600), ("ROUNDEDCORNERS", [8, 8, 8, 8]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (1, 0), (1, 0), "RIGHT"), ("LEFTPADDING", (0, 0), (-1, -1), 13), ("RIGHTPADDING", (0, 0), (-1, -1), 13), ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))

    story.extend(
        [
            PillBadge("QUALITY ENGINEERING STANDARD  ·  RAG + CSL + AGENTIC AI", bg=TEAL_700, fg=WHITE, font_size=8.0, height=20),
            Spacer(1, 24),
            Paragraph("Measure Every Stage. Ship Grounded AI.", h_style),
            Paragraph("Traceable evidence from document ingestion and chunk boundaries to DeepEval judges and semantic Cypher.", sub_style),
            Spacer(1, 24),
            box1,
            Spacer(1, 180),
            footer,
        ]
    )
    return story


def generate_pdf(output_path: Path = DEFAULT_OUTPUT) -> Path:
    styles = get_styles()
    pw, ph = A4
    mx = 0.56 * inch
    cover_frame = Frame(mx, 0.44 * inch, pw - 2 * mx, ph - 0.72 * inch, id="cover_f")
    content_frame = Frame(mx, 0.62 * inch, pw - 2 * mx, ph - 1.14 * inch, id="content_f")
    back_frame = Frame(mx, 0.44 * inch, pw - 2 * mx, ph - 0.72 * inch, id="back_f")

    doc = NumberedTrainingDocTemplate(
        str(output_path),
        pagesize=A4,
        title="Validating AI, RAG & Semantic Layer Systems — QE Training Manual",
        author="NubeEra QE & AI Engineering Suite",
        subject="QE Mindset, Data Chunking, Retrieval, Prompt Validation, CSL & Checklists",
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
        story.extend(builder(styles, BASE_DIR))
    story.extend(build_back_cover_story(styles))
    doc.multiBuild(story)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the QE RAG & CSL Training Manual PDF.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    out = generate_pdf(args.output)
    print(f"GENERATED_TRAINING_PDF: {out}")


if __name__ == "__main__":
    main()
