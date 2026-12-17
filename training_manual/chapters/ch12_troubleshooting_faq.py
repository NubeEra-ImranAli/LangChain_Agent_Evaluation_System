"""Module 12 (Reference): Master Troubleshooting Matrix, 3-Day Curriculum & Quiz."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    module_checklist,
    section_header,
    styled_table,
)
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, RED_600, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=12,
            kicker="TRAINER REFERENCE & CERTIFICATION",
            audience="Trainers, Admins & Graduates (Reference)",
            title="Master Troubleshooting Matrix, Lesson Plan & Certification Quiz",
            subtitle=(
                "Complete classroom pacing timetable (18-hour / 3-day workshop), 16-row real-world troubleshooting matrix, "
                "20-question assessment quiz with Trainer Answer Key, and quick-reference cheat sheet."
            ),
            intro_text=(
                "This final reference module equips Trainers with everything needed to deliver smooth, repeatable workshops: "
                "a structured <b>3-Day / 12-Module Lesson Plan</b>, a <b>Master Troubleshooting Matrix</b> built directly from "
                "real errors encountered during cloud setup and evaluation runs, and a <b>20-Question Assessment Quiz</b> with "
                "complete explanations."
            ),
            outcomes=[
                "Resolve any setup, Python, DeepEval, API Gateway, systemd, or firewall error in under 2 minutes.",
                "Deliver the complete curriculum across a structured 3-day (18-hour) training timetable.",
                "Assess cohort comprehension using the 20-question Basic-to-Advanced certification quiz.",
                "Use the Quick-Reference Command Cheat Sheet during live workshops.",
            ],
            styles=styles,
            theme_name="indigo",
        )
    )

    # 12.1
    story.extend(section_header("12.1", "TROUBLESHOOTING", "Master Error & Quick-Fix Reference Matrix (16 Real Issues)", styles, tag_color=RED_600))
    story.extend(
        styled_table(
            "Table 12.1 — Master Troubleshooting & Quick-Fix Matrix",
            ["Symptom / Error Observed", "Exact Root Cause", "Verified Fix"],
            [
                [
                    "os error 28: No space left on device during uv sync",
                    "Root disk full from previous caches (~8.6 GB VM).",
                    "Clean apt/root caches and run UV_CACHE_DIR=/tmp/uv-cache uv sync --locked --no-cache.",
                ],
                [
                    "fatal: detected dubious ownership in repository",
                    "Repo cloned as root while running git as regular user.",
                    "Clone cleanly as regular user (mujahed) or run chown -R mujahed:mujahed.",
                ],
                [
                    "401 invalid_api_key with gw-u_... token",
                    "OPENAI_BASE_URL missing; request sent to api.openai.com.",
                    "Set OPENAI_BASE_URL='https://apigw.nubeera.com/v1' in .env or API Settings UI.",
                ],
                [
                    "429 credit_balance_exhausted",
                    "OpenAI project key has $0 billing credits left.",
                    "Add credits in OpenAI billing or switch to NubeEra gateway credentials.",
                ],
                [
                    "503 no_providers_configured on gpt-4o / gpt-4o-mini",
                    "Hardcoded OpenAI model string not mapped on NubeEra gateway.",
                    "Set OPENAI_MODEL='auto' across agent/models.py, evaluations/model.py &amp; understanding_metrics/.",
                ],
                [
                    "ERR_CONNECTION_TIMED_OUT on http://34.42.242.53:3000",
                    "GCP VPC Firewall blocking ingress TCP 3000 externally.",
                    "Use ssh -N -L 3000:127.0.0.1:3000 tunnel or open tcp:3000 in GCP VPC Firewall.",
                ],
                [
                    "No module named pip / Python 3.14 mismatch",
                    "System Python differs from .python-version = 3.12.",
                    "Always run via uv run --env-file .env python ... (uses .venv CPython 3.12).",
                ],
                [
                    "ValueError from init_chat_model(model='auto')",
                    "LangChain cannot infer provider from 'auto' alone.",
                    "Pass model_provider='openai' inside agent/models.py.",
                ],
                [
                    "ArgumentCorrectness reports missing tool evidence",
                    "evaluations/argument_correctness.py omits tools_called in LLMTestCase.",
                    "Run evaluations/eval_all.py or add tools_called=tools_called to LLMTestCase.",
                ],
                [
                    "Valid Oct 2026 refunds denied during evaluation",
                    "Live system date (Dec 2026) makes Oct 2026 purchases &gt;30 days old.",
                    "Align agent/data.py purchase dates or mock reference date inside get_today_date().",
                ],
                [
                    "ModuleNotFoundError: No module named 'models' / 'dataset'",
                    "Script launched outside repo root without agent/ &amp; evaluations/ on PYTHONPATH.",
                    "Run from repository root or set PYTHONPATH=agent:evaluations.",
                ],
                [
                    "No module named streamlit when reading old README",
                    "agent/streamlit_ui.py was removed by author in commit c94e5d2.",
                    "Use the new aiohttp Web UI: python web/server.py on port 3000.",
                ],
                [
                    "Main entrypoint fails (main not implemented)",
                    "src/langchain_agent_evaluation_system/__init__.py is empty.",
                    "Run evaluations/eval_all.py or web/server.py directly.",
                ],
                [
                    "curl to 127.0.0.1:3000 fails 1 sec after systemctl start",
                    "LangChain + DeepEval imports take ~3 seconds on cold start.",
                    "Wait 3–4 seconds after restart, then check systemctl is-active &amp; /api/health.",
                ],
                [
                    "PowerShell blocks npm.ps1 or script execution",
                    "Windows ExecutionPolicy Restricted blocks .ps1 wrappers.",
                    "Run cmd wrappers (.cmd) or python directly; use semicolon ; instead of &amp;&amp;.",
                ],
                [
                    "GitHub push rejects with 403 or stale credential",
                    "Wrong username spelling (NubEra vs NubeEra) or missing repo PAT scope.",
                    "Verify actual login via curl /user on api.github.com and pass PAT via extraheader.",
                ],
            ],
            [0.30, 0.32, 0.38],
            styles,
            header_color=RED_600,
        )
    )

    # 12.2
    story.extend(section_header("12.2", "TRAINER LESSON PLAN", "3-Day (18-Hour) Workshop Timetable", styles, tag_color=TEAL_600))
    story.extend(
        styled_table(
            "Table 12.2 — Recommended 3-Day Classroom Delivery Schedule",
            ["Session", "Modules Covered", "Duration", "Teaching Focus & Labs"],
            [
                ["Day 1 Morning", "Modules 01 &amp; 02", "3.0 hrs", "AI Agent vs. LLM concepts, repo tour, uv sync --locked, .env setup, Lab 01."],
                ["Day 1 Afternoon", "Modules 03 &amp; 04", "3.0 hrs", "agent/models.py, prompts.py, Pydantic Answer, 4 @tools, users_data, Lab 02."],
                ["Day 2 Morning", "Modules 05 &amp; 06", "3.0 hrs", "Goldens vs. LLMTestCase, CallbackHandler, 4 Trace Metrics, StepEfficiency Lab 03."],
                ["Day 2 Afternoon", "Modules 07 &amp; 08", "3.0 hrs", "Tool &amp; Arg metrics, GEval rubrics, eval_all.py, Date Alignment, Labs 04–06."],
                ["Day 3 Morning", "Modules 09 &amp; 10", "3.0 hrs", "aiohttp Web UI, SSE streaming, NubeEra gateway, systemd &amp; SSH tunnel, Labs 07–08."],
                ["Day 3 Afternoon", "Modules 11 &amp; 12", "3.0 hrs", "Worked Scenarios A–D, custom golden authoring, troubleshooting drill &amp; Quiz."],
            ],
            [0.17, 0.19, 0.12, 0.52],
            styles,
            header_color=TEAL_600,
        )
    )

    # 12.3 Quiz (20 Questions)
    story.extend(section_header("12.3", "CERTIFICATION QUIZ", "20-Question Assessment (Basic, Intermediate & Advanced)", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Use these 20 questions at the end of Day 3 to verify cohort mastery across architecture, tool contracts, "
            "DeepEval metrics, web streaming, and cloud deployment.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 12.3 — 20-Question Learner Assessment & Official Trainer Answer Key",
            ["#", "Question", "Answer & Brief Explanation"],
            [
                ["1", "Why does a plain LLM chat completion fail as a refund support agent?", "It cannot read live purchase records, today's date, or invoke ticket tools; it relies only on static weights."],
                ["2", "What does uv sync --locked guarantee compared to pip install?", "Installs exact pinned versions of all 96 packages from uv.lock using Python 3.12 cleanly."],
                ["3", "What are the two fields of Answer in agent/objects.py?", "answer (str user reply) and conversation (bool: True to continue, False when decision finalized)."],
                ["4", "Why must every evaluation case use a fresh uuid4() thread_id?", "Prevents InMemorySaver from leaking memory from earlier test cases into subsequent cases."],
                ["5", "How does LangChain tell the LLM what each @tool expects?", "Via function name, type annotations (e.g., list[PurchaseItem]), and docstring converted to JSON schema."],
                ["6", "Why is model_provider='openai' needed in agent/models.py for model='auto'?", "init_chat_model cannot infer provider from 'auto' alone without explicit model_provider."],
                ["7", "What is the key difference between Golden and LLMTestCase?", "Golden defines desired input/expected outcome before execution; LLMTestCase stores observed output &amp; tools_called."],
                ["8", "Which 4 metrics depend on CallbackHandler execution traces?", "TaskCompletionMetric, StepEfficiencyMetric, PlanQualityMetric, and PlanAdherenceMetric."],
                ["9", "What differentiates ArgumentCorrectnessMetric from ToolCorrectnessMetric?", "ToolCorrectness compares against expected_tools; ArgumentCorrectness judges tool args vs. user prompt without expected_tools."],
                ["10", "Why did StepEfficiency score low (0.12) in our math run despite getting 48 &amp; 63 right?", "The judge penalized the extra LLM wrap-up turn after the tool already returned the exact result."],
                ["11", "Why does evaluations/eval_all.py run agent.invoke() only once per golden?", "Reusing response['structured_response'] &amp; tool_calls across Stage 1 and Stage 2 halves cost and aligns both reports."],
                ["12", "What bug exists in standalone evaluations/argument_correctness.py?", "It collects tools_called but omits tools_called=tools_called when instantiating LLMTestCase."],
                ["13", "Why do October 2026 valid purchases get denied when run in December 2026?", "get_today_date() uses live system date (74 days later), exceeding the 30-day refund window."],
                ["14", "What does CacheConfig(use_cache=False, write_cache=False) prevent?", "Prevents DeepEval from returning stale cached judge scores after prompt or model changes."],
                ["15", "Why does web/server.py run agent.invoke() inside asyncio.to_thread with AGENT_LOCK?", "Keeps the aiohttp event loop responsive while serializing access to shared InMemorySaver."],
                ["16", "Why does web/server.py restrict evaluations via ALLOWED_SCRIPTS?", "Prevents arbitrary path traversal or shell execution from HTTP query parameters."],
                ["17", "Why does _serialize_turn_tool_trace slice from the last HumanMessage?", "Shows only tool calls triggered during the current turn rather than repeating prior turns."],
                ["18", "What HTTP code did NubeEra Gateway return on gpt-4o-mini, and why did 'auto' succeed?", "503 no_providers_configured on gpt-4o-mini; 'auto' routes cleanly to configured active models."],
                ["19", "If UFW allows port 3000 but browser times out on public IP, what is blocking it?", "The cloud provider's external VPC Firewall; open tcp:3000 in GCP Firewall or use an SSH -L tunnel."],
                ["20", "How should GitHub PATs be passed when pushing from a shared server?", "Via an ephemeral in-memory http.https://github.com/.extraheader flag so tokens never stay in .git/config."],
            ],
            [0.05, 0.43, 0.52],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 12.4 Cheat sheet
    story.extend(section_header("12.4", "CHEAT SHEET", "Essential Commands for Trainers & Administrators", styles, tag_color=BLUE_600))
    story.append(
        code_block(
            "Trainer & Server Quick-Reference Command Sheet",
            '''# 1. Run all 7 metrics over all 7 refund goldens
uv run --env-file .env python evaluations/eval_all.py

# 2. Run a fast single-metric math tutorial
uv run --env-file .env python understanding_metrics/step_efficiency.py

# 3. Run individual refund metrics
uv run --env-file .env python evaluations/task_completion.py
uv run --env-file .env python evaluations/tool_correctness.py
uv run --env-file .env python evaluations/answer_correctness.py

# 4. Start or inspect the Web UI systemd service on the server
sudo systemctl restart langchain-eval-web.service
sudo systemctl status langchain-eval-web.service --no-pager
sudo journalctl -u langchain-eval-web.service -n 50 --no-pager

# 5. Open secure browser tunnel from Windows/macOS/Linux
ssh -i "C:\\Users\\VeriTon\\.ssh\\mujahed.pem" -N -L 3000:127.0.0.1:3000 mujahed@34.42.242.53

# 6. Regenerate this 100+ page Training Manual PDF after editing any chapter
cd training_manual && python build_manual.py''',
            styles,
        )
    )

    # 12.5 Maintaining & Customizing This Training Manual
    story.extend(section_header("12.5", "MANUAL MAINTENANCE", "How Trainers Edit & Rebuild This PDF (training_manual/)", styles, tag_color=EMERALD_600))
    story.append(
        Paragraph(
            "This entire training manual is generated purely in Python + ReportLab from the modular <code>training_manual/</code> "
            "directory inside your repository. Whenever you add a new lab, update a model name, or customize branding for a "
            "specific client cohort, simply edit the matching Python file and run <code>python build_manual.py</code>.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 12.4 — Modular training_manual/ Source Directory Guide",
            ["File / Folder", "What It Controls", "When to Edit"],
            [
                ["styles.py", "Colors, fonts, chapter themes &amp; ParagraphStyles.", "Rebranding colors or adjusting typography sizes."],
                ["components.py", "Pill badges, Step Cards, Code Blocks, Tables &amp; Checklists.", "Adding new reusable visual callout layouts."],
                ["diagrams.py", "Pure ReportLab vector Drawing diagrams (Cover Hero, Loops).", "Updating architecture or pipeline diagrams."],
                ["chapters/ch01..ch12.py", "Module text, code snippets, tables, labs &amp; quizzes.", "Editing training content for a specific module."],
                ["chapters/__init__.py", "Ordered list CHAPTER_BUILDERS.", "Reordering, enabling, or adding new modules."],
                ["assets/", "Embedded charts, screenshots &amp; cover illustrations.", "Replacing screenshots or adding new charts."],
                ["build_manual.py", "Cover, TOC multiBuild pass, headers/footers &amp; back cover.", "Changing cover title, QR URL, or page layout."],
            ],
            [0.26, 0.39, 0.35],
            styles,
            header_color=EMERALD_600,
        )
    )

    story.extend(
        module_checklist(
            12,
            [
                ("[ ] 1", "Keep Table 12.1 Troubleshooting Matrix handy throughout live classroom labs.", "Trainer"),
                ("[ ] 2", "Administer the 20-question assessment quiz and review answers with the cohort.", "Trainer / All"),
                ("[ ] 3", "Verify learners know how to update chapters/*.py and run python build_manual.py.", "All Learners"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
