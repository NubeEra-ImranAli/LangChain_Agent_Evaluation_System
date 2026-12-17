"""Design tokens, typography, and corporate QE chapter themes for the RAG & CSL Training Manual."""

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle

# Core Palette (blending Reference PDF #1 Amber/Dark + Reference PDF #2 Navy/Teal)
NAVY_900 = colors.HexColor("#0F233D")
NAVY_700 = colors.HexColor("#1E3A5F")
AMBER_ORANGE = colors.HexColor("#EA580C")
AMBER_SOFT = colors.HexColor("#FFF7ED")
AMBER_BORDER = colors.HexColor("#FDBA74")
TEAL_700 = colors.HexColor("#0F766E")
TEAL_50 = colors.HexColor("#F0FDFA")
TEAL_BORDER = colors.HexColor("#5EEAD4")
BLUE_700 = colors.HexColor("#1D4ED8")
BLUE_50 = colors.HexColor("#EFF6FF")
BLUE_BORDER = colors.HexColor("#93C5FD")
INDIGO_700 = colors.HexColor("#4338CA")
INDIGO_50 = colors.HexColor("#EEF2FF")
INDIGO_BORDER = colors.HexColor("#A5B4FC")
EMERALD_700 = colors.HexColor("#047857")
EMERALD_50 = colors.HexColor("#ECFDF5")
EMERALD_BORDER = colors.HexColor("#6EE7B7")
RED_700 = colors.HexColor("#B91C1C")
RED_50 = colors.HexColor("#FEF2F2")
RED_BORDER = colors.HexColor("#FCA5A5")

SLATE_900 = colors.HexColor("#0F172A")
SLATE_700 = colors.HexColor("#334155")
SLATE_600 = colors.HexColor("#475569")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_100 = colors.HexColor("#F1F5F9")
SLATE_50 = colors.HexColor("#F8FAFC")
WHITE = colors.white

TOP_ACCENT_BAR = [NAVY_900, TEAL_700, AMBER_ORANGE, INDIGO_700]

FONT_REG = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_ITALIC = "Helvetica-Oblique"
FONT_MONO = "Courier"

CHAPTER_THEMES = {
    "navy": {"primary": NAVY_700, "bg": BLUE_50, "border": BLUE_BORDER},
    "amber": {"primary": AMBER_ORANGE, "bg": AMBER_SOFT, "border": AMBER_BORDER},
    "teal": {"primary": TEAL_700, "bg": TEAL_50, "border": TEAL_BORDER},
    "indigo": {"primary": INDIGO_700, "bg": INDIGO_50, "border": INDIGO_BORDER},
    "emerald": {"primary": EMERALD_700, "bg": EMERALD_50, "border": EMERALD_BORDER},
}


def get_styles() -> dict:
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            fontName=FONT_BOLD,
            fontSize=24,
            leading=29,
            textColor=NAVY_900,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            fontName=FONT_REG,
            fontSize=10.5,
            leading=15,
            textColor=SLATE_700,
        ),
        "h1_chapter": ParagraphStyle(
            "H1Chapter",
            fontName=FONT_BOLD,
            fontSize=17.5,
            leading=22,
            textColor=SLATE_900,
            spaceBefore=2,
            spaceAfter=4,
        ),
        "chapter_desc": ParagraphStyle(
            "ChapterDesc",
            fontName=FONT_REG,
            fontSize=9.5,
            leading=13.5,
            textColor=SLATE_700,
        ),
        "h2_section": ParagraphStyle(
            "H2Section",
            fontName=FONT_BOLD,
            fontSize=12.8,
            leading=16.5,
            textColor=NAVY_900,
            spaceBefore=6,
            spaceAfter=4,
        ),
        "h3_sub": ParagraphStyle(
            "H3Sub",
            fontName=FONT_BOLD,
            fontSize=10.0,
            leading=13.5,
            textColor=SLATE_900,
            spaceBefore=4,
            spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "Body",
            fontName=FONT_REG,
            fontSize=9.4,
            leading=13.8,
            textColor=SLATE_700,
            spaceAfter=6,
        ),
        "body_small": ParagraphStyle(
            "BodySmall",
            fontName=FONT_REG,
            fontSize=8.6,
            leading=12.2,
            textColor=SLATE_700,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            fontName=FONT_REG,
            fontSize=8.8,
            leading=12.5,
            textColor=SLATE_700,
            leftIndent=8,
        ),
        "stage_col_hdr": ParagraphStyle(
            "StageColHdr",
            fontName=FONT_BOLD,
            fontSize=8.0,
            leading=10.5,
            textColor=NAVY_900,
        ),
        "stage_bar_title": ParagraphStyle(
            "StageBarTitle",
            fontName=FONT_BOLD,
            fontSize=9.5,
            leading=12.5,
            textColor=WHITE,
        ),
        "tbl_header": ParagraphStyle(
            "TblHeader",
            fontName=FONT_BOLD,
            fontSize=8.4,
            leading=11.0,
            textColor=WHITE,
        ),
        "tbl_cell": ParagraphStyle(
            "TblCell",
            fontName=FONT_REG,
            fontSize=8.3,
            leading=11.6,
            textColor=SLATE_700,
        ),
        "tbl_cell_bold": ParagraphStyle(
            "TblCellBold",
            fontName=FONT_BOLD,
            fontSize=8.3,
            leading=11.6,
            textColor=SLATE_900,
        ),
        "code_hdr": ParagraphStyle(
            "CodeHdr",
            fontName=FONT_BOLD,
            fontSize=8.2,
            leading=11,
            textColor=colors.HexColor("#93C5FD"),
        ),
        "code": ParagraphStyle(
            "Code",
            fontName=FONT_MONO,
            fontSize=7.4,
            leading=9.8,
            textColor=colors.HexColor("#E2E8F0"),
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            fontName=FONT_BOLD,
            fontSize=8.8,
            leading=11.5,
            textColor=NAVY_900,
        ),
        "toc_l0": ParagraphStyle(
            "TOCL0",
            fontName=FONT_BOLD,
            fontSize=9.8,
            leading=14,
            leftIndent=0,
            spaceBefore=6,
            textColor=NAVY_900,
        ),
        "toc_l1": ParagraphStyle(
            "TOCL1",
            fontName=FONT_REG,
            fontSize=8.6,
            leading=12,
            leftIndent=14,
            textColor=SLATE_600,
        ),
    }
