"""Visual design tokens, color palettes, and ReportLab ParagraphStyles."""

from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle

# Core Brand Colors (matching reference manual aesthetic)
NAVY_DARK = colors.HexColor("#0B1120")
SLATE_900 = colors.HexColor("#0F172A")
SLATE_800 = colors.HexColor("#1E293B")
SLATE_700 = colors.HexColor("#334155")
SLATE_600 = colors.HexColor("#475569")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_200 = colors.HexColor("#E2E8F0")
SLATE_100 = colors.HexColor("#F1F5F9")
SLATE_50 = colors.HexColor("#F8FAFC")
WHITE = colors.white

INDIGO_700 = colors.HexColor("#4338CA")
INDIGO_600 = colors.HexColor("#4F46E5")
INDIGO_500 = colors.HexColor("#6366F1")
INDIGO_100 = colors.HexColor("#E0E7FF")
INDIGO_50 = colors.HexColor("#EEF2FF")

PURPLE_900 = colors.HexColor("#3B0764")
PURPLE_700 = colors.HexColor("#6D28D9")
PURPLE_100 = colors.HexColor("#EDE9FE")
PURPLE_50 = colors.HexColor("#F5F3FF")

TEAL_700 = colors.HexColor("#0F766E")
TEAL_600 = colors.HexColor("#0D9488")
TEAL_500 = colors.HexColor("#14B8A6")
TEAL_50 = colors.HexColor("#F0FDFA")

EMERALD_700 = colors.HexColor("#047857")
EMERALD_600 = colors.HexColor("#059669")
EMERALD_100 = colors.HexColor("#D1FAE5")
EMERALD_50 = colors.HexColor("#ECFDF5")

BLUE_700 = colors.HexColor("#1D4ED8")
BLUE_600 = colors.HexColor("#2563EB")
BLUE_50 = colors.HexColor("#EFF6FF")

SKY_500 = colors.HexColor("#0EA5E9")

AMBER_700 = colors.HexColor("#B45309")
AMBER_600 = colors.HexColor("#D97706")
AMBER_100 = colors.HexColor("#FEF3C7")
AMBER_50 = colors.HexColor("#FFFBEB")

RED_700 = colors.HexColor("#B91C1C")
RED_600 = colors.HexColor("#DC2626")
RED_100 = colors.HexColor("#FEE2E2")
RED_50 = colors.HexColor("#FEF2F2")

# Top 4-segment rainbow accent strip colors
RAINBOW_BAR = [INDIGO_600, SKY_500, EMERALD_600, AMBER_600]

# Rotating chapter header themes
CHAPTER_THEMES = {
    "purple": {"primary": PURPLE_700, "bg": PURPLE_50, "border": colors.HexColor("#C4B5FD")},
    "cobalt": {"primary": BLUE_600, "bg": BLUE_50, "border": colors.HexColor("#93C5FD")},
    "emerald": {"primary": EMERALD_600, "bg": EMERALD_50, "border": colors.HexColor("#6EE7B7")},
    "indigo": {"primary": INDIGO_600, "bg": INDIGO_50, "border": colors.HexColor("#A5B4FC")},
    "amber": {"primary": AMBER_600, "bg": AMBER_50, "border": colors.HexColor("#FCD34D")},
    "teal": {"primary": TEAL_600, "bg": TEAL_50, "border": colors.HexColor("#5EEAD4")},
}

FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_ITALIC = "Helvetica-Oblique"
FONT_MONO = "Courier"
FONT_MONO_BOLD = "Courier-Bold"


def get_styles() -> dict[str, ParagraphStyle]:
    """Build reusable ParagraphStyle dictionary for all manual elements."""
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            fontName=FONT_BOLD,
            fontSize=27,
            leading=32,
            textColor=SLATE_900,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            fontName=FONT_REGULAR,
            fontSize=11.5,
            leading=16.5,
            textColor=SLATE_600,
        ),
        "h1_chapter": ParagraphStyle(
            "H1Chapter",
            fontName=FONT_BOLD,
            fontSize=18.5,
            leading=23,
            textColor=SLATE_900,
            spaceAfter=3,
        ),
        "chapter_desc": ParagraphStyle(
            "ChapterDesc",
            fontName=FONT_REGULAR,
            fontSize=9.8,
            leading=13.5,
            textColor=SLATE_600,
        ),
        "h2_section": ParagraphStyle(
            "H2Section",
            fontName=FONT_BOLD,
            fontSize=14.5,
            leading=18.5,
            textColor=SLATE_900,
            spaceBefore=4,
            spaceAfter=5,
        ),
        "h3_sub": ParagraphStyle(
            "H3Sub",
            fontName=FONT_BOLD,
            fontSize=11.2,
            leading=15,
            textColor=SLATE_800,
            spaceBefore=6,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "Body",
            fontName=FONT_REGULAR,
            fontSize=9.5,
            leading=14,
            textColor=SLATE_700,
            spaceAfter=5,
        ),
        "body_small": ParagraphStyle(
            "BodySmall",
            fontName=FONT_REGULAR,
            fontSize=8.7,
            leading=12.4,
            textColor=SLATE_700,
            spaceAfter=3,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            fontName=FONT_REGULAR,
            fontSize=9.3,
            leading=13.5,
            textColor=SLATE_700,
            leftIndent=14,
            firstLineIndent=-9,
            spaceAfter=3.5,
        ),
        "caption": ParagraphStyle(
            "Caption",
            fontName=FONT_ITALIC,
            fontSize=8.4,
            leading=11.5,
            textColor=SLATE_500,
            alignment=TA_CENTER,
            spaceBefore=3,
            spaceAfter=7,
        ),
        "code": ParagraphStyle(
            "Code",
            fontName=FONT_MONO,
            fontSize=7.9,
            leading=10.8,
            textColor=colors.HexColor("#E2E8F0"),
        ),
        "code_light": ParagraphStyle(
            "CodeLight",
            fontName=FONT_MONO,
            fontSize=8.0,
            leading=11.0,
            textColor=SLATE_800,
        ),
        "tbl_header": ParagraphStyle(
            "TblHeader",
            fontName=FONT_BOLD,
            fontSize=8.6,
            leading=11.5,
            textColor=WHITE,
        ),
        "tbl_cell": ParagraphStyle(
            "TblCell",
            fontName=FONT_REGULAR,
            fontSize=8.4,
            leading=11.6,
            textColor=SLATE_700,
        ),
        "tbl_cell_bold": ParagraphStyle(
            "TblCellBold",
            fontName=FONT_BOLD,
            fontSize=8.4,
            leading=11.6,
            textColor=SLATE_900,
        ),
        "toc_l0": ParagraphStyle(
            "TOCL0",
            fontName=FONT_BOLD,
            fontSize=10.2,
            leading=15,
            textColor=SLATE_900,
            leftIndent=0,
            spaceBefore=5,
            spaceAfter=2,
        ),
        "toc_l1": ParagraphStyle(
            "TOCL1",
            fontName=FONT_REGULAR,
            fontSize=8.9,
            leading=13.2,
            textColor=SLATE_600,
            leftIndent=16,
            spaceAfter=1.5,
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            fontName=FONT_BOLD,
            fontSize=9.2,
            leading=12.5,
            textColor=SLATE_900,
            spaceAfter=2,
        ),
        "right_muted": ParagraphStyle(
            "RightMuted",
            fontName=FONT_REGULAR,
            fontSize=8.5,
            leading=11,
            textColor=SLATE_500,
            alignment=TA_RIGHT,
        ),
    }
