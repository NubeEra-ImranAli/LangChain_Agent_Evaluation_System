"""Reusable ReportLab Flowables matching the reference training manual design."""

from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Any

from PIL import Image as PILImage
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.units import inch, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    Flowable,
    Image,
    KeepTogether,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from styles import (
    AMBER_50,
    AMBER_100,
    AMBER_600,
    AMBER_700,
    BLUE_50,
    BLUE_600,
    CHAPTER_THEMES,
    EMERALD_50,
    EMERALD_100,
    EMERALD_600,
    EMERALD_700,
    FONT_BOLD,
    FONT_MONO,
    FONT_MONO_BOLD,
    FONT_REGULAR,
    INDIGO_50,
    INDIGO_100,
    INDIGO_500,
    INDIGO_600,
    INDIGO_700,
    NAVY_DARK,
    PURPLE_50,
    PURPLE_700,
    PURPLE_900,
    RED_50,
    RED_600,
    RED_700,
    SLATE_50,
    SLATE_100,
    SLATE_200,
    SLATE_300,
    SLATE_500,
    SLATE_600,
    SLATE_700,
    SLATE_800,
    SLATE_900,
    TEAL_50,
    TEAL_600,
    WHITE,
)

CONTENT_WIDTH = 7.05 * inch  # A4 8.27" - 2 * 0.61" margins


class PillBadge(Flowable):
    """Inline rounded pill tag (used for kickers, role badges, and labels)."""

    def __init__(
        self,
        text: str,
        *,
        bg: colors.Color = INDIGO_600,
        fg: colors.Color = WHITE,
        border: colors.Color | None = None,
        font_size: float = 7.4,
        height: float = 15.5,
        pad_x: float = 8.0,
    ) -> None:
        super().__init__()
        self.text = text
        self.bg = bg
        self.fg = fg
        self.border = border
        self.font_size = font_size
        self.height = height
        self.pad_x = pad_x
        text_w = pdfmetrics.stringWidth(text, FONT_BOLD, font_size)
        self.width = max(28.0, text_w + 2 * pad_x)

    def draw(self) -> None:
        c = self.canv
        c.saveState()
        c.setFillColor(self.bg)
        if self.border is not None:
            c.setStrokeColor(self.border)
            c.setLineWidth(0.7)
            stroke = 1
        else:
            stroke = 0
        c.roundRect(0, 0, self.width, self.height, self.height / 2, fill=1, stroke=stroke)
        c.setFillColor(self.fg)
        c.setFont(FONT_BOLD, self.font_size)
        c.drawCentredString(self.width / 2, (self.height - self.font_size) / 2 + 1.5, self.text)
        c.restoreState()


class AccentRule(Flowable):
    """Two-tone horizontal accent rule like the reference cover & dividers."""

    def __init__(self, width: float = 140, height: float = 3.2) -> None:
        super().__init__()
        self.width = width
        self.height = height

    def draw(self) -> None:
        c = self.canv
        c.saveState()
        c.setFillColor(PURPLE_700)
        c.rect(0, 0, self.width * 0.62, self.height, fill=1, stroke=0)
        c.setFillColor(TEAL_600)
        c.rect(self.width * 0.66, 0, self.width * 0.34, self.height, fill=1, stroke=0)
        c.restoreState()


class BookmarkHeading(Flowable):
    """Invisible bookmark + TOC entry emitter paired with visual headings."""

    def __init__(self, title: str, key: str, level: int = 0) -> None:
        super().__init__()
        self.title = title
        self.key = key
        self.level = level
        self.width = 0
        self.height = 0

    def draw(self) -> None:
        self.canv.bookmarkPage(self.key)
        self.canv.addOutlineEntry(self.title, self.key, level=self.level, closed=(self.level > 0))


def make_qr_drawing(url: str, size: float = 72) -> Drawing:
    """Create a crisp vector QR code widget on a white square background."""
    from reportlab.graphics.shapes import Rect

    widget = qr.QrCodeWidget(url)
    bounds = widget.getBounds()
    w = bounds[2] - bounds[0]
    h = bounds[3] - bounds[1]
    d = Drawing(size, size)
    d.add(Rect(0, 0, size, size, rx=4, ry=4, fillColor=WHITE, strokeWidth=0))
    inner = Drawing(size, size, transform=[size / w, 0, 0, size / h, 0, 0])
    inner.add(widget)
    d.add(inner)
    return d


def chapter_opener(
    chapter_num: int,
    kicker: str,
    audience: str,
    title: str,
    subtitle: str,
    intro_text: str,
    outcomes: list[str],
    styles: dict[str, Any],
    *,
    theme_name: str = "purple",
) -> list[Flowable]:
    """Render reference-style Chapter Header Banner + Intro & Key Outcomes box."""
    theme = CHAPTER_THEMES.get(theme_name, CHAPTER_THEMES["purple"])
    primary = theme["primary"]
    bg = theme["bg"]
    border = theme["border"]

    key = f"chap_{chapter_num:02d}"
    top_bar = Table(
        [
            [
                PillBadge(f"MODULE {chapter_num:02d}  |  {kicker.upper()}", bg=primary, fg=WHITE),
                PillBadge(audience, bg=WHITE, fg=primary, border=border),
            ]
        ],
        colWidths=[CONTENT_WIDTH * 0.68, CONTENT_WIDTH * 0.28],
    )
    top_bar.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (0, 0), "LEFT"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )

    banner_tbl = Table(
        [
            [top_bar],
            [Paragraph(escape(title), styles["h1_chapter"])],
            [Paragraph(escape(subtitle), styles["chapter_desc"])],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    banner_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 1.0, border),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 10),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 11),
                ("TOPPADDING", (0, 1), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, 1), 2),
            ]
        )
    )

    outcome_rows = [[Paragraph(intro_text, styles["body"])]]
    outcome_rows.append(
        [
            Paragraph(
                "<b>KEY LEARNING OUTCOMES IN THIS MODULE</b>",
                ParagraphStyle_like(styles["callout_title"], color=primary, font_size=8.6),
            )
        ]
    )
    for item in outcomes:
        outcome_rows.append([Paragraph(f"•  {item}", styles["bullet"])])

    intro_box = Table(outcome_rows, colWidths=[CONTENT_WIDTH])
    intro_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                ("BOX", (0, 0), (-1, -1), 0.85, SLATE_300),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
                ("TOPPADDING", (0, 0), (0, 0), 10),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
                ("TOPPADDING", (0, 1), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -2), 1),
            ]
        )
    )

    bm = BookmarkHeading(f"Module {chapter_num:02d}: {title}", key, level=0)
    # Tag title paragraph for TableOfContents listener
    toc_marker = _TOCParagraphMarker(f"Module {chapter_num:02d}: {title}", level=0, key=key)

    return [bm, toc_marker, banner_tbl, Spacer(1, 8), intro_box, Spacer(1, 10)]


class _TOCParagraphMarker(Flowable):
    """Zero-height marker notifying DocTemplate TOC collector cleanly."""

    def __init__(self, text: str, level: int, key: str) -> None:
        super().__init__()
        self.text = text
        self.level = level
        self.key = key
        self.width = 0
        self.height = 0

    def draw(self) -> None:
        pass


def ParagraphStyle_like(base, *, color=None, font_size=None):
    from reportlab.lib.styles import ParagraphStyle

    return ParagraphStyle(
        base.name + "_var",
        parent=base,
        textColor=color if color is not None else base.textColor,
        fontSize=font_size if font_size is not None else base.fontSize,
    )


def section_header(
    sec_num: str,
    tag_label: str,
    title: str,
    styles: dict[str, Any],
    *,
    tag_color: colors.Color = INDIGO_600,
) -> list[Flowable]:
    """Render pill tag + numbered section title with TOC marker."""
    key = f"sec_{sec_num.replace('.', '_')}"
    full_title = f"{sec_num} {title}"
    return [
        Spacer(1, 6),
        BookmarkHeading(full_title, key, level=1),
        _TOCParagraphMarker(full_title, level=1, key=key),
        PillBadge(tag_label.upper(), bg=tag_color, fg=WHITE),
        Spacer(1, 3),
        Paragraph(escape(full_title), styles["h2_section"]),
    ]


def step_card(
    step_label: str,
    title: str,
    role_badge: str,
    intro: str,
    bullets: list[str],
    tip: str | None,
    styles: dict[str, Any],
    *,
    accent: colors.Color = INDIGO_600,
    bg: colors.Color = BLUE_50,
    border: colors.Color = colors.HexColor("#BFDBFE"),
) -> Flowable:
    """Rounded Step / Action Card styled after Reference Page 5 & 15."""
    header_tbl = Table(
        [
            [
                PillBadge(step_label.upper(), bg=accent, fg=WHITE),
                Paragraph(f"<b>{escape(title)}</b>", styles["h3_sub"]),
                PillBadge(role_badge, bg=WHITE, fg=accent, border=border),
            ]
        ],
        colWidths=[0.88 * inch, CONTENT_WIDTH - 2.38 * inch, 1.32 * inch],
    )
    header_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (2, 0), (2, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )

    rows: list[list[Any]] = [[header_tbl]]
    if intro:
        rows.append([Paragraph(intro, styles["body_small"])])
    for b in bullets:
        rows.append([Paragraph(f"->  {b}", styles["bullet"])])
    if tip:
        tip_tbl = Table(
            [[Paragraph(f"<b>Tip:</b> {tip}", styles["body_small"])]],
            colWidths=[CONTENT_WIDTH - 0.36 * inch],
        )
        tip_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), AMBER_50),
                    ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#FCD34D")),
                    ("ROUNDEDCORNERS", [5, 5, 5, 5]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        rows.append([tip_tbl])

    card = Table(rows, colWidths=[CONTENT_WIDTH])
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.9, border),
                ("ROUNDEDCORNERS", [8, 8, 8, 8]),
                ("LEFTPADDING", (0, 0), (-1, -1), 11),
                ("RIGHTPADDING", (0, 0), (-1, -1), 11),
                ("TOPPADDING", (0, 0), (0, 0), 9),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
                ("TOPPADDING", (0, 1), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -2), 2),
            ]
        )
    )
    return KeepTogether([card, Spacer(1, 7)])


def callout_box(
    label: str,
    body_html: str,
    styles: dict[str, Any],
    *,
    kind: str = "info",
) -> Flowable:
    """Highlighted Trainer Note, Warning, or Governance Banner."""
    palettes = {
        "info": (INDIGO_600, INDIGO_50, colors.HexColor("#A5B4FC")),
        "tip": (TEAL_600, TEAL_50, colors.HexColor("#5EEAD4")),
        "warn": (AMBER_600, AMBER_50, colors.HexColor("#FCD34D")),
        "danger": (RED_600, RED_50, colors.HexColor("#FCA5A5")),
        "trainer": (PURPLE_700, PURPLE_50, colors.HexColor("#C4B5FD")),
    }
    pill_col, bg, border = palettes.get(kind, palettes["info"])
    tbl = Table(
        [
            [PillBadge(label.upper(), bg=pill_col, fg=WHITE)],
            [Paragraph(body_html, styles["body_small"])],
        ],
        colWidths=[CONTENT_WIDTH],
    )
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.9, border),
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


def do_avoid_pair(
    heading: str,
    do_items: list[str],
    avoid_items: list[str],
    styles: dict[str, Any],
) -> Flowable:
    """Side-by-side DO THIS (green) vs AVOID THIS (red) cards matching Page 9/16/20."""
    half_w = (CONTENT_WIDTH - 0.14 * inch) / 2

    def _make_side(pill_text: str, pill_col: colors.Color, bg: colors.Color, border: colors.Color, items: list[str]):
        rows = [[PillBadge(pill_text, bg=pill_col, fg=WHITE)]]
        for it in items:
            rows.append([Paragraph(f"•  {it}", styles["body_small"])])
        t = Table(rows, colWidths=[half_w])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), bg),
                    ("BOX", (0, 0), (-1, -1), 0.9, border),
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

    left = _make_side("DO THIS (BEST PRACTICE)", EMERALD_600, EMERALD_50, colors.HexColor("#86EFAC"), do_items)
    right = _make_side("AVOID THIS (COMMON MISTAKE)", RED_600, RED_50, colors.HexColor("#FCA5A5"), avoid_items)

    outer = Table([[left, "", right]], colWidths=[half_w, 0.14 * inch, half_w])
    outer.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return KeepTogether(
        [
            Paragraph(f"<b>{escape(heading)}</b>", styles["h3_sub"]),
            outer,
            Spacer(1, 8),
        ]
    )


def styled_table(
    title: str | None,
    headers: list[str],
    rows: list[list[str]],
    col_ratios: list[float],
    styles: dict[str, Any],
    *,
    header_color: colors.Color = INDIGO_600,
    alt_bg: colors.Color = SLATE_50,
    bold_first_col: bool = True,
) -> list[Flowable]:
    """Multi-page capable styled table with repeating header row."""
    col_widths = [CONTENT_WIDTH * r for r in col_ratios]
    data = [[Paragraph(escape(h), styles["tbl_header"]) for h in headers]]
    for row in rows:
        data.append(
            [
                Paragraph(
                    val,
                    styles["tbl_cell_bold"] if (c_idx == 0 and bold_first_col) else styles["tbl_cell"],
                )
                for c_idx, val in enumerate(row)
            ]
        )

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    style_cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_color),
        ("GRID", (0, 0), (-1, -1), 0.5, SLATE_300),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    for r_idx in range(1, len(data)):
        bg = WHITE if r_idx % 2 == 1 else alt_bg
        style_cmds.append(("BACKGROUND", (0, r_idx), (-1, r_idx), bg))
    tbl.setStyle(TableStyle(style_cmds))

    out: list[Flowable] = []
    if title:
        out.append(Paragraph(f"<b>{escape(title)}</b>", styles["h3_sub"]))
    out.extend([tbl, Spacer(1, 8)])
    return out


def code_block(
    filename: str,
    code_text: str,
    styles: dict[str, Any],
    *,
    max_line_chars: int = 86,
) -> Flowable:
    """Dark slate code block with filename bar and page-splittable monospace lines."""
    wrapped_lines: list[str] = []
    for raw_line in code_text.rstrip().splitlines():
        if len(raw_line) <= max_line_chars:
            wrapped_lines.append(raw_line)
        else:
            cur = raw_line
            while len(cur) > max_line_chars:
                cut = cur.rfind(" ", 0, max_line_chars)
                if cut <= 20:
                    cut = max_line_chars
                wrapped_lines.append(cur[:cut])
                cur = "    " + cur[cut:].lstrip()
            wrapped_lines.append(cur)

    rows = [
        [
            Paragraph(
                f"<font color='#A5B4FC'><b>{escape(filename)}</b></font>",
                styles["code"],
            )
        ]
    ]
    for line in wrapped_lines:
        html_line = escape(line).replace(" ", "&nbsp;") if line else "&nbsp;"
        rows.append([Paragraph(html_line, styles["code"])])

    tbl = Table(rows, colWidths=[CONTENT_WIDTH], repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), SLATE_800),
                ("BACKGROUND", (0, 1), (-1, -1), SLATE_900),
                ("BOX", (0, 0), (-1, -1), 0.8, SLATE_700),
                ("LINEBELOW", (0, 0), (0, 0), 0.5, SLATE_700),
                ("ROUNDEDCORNERS", [6, 6, 6, 6]),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (0, 0), 5),
                ("BOTTOMPADDING", (0, 0), (0, 0), 5),
                ("TOPPADDING", (0, 1), (-1, -1), 0.5),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 0.5),
                ("TOPPADDING", (0, 1), (0, 1), 6),
                ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
            ]
        )
    )
    if len(wrapped_lines) <= 28:
        return KeepTogether([tbl, Spacer(1, 7)])
    return tbl


def module_checklist(
    chapter_num: int,
    steps: list[tuple[str, str, str]],
    styles: dict[str, Any],
) -> list[Flowable]:
    """Green-header Operational Sign-Off Checklist at the end of each module."""
    rows = [[num, text, owner] for num, text, owner in steps]
    return styled_table(
        f"Module {chapter_num:02d} Trainer & Learner Sign-Off Checklist",
        ["Done", "Verification Step / Lab Milestone", "Owner / Role"],
        rows,
        [0.09, 0.70, 0.21],
        styles,
        header_color=EMERALD_600,
        alt_bg=EMERALD_50,
    )


def framed_image(
    img_path: Path,
    caption: str,
    styles: dict[str, Any],
    *,
    max_width: float = CONTENT_WIDTH - 0.3 * inch,
    max_height: float = 3.2 * inch,
    bg: colors.Color = WHITE,
) -> list[Flowable]:
    """Embed an image cleanly inside a rounded frame preserving exact aspect ratio."""
    with PILImage.open(img_path) as im:
        iw, ih = im.size
    scale = min(max_width / iw, max_height / ih)
    dw, dh = iw * scale, ih * scale

    img = Image(str(img_path), width=dw, height=dh)
    box = Table([[img]], colWidths=[CONTENT_WIDTH])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg),
                ("BOX", (0, 0), (-1, -1), 0.85, SLATE_300),
                ("ROUNDEDCORNERS", [7, 7, 7, 7]),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return [KeepTogether([box, Paragraph(escape(caption), styles["caption"])])]
