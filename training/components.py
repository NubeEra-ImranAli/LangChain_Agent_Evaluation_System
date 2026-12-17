"""Reusable pure-ReportLab UI components for the QE RAG & CSL Training Manual."""

from __future__ import annotations

import textwrap
from typing import Any
from xml.sax.saxutils import escape

from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import Flowable, KeepTogether, Paragraph, Spacer, Table, TableStyle

from styles import (
    AMBER_BORDER,
    AMBER_ORANGE,
    AMBER_SOFT,
    BLUE_50,
    BLUE_700,
    BLUE_BORDER,
    CHAPTER_THEMES,
    EMERALD_50,
    EMERALD_700,
    EMERALD_BORDER,
    FONT_BOLD,
    NAVY_700,
    NAVY_900,
    RED_50,
    RED_700,
    RED_BORDER,
    SLATE_100,
    SLATE_300,
    SLATE_50,
    SLATE_900,
    TEAL_50,
    TEAL_700,
    TEAL_BORDER,
    WHITE,
)

PAGE_W, PAGE_H = A4
MARGIN_X = 0.56 * inch
CONTENT_WIDTH = PAGE_W - 2 * MARGIN_X


class _TOCMarker(Flowable):
    def __init__(self, level: int, text: str, key: str) -> None:
        super().__init__()
        self.level = level
        self.text = text
        self.key = key
        self.width = 0
        self.height = 0

    def draw(self) -> None:
        self.canv.bookmarkPage(self.key)


class PillBadge(Flowable):
    def __init__(
        self,
        text: str,
        *,
        bg: colors.Color = NAVY_700,
        fg: colors.Color = WHITE,
        border: colors.Color | None = None,
        font_size: float = 7.6,
        pad_x: float = 8.0,
        height: float = 16.0,
    ) -> None:
        super().__init__()
        self.text = text
        self.bg = bg
        self.fg = fg
        self.border = border
        self.font_size = font_size
        self.pad_x = pad_x
        self.height = height
        tw = pdfmetrics.stringWidth(text, FONT_BOLD, font_size)
        self.width = tw + 2 * pad_x

    def draw(self) -> None:
        c = self.canv
        c.saveState()
        c.setFillColor(self.bg)
        if self.border:
            c.setStrokeColor(self.border)
            c.setLineWidth(0.75)
            c.roundRect(0, 0, self.width, self.height, self.height / 2, fill=1, stroke=1)
        else:
            c.roundRect(0, 0, self.width, self.height, self.height / 2, fill=1, stroke=0)
        c.setFillColor(self.fg)
        c.setFont(FONT_BOLD, self.font_size)
        c.drawCentredString(self.width / 2, (self.height - self.font_size) / 2 + 1.5, self.text)
        c.restoreState()


def make_qr_drawing(url: str, size: float = 68.0) -> Drawing:
    d = Drawing(size, size)
    d.add(Rect(0, 0, size, size, fillColor=WHITE, strokeColor=SLATE_300, strokeWidth=0.6))
    widget = qr.QrCodeWidget(url, barFillColor=NAVY_900, barBorder=2)
    bx1, by1, bx2, by2 = widget.getBounds()
    w = bx2 - bx1
    h = by2 - by1
    pad = 4.0
    sx = (size - 2 * pad) / w
    sy = (size - 2 * pad) / h
    inner = Drawing(size, size, transform=[sx, 0, 0, sy, pad - bx1 * sx, pad - by1 * sy])
    inner.add(widget)
    d.add(inner)
    return d


def chapter_opener(
    chapter_num: int,
    kicker: str,
    depth_badge: str,
    title: str,
    subtitle: str,
    objective_html: str,
    outcomes: list[str],
    styles: dict[str, Any],
    *,
    theme_name: str = "navy",
) -> list[Flowable]:
    theme = CHAPTER_THEMES.get(theme_name, CHAPTER_THEMES["navy"])
    primary, bg, border = theme["primary"], theme["bg"], theme["border"]
    key = f"mod_{chapter_num:02d}"

    top = Table(
        [[PillBadge(f"MODULE {chapter_num:02d}  |  {kicker.upper()}", bg=primary, fg=WHITE), PillBadge(depth_badge, bg=WHITE, fg=primary, border=border)]],
        colWidths=[CONTENT_WIDTH * 0.66, CONTENT_WIDTH * 0.34],
    )
    top.setStyle(TableStyle([("ALIGN", (1, 0), (1, 0), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))

    banner = Table(
        [[top], [Paragraph(escape(title), styles["h1_chapter"])], [Paragraph(escape(subtitle), styles["chapter_desc"])]],
        colWidths=[CONTENT_WIDTH],
    )
    banner.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 1.0, border),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 10),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
            ]
        )
    )

    rows = [[Paragraph(objective_html, styles["body"])], [Paragraph(f"<font color='{primary.hexval()}'><b>MODULE LEARNING OUTCOMES</b></font>", styles["callout_title"])]]
    for o in outcomes:
        rows.append([Paragraph(f"•  {o}", styles["bullet"])])

    outcomes_box = Table(rows, colWidths=[CONTENT_WIDTH])
    outcomes_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.85, SLATE_300),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 9),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
                ("TOPPADDING", (0, 1), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -2), 1),
            ]
        )
    )

    return [
        _TOCMarker(0, f"Module {chapter_num:02d}: {title}", key),
        KeepTogether([banner, Spacer(1, 7), outcomes_box, Spacer(1, 10)]),
    ]


def section_header(
    sec_num: str,
    tag: str,
    title: str,
    styles: dict[str, Any],
    *,
    tag_color: colors.Color = NAVY_700,
) -> list[Flowable]:
    key = f"sec_{sec_num.replace('.', '_')}"
    return [
        _TOCMarker(1, f"{sec_num} {title}", key),
        Spacer(1, 4),
        PillBadge(tag.upper(), bg=tag_color, fg=WHITE, font_size=7.0, height=14.5),
        Spacer(1, 3),
        Paragraph(escape(f"{sec_num} {title}"), styles["h2_section"]),
    ]


def stage_three_col_card(
    stage_title: str,
    what_to_validate: list[str],
    params_to_measure: list[str],
    how_trainer_teaches: list[str],
    styles: dict[str, Any],
    *,
    bar_color: colors.Color = NAVY_900,
) -> list[Flowable]:
    """Reference PDF #2 signature 3-column Stage Card (What to Validate | Parameters | How to Teach)."""
    def _bullets(items: list[str]) -> Paragraph:
        html = "<br/>".join(f"• {it}" for it in items)
        return Paragraph(html, styles["body_small"])

    c1, c2, c3 = CONTENT_WIDTH * 0.31, CONTENT_WIDTH * 0.31, CONTENT_WIDTH * 0.38
    tbl = Table(
        [
            [Paragraph(escape(stage_title), styles["stage_bar_title"]), "", ""],
            [
                Paragraph("<b>WHAT TO VALIDATE</b>", styles["stage_col_hdr"]),
                Paragraph("<b>PARAMETERS TO MEASURE</b>", styles["stage_col_hdr"]),
                Paragraph("<b>HOW A TRAINER CAN TEACH IT</b>", styles["stage_col_hdr"]),
            ],
            [_bullets(what_to_validate), _bullets(params_to_measure), _bullets(how_trainer_teaches)],
        ],
        colWidths=[c1, c2, c3],
        repeatRows=2,
    )
    tbl.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 0), (2, 0)),
                ("BACKGROUND", (0, 0), (2, 0), bar_color),
                ("BACKGROUND", (0, 1), (2, 1), SLATE_100),
                ("BACKGROUND", (0, 2), (2, 2), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.9, SLATE_300),
                ("INNERGRID", (0, 1), (-1, -1), 0.5, SLATE_300),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return [tbl, Spacer(1, 9)]


def callout_box(label: str, body_html: str, styles: dict[str, Any], *, kind: str = "info") -> Flowable:
    palettes = {
        "info": (NAVY_700, BLUE_50, BLUE_BORDER),
        "warn": (AMBER_ORANGE, AMBER_SOFT, AMBER_BORDER),
        "danger": (RED_700, RED_50, RED_BORDER),
        "tip": (TEAL_700, TEAL_50, TEAL_BORDER),
        "pass": (EMERALD_700, EMERALD_50, EMERALD_BORDER),
    }
    pill_col, bg, brd = palettes.get(kind, palettes["info"])
    tbl = Table(
        [[PillBadge(label.upper(), bg=pill_col, fg=WHITE)], [Paragraph(body_html, styles["body_small"])]],
        colWidths=[CONTENT_WIDTH],
    )
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.9, brd),
                ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("TOPPADDING", (0, 0), (0, 0), 8),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
                ("TOPPADDING", (0, 1), (-1, 1), 4),
            ]
        )
    )
    return KeepTogether([tbl, Spacer(1, 7)])


def do_avoid_pair(heading: str, do_items: list[str], avoid_items: list[str], styles: dict[str, Any]) -> Flowable:
    half_w = (CONTENT_WIDTH - 0.14 * inch) / 2

    def _side(pill_text: str, col: colors.Color, bg: colors.Color, brd: colors.Color, items: list[str]):
        rows = [[PillBadge(pill_text, bg=col, fg=WHITE)]]
        for it in items:
            rows.append([Paragraph(f"•  {it}", styles["body_small"])])
        t = Table(rows, colWidths=[half_w])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), bg),
                    ("BOX", (0, 0), (-1, -1), 0.9, brd),
                    ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                    ("TOPPADDING", (0, 0), (0, 0), 8),
                    ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
                    ("TOPPADDING", (0, 1), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -2), 2),
                ]
            )
        )
        return t

    left = _side("QE DO THIS", EMERALD_700, EMERALD_50, EMERALD_BORDER, do_items)
    right = _side("QE AVOID THIS", RED_700, RED_50, RED_BORDER, avoid_items)
    outer = Table([[left, "", right]], colWidths=[half_w, 0.14 * inch, half_w])
    outer.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return KeepTogether([Paragraph(f"<b>{escape(heading)}</b>", styles["h3_sub"]), outer, Spacer(1, 8)])


def styled_table(
    title: str | None,
    headers: list[str],
    rows: list[list[str]],
    col_ratios: list[float],
    styles: dict[str, Any],
    *,
    header_color: colors.Color = NAVY_900,
    bold_first_col: bool = True,
) -> list[Flowable]:
    col_widths = [CONTENT_WIDTH * r for r in col_ratios]
    data = [[Paragraph(escape(h), styles["tbl_header"]) for h in headers]]
    for r in rows:
        data.append(
            [
                Paragraph(val, styles["tbl_cell_bold"] if (idx == 0 and bold_first_col) else styles["tbl_cell"])
                for idx, val in enumerate(r)
            ]
        )
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_color),
        ("GRID", (0, 0), (-1, -1), 0.5, SLATE_300),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        cmds.append(("BACKGROUND", (0, i), (-1, i), WHITE if i % 2 == 1 else SLATE_50))
    tbl.setStyle(TableStyle(cmds))
    out: list[Flowable] = []
    if title:
        out.append(Paragraph(f"<b>{escape(title)}</b>", styles["h3_sub"]))
    out.extend([tbl, Spacer(1, 8)])
    return out


def code_block(title: str, code_text: str, styles: dict[str, Any], *, max_line_chars: int = 92) -> Flowable:
    wrapped: list[str] = []
    for raw in code_text.strip("\n").splitlines():
        if not raw:
            wrapped.append("")
        elif len(raw) <= max_line_chars:
            wrapped.append(raw)
        else:
            wrapped.extend(textwrap.wrap(raw, width=max_line_chars, subsequent_indent="    ", replace_whitespace=False))

    lines_per_row = 12
    data: list[list[Any]] = [[Paragraph(escape(title), styles["code_hdr"])]]
    for start in range(0, max(1, len(wrapped)), lines_per_row):
        block = wrapped[start : start + lines_per_row]
        html = "<br/>".join(escape(ln).replace(" ", "&nbsp;") if ln else "&nbsp;" for ln in block)
        data.append([Paragraph(html, styles["code"])])

    tbl = Table(data, colWidths=[CONTENT_WIDTH], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#1E293B")),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#0B1120")),
                ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#334155")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (0, 0), 6),
                ("BOTTOMPADDING", (0, 0), (0, 0), 6),
                ("TOPPADDING", (0, 1), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
            ]
        )
    )
    if len(wrapped) <= 24:
        return KeepTogether([tbl, Spacer(1, 7)])
    return tbl


def printable_checklist(
    title: str,
    rows: list[list[str]],
    styles: dict[str, Any],
    *,
    header_color: colors.Color = EMERALD_700,
) -> list[Flowable]:
    return styled_table(
        title,
        ["Done", "QE Validation Check Item", "Target / Metric Gate", "Owner"],
        rows,
        [0.08, 0.50, 0.27, 0.15],
        styles,
        header_color=header_color,
    )
