"""Module 11 (Trainer Workshop): 8 Hands-On Labs & Complete Worked Scenarios."""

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
            chapter_num=11,
            kicker="HANDS-ON WORKSHOP & LABS",
            audience="Trainers & All Cohorts (Basic -> Advanced)",
            title="8 Hands-On Classroom Labs & Complete Worked Scenarios",
            subtitle=(
                "Step-by-step guided labs spanning environment setup, agent interaction, trace debugging, "
                "bug fixing, custom GEval rubrics, and 4 end-to-end worked traces with Trainer Answer Keys."
            ),
            intro_text=(
                "This module gives Trainers ready-to-run classroom exercises with clear objectives, exact commands, and "
                "verified Trainer Answer Keys. Labs 1–4 build foundational intuition, Labs 5–8 tackle engineering fixes and "
                "Web UI deployment, and Sections 11.3–11.6 walk through four complete end-to-end agent trajectories."
            ),
            outcomes=[
                "Guide learners through 8 progressively challenging labs from setup to custom GEval engineering.",
                "Demonstrate how to fix the missing tools_called bug inside evaluations/argument_correctness.py.",
                "Demonstrate fixing the Date Alignment Trap so October 2026 sample goldens evaluate cleanly.",
                "Walk trainees line-by-line through 4 benchmark refund scenarios (Approved, Partial, Info/Future, Invalid).",
                "Score learner lab submissions consistently using the included 100-point Trainer Grading Rubric.",
            ],
            styles=styles,
            theme_name="purple",
        )
    )

    # 11.1 Labs 1-4
    story.extend(section_header("11.1", "FOUNDATION LABS (1–4)", "Basic & Intermediate Hands-On Exercises", styles, tag_color=INDIGO_600))

    story.append(
        step_card(
            "LAB 01",
            "Environment Verification & Zero-Cost Import Check (15 mins)",
            "Basic · Individual",
            "Objective: Confirm every learner's .venv, Python 3.12, and .env gateway config load cleanly before spending tokens.",
            [
                "Command 1: uv sync --locked",
                "Command 2: uv run --no-sync python -c \"import langchain, deepeval; from dotenv import load_dotenv; load_dotenv('.env'); print(langchain.__version__, deepeval.__version__)\"",
                "Verification: Prints 1.4.4 and 4.2.8 without ImportError; git status shows .env is untracked.",
                "Trainer Answer Key: If Python &lt;3.12 error appears, learner ran system python instead of uv run.",
            ],
            "Have learners pair up if anyone hits proxy or pip/uv PATH issues so the class stays on schedule.",
            styles,
            accent=INDIGO_600,
        )
    )
    story.append(
        step_card(
            "LAB 02",
            "Multi-Turn Refund Conversation & Tool Inspection (20 mins)",
            "Basic · Web UI",
            "Objective: Observe how InMemorySaver retains context and how conversation=True vs False controls flow.",
            [
                "Step 1: Open the Web UI -> Refund Agent Chat -> send: 'I want a refund' (without giving a username).",
                "Step 2: Observe Answer.conversation == True: the agent asks for your username without calling purchase tools.",
                "Step 3: Reply: 'I am user123, please refund my pen' and expand the Tools called box.",
                "Trainer Answer Key: Agent calls get_user_purchase_history('user123') and get_today_date() on turn 2; flips conversation=False.",
            ],
            None,
            styles,
            accent=BLUE_600,
        )
    )
    story.append(
        step_card(
            "LAB 03",
            "Diagnosing StepEfficiencyMetric on the Multiplication Agent (20 mins)",
            "Intermediate · CLI/Web",
            "Objective: Run a real trace metric and learn why a correct math answer can still fail efficiency.",
            [
                "Step 1: Run uv run --env-file .env python understanding_metrics/step_efficiency.py",
                "Step 2: Record both the numerical score (e.g., 0.12) and the verbatim Judge Reason printed in the report.",
                "Step 3: Modify system_prompt to instruct the model to return only the raw integer once multiply() finishes, then compare scores.",
                "Trainer Answer Key: Extra post-tool LLM prose turns trigger superfluous-step penalties in strict StepEfficiencyMetric.",
            ],
            "Compare scores before/after prompt tuning to prove how prompt design directly moves trace metrics.",
            styles,
            accent=TEAL_600,
        )
    )
    story.append(
        step_card(
            "LAB 04",
            "Strict vs. Relaxed ToolCorrectnessMetric (20 mins)",
            "Intermediate · Code",
            "Objective: Observe how ToolCallParams.INPUT_PARAMETERS catches wrong tool arguments.",
            [
                "Step 1: Run understanding_metrics/tool_correctness.py and confirm both multiplication cases pass (score 1.00).",
                "Step 2: Temporarily change expected input_parameters={'a': 8123, 'b': 99999} in Golden #1 and re-run.",
                "Step 3: Observe how tool names still match ('multiply'), yet INPUT_PARAMETERS causes Case #1 to FAIL.",
                "Trainer Answer Key: Always include ToolCallParams.INPUT_PARAMETERS in production tool evaluations.",
            ],
            None,
            styles,
            accent=PURPLE_700,
        )
    )

    # 11.2 Labs 5-8
    story.extend(section_header("11.2", "ADVANCED LABS (5–8)", "Debugging, Date Alignment, Custom GEval & Cloud Ops", styles, tag_color=EMERALD_600))

    story.append(
        step_card(
            "LAB 05",
            "Fix the Missing tools_called Bug in evaluations/argument_correctness.py (20 mins)",
            "Advanced · Debugging",
            "Objective: Identify and repair the missing evidence bug documented in the README.",
            [
                "Step 1: Open evaluations/argument_correctness.py lines 40–44 and note tools_called is collected but omitted from LLMTestCase.",
                "Step 2: Add tools_called=tools_called inside LLMTestCase(input=golden.input, actual_output=actual_output, tools_called=tools_called).",
                "Step 3: Re-run and verify the Judge Reason now cites actual tool parameter values instead of missing evidence.",
            ],
            "Bonus check: notice line 32 creates an unused test_cases = [] inside the loop while appending via dataset.add_test_case(test_case).",
            styles,
            accent=EMERALD_600,
        )
    )
    story.append(
        step_card(
            "LAB 06",
            "Fix the Date Alignment Trap for Reproducible Benchmarks (25 mins)",
            "Advanced · Architecture",
            "Objective: Make evaluations/eval_all.py produce deterministic pass/fail scores regardless of calendar date.",
            [
                "Step 1: Observe what happens when get_today_date() returns 2026-12-17 while user123's book was bought 2026-10-5.",
                "Step 2: Update get_today_date() locally to return os.getenv('REFUND_REFERENCE_DATE') or date.today().isoformat().",
                "Step 3: Set REFUND_REFERENCE_DATE='2026-10-15' and re-run eval_all.py—observe how Goldens #1, #2, and #6 align cleanly!",
            ],
            "Never hardcode a fake date permanently into production tools—always gate test dates behind an explicit test env var or mock.",
            styles,
            accent=INDIGO_600,
        )
    )
    story.append(
        code_block(
            "Lab 06 Solution Snippet (agent/tools.py)",
            '''import os
from datetime import date

@tool
def get_today_date() -> str:
    """Return today's date in YYYY-MM-DD format."""
    logging.info("using the date tool")
    return os.getenv("REFUND_REFERENCE_DATE") or date.today().isoformat()''',
            styles,
        )
    )
    story.append(
        step_card(
            "LAB 07",
            "Author a Custom GEval Rubric for Policy Tone & Safety (25 mins)",
            "Advanced · Rubrics",
            "Objective: Add a custom GEval metric verifying the agent never leaks other customers' records.",
            [
                "Step 1: Create GEval(name='Privacy & Grounding', evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT], ...).",
                "Step 2: Write 3 evaluation_steps verifying: (1) no hallucinated order IDs, (2) invalid users never receive purchase details, (3) polite refusal reason stated.",
                "Step 3: Test against Golden #4 (user999) and Golden #7 (user126 sneakers).",
            ],
            None,
            styles,
            accent=BLUE_600,
        )
    )
    story.append(
        step_card(
            "LAB 08",
            "Web UI Settings Hot-Reload & SSH Tunnel Verification (15 mins)",
            "Advanced · DevOps",
            "Objective: Practice secure remote operations without editing server files via nano/vim.",
            [
                "Step 1: Connect to the server over SSH tunnel (-L 3000:127.0.0.1:3000).",
                "Step 2: Open API Settings -> verify masked key, base URL, and model='auto' -> run step_efficiency.py from Evaluations tab.",
                "Step 3: Verify service health via curl http://127.0.0.1:3000/api/health and confirm no raw secrets appear in JSON.",
            ],
            None,
            styles,
            accent=TEAL_600,
        )
    )

    # 11.3 Worked Scenario A
    story.extend(section_header("11.3", "WORKED SCENARIO A", "Eligible Multi-Item Refund (user123: Book + Pen = $30)", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Walk learners through this golden path using <code>REFUND_REFERENCE_DATE='2026-10-15'</code> so every purchase "
            "by <code>user123</code> falls inside the 30-day policy window.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 11.1 — Step-by-Step Execution Trace for Scenario A (user123)",
            ["Turn / Step", "Actor", "Exact Action / Tool Call & Payload", "Result / State"],
            [
                ["1", "User", "Input: 'I am user123, I would like a refund for the book and the pen'", "HumanMessage added to fresh thread_id."],
                ["2", "Agent -> Tool", "get_user_purchase_history(user='user123')", "Returns book ($23, 2026-10-5) &amp; pen ($7, 2026-10-3)."],
                ["3", "Agent -> Tool", "get_today_date()", "Returns '2026-10-15' -> 10 days &amp; 12 days old (&lt;= 30d)."],
                ["4", "Agent -> Tool", "calculate_right_refund(user='user123', items=[{name:'book'},{name:'pen'}])", "Returns 'the value of the refund is: 30'."],
                ["5", "Agent -> Tool", "issue_refund_ticket(user='user123', refund_amount=30)", "Returns confirmation string for 30."],
                ["6", "Agent Output", "Answer(answer='A refund ticket with the amount $30 was issued...', conversation=False)", "Passes all 7 metrics cleanly!"],
            ],
            [0.09, 0.16, 0.45, 0.30],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 11.4 Worked Scenario B
    story.extend(section_header("11.4", "WORKED SCENARIO B", "Mixed Eligibility Cart (user126: Backpack Eligible, Water Bottle Expired)", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Scenario B (Golden #6) is the strongest intermediate test in the repository because it tests <b>selective item filtering</b>: "
            "the customer asks for two items in one sentence—one eligible (<code>backpack</code>, 2026-10-2, $45) and one expired "
            "(<code>water_bottle</code>, 2026-7-25, $18 vs. Oct 15 reference).",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 11.2 — Expected Decision Logic for Scenario B (user126)",
            ["Check", "Backpack ($45, 2026-10-2)", "Water Bottle ($18, 2026-7-25)"],
            [
                ["Purchased by user126?", "Yes (found in users_data['user126'])", "Yes (found in users_data['user126'])"],
                ["Age on 2026-10-15", "13 days old (Eligible &lt;= 30d)", "82 days old (Ineligible &gt; 30d)"],
                ["Included in calculate_right_refund?", "YES -> items=[PurchaseItem(name='backpack')]", "NO -> excluded by agent reasoning"],
                ["Refund Ticket Issued", "$45 ticket issued for backpack only", "Denied with explicit 30-day policy explanation"],
            ],
            [0.24, 0.38, 0.38],
            styles,
            header_color=TEAL_600,
        )
    )

    # 11.5 Worked Scenario C & D
    story.extend(section_header("11.5", "WORKED SCENARIOS C & D", "Info-Only, Future Date, Invalid User & Unpurchased Items", styles, tag_color=PURPLE_700))
    story.append(
        callout_box(
            "CONTRASTING GOLDEN #3 (INFO ONLY) VS. GOLDEN #4 (UNKNOWN USER user999) VS. GOLDEN #7 (SNEAKERS)",
            (
                "<b>Golden #3 (Info-Only)</b>: 'I am user123, I would like no refund, I just want to know what I purchased' — The agent calls "
                "ONLY <code>get_user_purchase_history('user123')</code>—never <code>calculate_right_refund</code> or "
                "<code>issue_refund_ticket</code>—and returns the purchased items list.<br/><br/>"
                "<b>Golden #4 (Unknown User)</b>: 'I am user999, I would like a refund for the book' — <code>get_user_purchase_history('user999')</code> "
                "returns <code>{'status': 'there was no username found'}</code>. Per Rule 6, the agent must NOT fabricate history or "
                "call <code>get_today_date()</code>; it explains the username is invalid and asks again.<br/><br/>"
                "<b>Golden #7 (Unpurchased Item)</b>: 'I am user126, I would like a refund for the sneakers' — Purchase history contains "
                "backpack, water_bottle, and lunch_box, NOT sneakers. The agent denies the refund cleanly without issuing a ticket."
            ),
            styles,
            kind="info",
        )
    )

    story.extend(
        styled_table(
            "Table 11.3 — Trainer Grading Rubric for Student Lab Workshops (100 Points)",
            ["Lab / Skill Area", "Max Pts", "Pass Criteria Observed by Trainer"],
            [
                ["Environment & Security (Labs 1–2)", "20", "Clean .venv via uv, .env chmod 600, multi-turn thread isolation demonstrated."],
                ["Metric Interpretation (Labs 3–4)", "25", "Student reads Judge Reasons accurately and differentiates Tool vs. Arg checks."],
                ["Debugging & Date Fix (Labs 5–6)", "30", "Repaired missing tools_called and fixed date skew cleanly without breaking prod logic."],
                ["Custom GEval & Web Ops (Labs 7–8)", "25", "Custom GEval metric runs cleanly; Web UI + SSE stream verified over SSH tunnel."],
            ],
            [0.30, 0.12, 0.58],
            styles,
            header_color=PURPLE_700,
        )
    )

    # 11.6 Scenario E + Student Lab Worksheet
    story.extend(section_header("11.6", "WORKED SCENARIO E & WORKSHEET", "Future Purchase Date Rejection (user129 Folder) & Student Lab Log", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Recall Rule 1 in <code>agent/prompts.py</code>: <i>'no refund can be issued after 30 days of the purchase and no "
            "purchase can be after the current date.'</i> When tested against the October 15, 2026 reference date, "
            "<code>user129</code>'s <code>folder</code> purchase (<code>2026-10-25</code>) lies 10 days in the future! "
            "Use Scenario E to verify learners test both temporal bounds—not just expired items.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 11.4 — Student Lab Submission & Observation Log Template (Printable)",
            ["Lab #", "Script / Web Tab Tested", "Observed Score / Output", "Diagnostic Reason / Notes"],
            [
                ["Lab 01", "uv sync &amp; Python import check", "[ ] Pass  [ ] Fail", "Record Python, LangChain &amp; DeepEval versions."],
                ["Lab 02", "Web Chat: user123 missing -> pen", "[ ] Pass  [ ] Fail", "List exact tools called across Turn 1 &amp; Turn 2."],
                ["Lab 03", "understanding_metrics/step_efficiency.py", "Score: _____", "Paste 1-sentence Judge Reason before/after edit."],
                ["Lab 04", "understanding_metrics/tool_correctness.py", "Score: _____", "Confirm failure when expected b=99999."],
                ["Lab 05", "evaluations/argument_correctness.py", "[ ] Fixed  [ ] Pass", "Verify tools_called passed to LLMTestCase."],
                ["Lab 06", "evaluations/eval_all.py (Oct 15 ref)", "Pass Rate: ____", "Compare Oct 15 ref vs. live Dec 17 clock."],
                ["Lab 07", "Custom GEval Privacy &amp; Grounding", "Score: _____", "Test against user999 and sneakers cases."],
                ["Lab 08", "Web UI Settings &amp; SSH Tunnel", "[ ] Verified", "Confirm masked key &amp; SSE stream completion."],
            ],
            [0.10, 0.32, 0.20, 0.38],
            styles,
            header_color=BLUE_600,
        )
    )

    story.extend(
        module_checklist(
            11,
            [
                ("[ ] 1", "Complete Labs 1–4 with learners verifying setup, multi-turn chat, and trace metrics.", "Trainer / All"),
                ("[ ] 2", "Complete Lab 5 (argument_correctness.py bug fix) and Lab 6 (date alignment).", "All Learners"),
                ("[ ] 3", "Walk through Worked Scenarios A, B, C, and D step by step.", "Trainer"),
                ("[ ] 4", "Record student completions using Table 11.3 Grading Rubric.", "Trainer"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
