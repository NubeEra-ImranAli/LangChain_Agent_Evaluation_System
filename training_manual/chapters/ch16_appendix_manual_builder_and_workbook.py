"""Module 16 (Appendix C): Modular PDF Generator Architecture & Printable Cohort Workbook."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    module_checklist,
    section_header,
    step_card,
    styled_table,
)
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=16,
            kicker="APPENDIX C · MANUAL BUILDER & WORKBOOK",
            audience="Trainers & Curriculum Maintainers",
            title="Customizing This Training Manual & Printable Learner Workbook",
            subtitle=(
                "Complete developer guide to training_manual/ (styles, reusable flowables, vector diagrams, "
                "chapter modules, multi-pass TOC compilation) plus printable workshop self-study sheets."
            ),
            intro_text=(
                "A key design requirement of this documentation suite is <b>easy regeneration without HTML</b>: every cover, "
                "diagram, table, code card, and running footer is constructed purely in Python + ReportLab. Whenever your "
                "organization adds a new tool, updates the model gateway, or expands the dataset, you can update a single "
                "chapter file inside <code>training_manual/chapters/</code> and rebuild the 100+ page PDF in seconds."
            ),
            outcomes=[
                "Understand how build_manual.py orchestrates a two-pass multiBuild for exact TOC page numbers.",
                "Reuse custom components (chapter_opener, step_card, do_avoid_pair, styled_table, code_block).",
                "Create new vector flowcharts in diagrams.py without external diagram tools.",
                "Add a Module 17 cleanly to chapters/__init__.py and regenerate the manual.",
                "Print and distribute the included Learner Self-Assessment &amp; Pre-Flight Checklists.",
            ],
            styles=styles,
            theme_name="cobalt",
        )
    )

    # 16.1
    story.extend(section_header("16.1", "PDF ENGINE ARCHITECTURE", "How build_manual.py Uses Multi-Pass ReportLab Rendering", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Generating a clean 100+ page technical manual with an accurate Table of Contents and <i>Page X of Y</i> footers "
            "requires two compilation passes. On Pass 1, ReportLab lays out every flowable to discover the exact page number "
            "of each chapter and section (<code>_TOCParagraphMarker</code> -&gt; <code>self.notify('TOCEntry', ...)</code>), recording the final total "
            "page count inside <code>afterPage()</code>. On Pass 2, <code>NumberedManualDocTemplate</code> renders the Table of Contents and footer "
            "strings with exact page references.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 16.1 — Reusable Flowables in training_manual/components.py",
            ["Helper Function / Class", "Visual Element Produced", "Key Arguments"],
            [
                ["chapter_opener(...)", "Tinted chapter banner + Intro &amp; Key Outcomes box", "chapter_num, kicker, audience, title, subtitle, outcomes, theme_name"],
                ["section_header(...)", "Colored pill tag + numbered heading + TOC bookmark", "sec_num, tag_label, title, tag_color"],
                ["step_card(...)", "Rounded step card with role badge, arrows &amp; amber Tip box", "step_label, title, role_badge, intro, bullets, tip"],
                ["callout_box(...)", "Highlighted Trainer Note, Warning, or Info card", "label, body_html, kind ('info'|'tip'|'warn'|'danger'|'trainer')"],
                ["do_avoid_pair(...)", "Side-by-side Green (DO THIS) vs. Red (AVOID THIS) cards", "heading, do_items, avoid_items"],
                ["styled_table(...)", "Repeating-header table with alternating row striping", "title, headers, rows, col_ratios, header_color"],
                ["code_block(...)", "Dark-slate monospace card with auto-wrapped lines &amp; page split", "filename, code_text, max_line_chars"],
                ["framed_image(...)", "Aspect-ratio-preserving image inside rounded card + caption", "img_path, caption, max_width, max_height"],
                ["module_checklist(...)", "Green-header Trainer &amp; Learner Sign-Off Checklist", "chapter_num, steps (3-tuples of done, text, owner)"],
            ],
            [0.24, 0.38, 0.38],
            styles,
            header_color=BLUE_600,
        )
    )

    # 16.2 Adding a New Chapter
    story.extend(section_header("16.2", "EXTENDING THE MANUAL", "Step-by-Step: Adding a New Chapter & Recompiling", styles, tag_color=INDIGO_600))
    story.append(
        step_card(
            "STEP 1",
            "Create chapters/ch17_custom_topic.py",
            "Manual Maintainer",
            "Copy any existing chapter file and implement build_chapter(styles: dict, assets_dir: Path) -> list:",
            [
                "Start with chapter_opener(chapter_num=17, ...) to emit the Module banner and automatic TOC Level-0 bookmark.",
                "Add numbered subsections using section_header('17.1', 'TAG', 'Heading', styles) for TOC Level-1 entries.",
                "Use styled_table, code_block, step_card, and module_checklist for consistent corporate styling.",
            ],
            "Escape literal ampersands inside Paragraph text as &amp; (headers in styled_table are escaped automatically).",
            styles,
            accent=INDIGO_600,
        )
    )
    story.append(
        step_card(
            "STEP 2",
            "Register Chapter & Run build_manual.py",
            "Manual Maintainer",
            "Import your new module inside chapters/__init__.py and regenerate the PDF cleanly:",
            [
                "Add ch17_custom_topic.build_chapter to CHAPTER_BUILDERS inside chapters/__init__.py.",
                "Run: cd training_manual && python build_manual.py",
                "Inspect the output PDF page count printed on stdout and verify TOC entries updated automatically.",
            ],
            None,
            styles,
            accent=EMERALD_600,
        )
    )

    story.append(
        code_block(
            "training_manual/styles.py — Theme Tokens Reference",
            '''CHAPTER_THEMES = {
    "purple":  {"primary": PURPLE_700,  "bg": PURPLE_50,  "border": HexColor("#C4B5FD")},
    "cobalt":  {"primary": BLUE_600,    "bg": BLUE_50,    "border": HexColor("#93C5FD")},
    "emerald": {"primary": EMERALD_600, "bg": EMERALD_50, "border": HexColor("#6EE7B7")},
    "indigo":  {"primary": INDIGO_600,  "bg": INDIGO_50,  "border": HexColor("#A5B4FC")},
    "amber":   {"primary": AMBER_600,   "bg": AMBER_50,   "border": HexColor("#FCD34D")},
    "teal":    {"primary": TEAL_600,    "bg": TEAL_50,    "border": HexColor("#5EEAD4")},
}''',
            styles,
        )
    )

    # 16.3 Printable Learner Workbook & Answer Sheet
    story.extend(section_header("16.3", "PRINTABLE WORKBOOK", "Learner Pre-Flight Check & Self-Assessment Sheet", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Distribute this self-assessment worksheet at the conclusion of the 3-day workshop so every learner can audit "
            "their hands-on mastery before attempting the Capstone Project.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 16.2 — Learner Competency Self-Check Matrix (Basic -> Advanced)",
            ["Competency Level", "Core Skill Statement", "Self-Rating (1–5)", "Verified by Lab #"],
            [
                ["Basic", "I can clone the repo, install uv, and sync locked Python 3.12 packages cleanly.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 01"],
                ["Basic", "I can configure .env securely (chmod 600) and verify .gitignore exclusions.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 01"],
                ["Basic", "I can explain system prompts, Answer(answer, conversation) &amp; InMemorySaver.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 02"],
                ["Intermediate", "I can read response['messages'] and trace @tool parameters &amp; outputs.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 02 / 04"],
                ["Intermediate", "I can explain why CallbackHandler() is needed for all 4 trace metrics.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 03"],
                ["Intermediate", "I can distinguish ToolCorrectnessMetric vs. ArgumentCorrectnessMetric.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 04 / 05"],
                ["Intermediate", "I can write custom GEval rubrics with SingleTurnParams &amp; evaluation_steps.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 07"],
                ["Advanced", "I can diagnose Date Alignment skew between agent/data.py and get_today_date().", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 06"],
                ["Advanced", "I can operate the aiohttp Web UI, stream SSE evaluations &amp; hot-reload .env.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 08"],
                ["Advanced", "I can manage systemd services, SSH tunnels &amp; credential-safe Git pushes.", "[ ] 1 [ ] 2 [ ] 3 [ ] 4 [ ] 5", "Lab 08"],
            ],
            [0.14, 0.48, 0.24, 0.14],
            styles,
            header_color=TEAL_600,
        )
    )

    story.extend(
        styled_table(
            "Table 16.3 — Trainer Pre-Workshop Classroom Readiness Checklist (T-24 Hours)",
            ["Time", "Trainer Preparation Task", "Verification Check"],
            [
                ["T - 24h", "Verify NubeEra API Gateway status &amp; model='auto' response.", "curl https://apigw.nubeera.com/v1 returns HTTP 200."],
                ["T - 24h", "Confirm systemd unit langchain-eval-web.service is active.", "GET http://127.0.0.1:3000/api/health returns 16 scripts."],
                ["T - 12h", "Check cloud disk space (df -h /) and vacuum old journal logs.", "Ensure &gt;= 500 MB free before class starts."],
                ["T - 2h", "Test SSH tunnel command on projector laptop.", "Open http://127.0.0.1:3000/ and run 1 sample chat."],
                ["T - 1h", "Confirm GitHub repo docs/ &amp; training_manual/ match latest commit.", "Share repo URL / QR code on Slide 1 / Cover."],
            ],
            [0.12, 0.46, 0.42],
            styles,
            header_color=PURPLE_700,
        )
    )

    story.extend(
        module_checklist(
            16,
            [
                ("[ ] 1", "Verify python build_manual.py generates &gt;= 100 pages cleanly with zero LayoutErrors.", "Trainer / Maintainer"),
                ("[ ] 2", "Confirm Table 16.3 Pre-Workshop checklist completed before every cohort.", "Trainer"),
                ("[ ] 3", "Collect Table 16.2 Self-Assessment sheets at workshop graduation.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
