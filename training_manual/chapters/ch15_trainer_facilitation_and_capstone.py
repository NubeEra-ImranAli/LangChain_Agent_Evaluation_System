"""Module 15 (Trainer Playbook & Capstone): Detailed Facilitator Notes & Final Capstone Project."""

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
            chapter_num=15,
            kicker="TRAINER PLAYBOOK & CAPSTONE",
            audience="Trainers & Senior Engineers (Workshop Delivery)",
            title="Trainer Facilitation Scripts, Common Misconceptions & Capstone Project",
            subtitle=(
                "Module-by-module classroom speaking cues, learner misconception alerts, and a complete "
                "Capstone Assignment where trainees design, build, and evaluate a brand-new AI agent domain."
            ),
            intro_text=(
                "Great technical trainers don't just read code—they anticipate where learners get stuck, frame crisp "
                "mental models, and challenge teams to apply skills on an unseen problem. This final module provides "
                "<b>ready-to-deliver Trainer Facilitation Scripts</b> for Modules 01–12 plus a full <b>Capstone Engineering "
                "Project</b> suitable for end-of-bootcamp grading and portfolio showcases."
            ),
            outcomes=[
                "Deliver every module confidently using time-boxed talking points and whiteboard cues.",
                "Spot and correct the top 8 learner misconceptions before they derail hands-on labs.",
                "Administer the end-of-course Capstone Project (Warranty or IT Helpdesk Agent + 7-Metric Suite).",
                "Score Capstone submissions consistently using the 100-point engineering rubric.",
            ],
            styles=styles,
            theme_name="amber",
        )
    )

    # 15.1 Module-by-Module Facilitation Scripts
    story.extend(section_header("15.1", "FACILITATION GUIDE", "Module-by-Module Trainer Speaking Points & Whiteboard Cues", styles, tag_color=INDIGO_600))
    story.extend(
        styled_table(
            "Table 15.1 — Hour-by-Hour Trainer Delivery Guide (Modules 01–12)",
            ["Module", "Key Analogy / Whiteboard Drawing", "Live Demo Anchor", "Timebox"],
            [
                ["01: Foundations", "Draw Human -> LLM -> Python Tool -> LLM loop vs. 1-shot chat.", "Web UI Chat on user131.", "75 min"],
                ["02: Environment", "Explain uv.lock as a frozen recipe guaranteeing identical wheels.", "Run zero-cost Python import check.", "75 min"],
                ["03: Agent Build", "Show Pydantic Answer as the stop-light (True=Green, False=Red).", "3-turn chat watching conversation flip.", "90 min"],
                ["04: Tools & Data", "Draw Function Docstring -> OpenAI JSON Schema pipeline.", "Trigger get_user_purchase_history logs.", "90 min"],
                ["05: Eval Concepts", "Contrast Golden (before run) vs. LLMTestCase (after run).", "Walk span tree in Section 5.4.", "75 min"],
                ["06: Trace Metrics", "Architect (PlanQuality) vs. Builder (PlanAdherence) analogy.", "Live SSE run of step_efficiency.py.", "90 min"],
                ["07: Output Metrics", "Show why ArgumentCorrectness works without expected_tools.", "Break b=99999 in tool_correctness.py.", "90 min"],
                ["08: Full Pipeline", "Draw Oct 15 vs. Dec 17 timeline (Figure 8.1) on whiteboard.", "Inspect Figures 8.3–8.5 screenshots.", "90 min"],
                ["09: Web UI & SSE", "Explain why blocking agent.invoke runs in asyncio.to_thread.", "Inspect ALLOWED_SCRIPTS & /api/eval/stream.", "75 min"],
                ["10: Gateway & Cloud", "Draw 2 firewalls: GCP VPC outer gate + Ubuntu UFW inner gate.", "Test curl apigw.nubeera.com &amp; SSH tunnel.", "90 min"],
                ["11: 8 Labs", "Pair-programming sprints; review answer keys after each 2 labs.", "Debug argument_correctness.py live.", "120 min"],
                ["12: Quiz & Wrap", "Interactive trivia review of 20 certification questions.", "Review Table 12.1 error fixes.", "60 min"],
            ],
            [0.16, 0.38, 0.34, 0.12],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 15.2 Top 8 Misconceptions
    story.extend(section_header("15.2", "MISCONCEPTION ALERTS", "Top 8 Learner Misconceptions & How Trainers Correct Them", styles, tag_color=TEAL_600))
    story.extend(
        styled_table(
            "Table 15.2 — Common Trainee Misconceptions & Crisp Corrections",
            ["#", "What Trainees Often Assume", "How to Clarify Immediately"],
            [
                ["1", "'The LLM reads my Python if/else code inside @tool.'", "False—the LLM sees ONLY the tool name, type signature, and docstring."],
                ["2", "'Passing TaskCompletion means my tool arguments are right.'", "Not always—verify exact parameters with ToolCallParams.INPUT_PARAMETERS."],
                ["3", "'100% pass rate on Oct 2026 goldens means live code works forever.'", "No—check live dates! Static test dates drift relative to date.today()."],
                ["4", "'Once UFW allows port 3000, the public IP is open.'", "In GCP/AWS, cloud VPC firewalls block traffic before it reaches Ubuntu UFW."],
                ["5", "'InMemorySaver saves chat history permanently on disk.'", "It stores threads in process RAM only; restarts wipe memory unless backed by SQLite/Postgres."],
                ["6", "'DeepEval requires calling the agent once per metric (7x cost).'", "False—eval_all.py invokes once per golden and reuses output &amp; trace across all 7 metrics."],
                ["7", "'A custom gateway key like gw-u_... works with api.openai.com.'", "False—always set OPENAI_BASE_URL to the matching gateway (apigw.nubeera.com/v1)."],
                ["8", "'Leaving .env in the project folder means Git ignores it automatically.'", "Only if .env stays listed inside .gitignore—always verify with git check-ignore."],
            ],
            [0.05, 0.43, 0.52],
            styles,
            header_color=TEAL_600,
        )
    )

    # 15.3 Capstone Project
    story.extend(section_header("15.3", "CAPSTONE PROJECT", "End-of-Course Capstone: Build & Evaluate a New Domain Agent", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Assign this Capstone Project on Day 3 afternoon (or as a 1-week take-home graduation project). "
            "Each learner or pair clones their repository, replaces the Refund Support domain with a new policy-bound domain "
            "(such as <b>IT Hardware Warranty Claims</b> or <b>Airline Ticket Rescheduling</b>), and proves agent quality with "
            "all 7 DeepEval metrics.",
            styles["body"],
        )
    )
    story.append(
        step_card(
            "CAPSTONE SPEC",
            "Deliverable 1: Domain Tools, Policy Prompt & Structured Schema",
            "Agent Tier",
            "Build a domain-specific LangChain agent using the exact clean patterns from agent/:",
            [
                "Create a sample dataset (data.py) with at least 8 users/records and realistic date/eligibility edge cases.",
                "Implement 4 clean @tool functions with crisp docstrings and Pydantic input models.",
                "Enforce at least 4 explicit policy rules in prompts.py (including missing ID, invalid ID, out-of-window, and info-only).",
                "Return a Pydantic Answer(answer: str, conversation: bool) structured response and isolate threads with uuid4().",
            ],
            "Bonus engineering points: enforce date and eligibility invariants deterministically inside Python tools as taught in Section 4.4.",
            styles,
            accent=PURPLE_700,
        )
    )
    story.append(
        step_card(
            "CAPSTONE SPEC",
            "Deliverable 2: 6-Golden Evaluation Suite & Web UI Verification",
            "Evaluation Tier",
            "Construct a complete single-pass evaluation runner modelled after evaluations/eval_all.py:",
            [
                "Author at least 6 Golden(input, expected_output, expected_tools) cases covering happy path, denial, info-only, and invalid user.",
                "Run all 7 DeepEval metrics in a single pass with CacheConfig(use_cache=False) and a deterministic reference date.",
                "Register your new scripts cleanly so they stream live inside the Web UI Evaluations tab.",
                "Submit screenshots or exported logs showing >= 0.80 Task Completion, >= 0.90 Tool Correctness, and >= 0.80 GEval Answer Correctness.",
            ],
            None,
            styles,
            accent=EMERALD_600,
        )
    )

    story.append(
        code_block(
            "Starter Capstone Golden Template (Warranty Claims Example)",
            '''from deepeval.dataset import EvaluationDataset, Golden
from deepeval.test_case import ToolCall

capstone_dataset = EvaluationDataset(
    goldens=[
        Golden(
            input="I am emp104, my laptop battery swelled and was bought 4 months ago. Check warranty.",
            expected_output="Warranty claim approved; replacement ticket issued under 12-month coverage.",
            expected_tools=[
                ToolCall(name="get_device_warranty_record", input_parameters={"employee_id": "emp104"}),
                ToolCall(name="get_today_date", input_parameters={}),
                ToolCall(name="create_warranty_ticket", input_parameters={"employee_id": "emp104", "device": "laptop"}),
            ],
        ),
        Golden(
            input="I am emp104, please cover accidental screen crack.",
            expected_output="Denied: accidental physical damage is excluded from standard hardware warranty.",
            expected_tools=[
                ToolCall(name="get_device_warranty_record", input_parameters={"employee_id": "emp104"}),
            ],
        ),
    ]
)''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 15.3 — Capstone Evaluation & Graduation Rubric (100 Points)",
            ["Criterion", "Weight", "Excellent (Full Points)"],
            [
                ["Agent Tools &amp; Schema Design", "25 pts", "4 clean @tool functions, clear docstrings, Pydantic validation, deterministic guards."],
                ["Golden Dataset Coverage", "25 pts", "6+ diverse goldens covering eligible, expired, info-only, partial, and invalid IDs."],
                ["7-Metric Pipeline Integration", "25 pts", "Single-pass trace + output reuse with pinned reference date and CacheConfig disabled."],
                ["Web UI &amp; Security Hygiene", "25 pts", "Works in aiohttp Web UI, .env excluded from Git, no plaintext secrets committed."],
            ],
            [0.28, 0.14, 0.58],
            styles,
            header_color=BLUE_600,
        )
    )

    story.extend(
        module_checklist(
            15,
            [
                ("[ ] 1", "Prepare whiteboard visuals and timeboxes from Table 15.1 prior to Day 1.", "Trainer"),
                ("[ ] 2", "Address all 8 common misconceptions proactively during live sessions.", "Trainer"),
                ("[ ] 3", "Distribute Capstone specification and grade final suites via Table 15.3.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
