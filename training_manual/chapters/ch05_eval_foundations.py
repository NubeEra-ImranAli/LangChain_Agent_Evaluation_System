"""Module 05 (Intermediate): Evaluation Foundations — Goldens, Traces & LLMTestCase."""

from __future__ import annotations

from pathlib import Path
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    do_avoid_pair,
    framed_image,
    module_checklist,
    section_header,
    step_card,
    styled_table,
)
from diagrams import two_stage_eval_diagram
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, SLATE_900, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=5,
            kicker="EVALUATION FOUNDATIONS",
            audience="Developers, QA Engineers & Trainers (Intermediate)",
            title="Evaluation Foundations: Goldens, Execution Traces & LLMTestCase",
            subtitle=(
                "Learn why deterministic unit tests break on LLM agents, master DeepEval's core abstractions, "
                "and see how CallbackHandler captures LangChain trajectories without altering agent logic."
            ),
            intro_text=(
                "Traditional software testing asserts exact string equality: <code>assert add(2, 3) == 5</code>. "
                "LLM agents are probabilistic: two valid responses can phrase the same refund approval differently, and an agent "
                "may reach the right final phrase while taking five unnecessary tool calls or leaking wrong internal logic. "
                "<b>DeepEval</b> introduces structured abstractions—<b>Golden</b>, <b>EvaluationDataset</b>, <b>ToolCall</b>, "
                "<b>CallbackHandler</b>, and <b>LLMTestCase</b>—to evaluate both agent behavior and final answers reproducibly."
            ),
            outcomes=[
                "Articulate why classic exact-match unit tests fail for autonomous LLM agents.",
                "Distinguish between a Golden (desired baseline before run) and an LLMTestCase (actual observed result).",
                "Understand how DeepEval's CallbackHandler hooks into LangChain callbacks to capture traces automatically.",
                "Compare trace-based metrics vs. single-turn output metrics and explain when each is required.",
                "Configure CacheConfig, DisplayConfig, and thresholds properly to run clean, unbiased benchmarks.",
            ],
            styles=styles,
            theme_name="purple",
        )
    )

    # 5.1
    story.extend(section_header("5.1", "TESTING PARADIGM SHIFT", "Why Classic Unit Tests Fail for AI Agents", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "When teaching QA engineers transitioning from REST APIs to AI agents, start with this fundamental contrast: "
            "a REST API is deterministic for identical inputs, whereas an LLM agent reasons across natural language, tool schemas, "
            "and multi-step plans. Testing an agent requires scoring semantic meaning, tool trajectories, and policy compliance.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 5.1 — Traditional Software Testing vs. Agentic AI Evaluation",
            ["Aspect", "Traditional Unit / API Test", "DeepEval Agent Evaluation"],
            [
                ["Input / Output", "Exact JSON or primitive equality", "Natural language prompts + semantic judgment (LLM-as-a-Judge)"],
                ["Control Flow", "Predictable deterministic code branches", "Dynamic LLM tool selection across 1 to N turns"],
                ["Pass Criteria", "Boolean True/False assertion", "Continuous score 0.0 to 1.0 evaluated against threshold (e.g., 0.80)"],
                ["Failure Evidence", "Stack trace &amp; line number", "Judge 'Reason' explaining missing step, wrong arg, or logic gap"],
                ["Trace Visibility", "Optional profiler / debugger", "Essential: CallbackHandler captures prompts, plans &amp; tool returns"],
            ],
            [0.18, 0.36, 0.46],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 5.2
    story.extend(section_header("5.2", "DEEPEVAL CORE OBJECTS", "Golden, EvaluationDataset, ToolCall & LLMTestCase", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Every evaluation script in this repository relies on four core DeepEval data structures. Memorizing how a "
            "<b>Golden</b> turns into an <b>LLMTestCase</b> makes all 16 scripts immediately clear.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 5.2 — Core DeepEval Vocabulary",
            ["Class / Object", "When It Exists", "Key Fields", "Purpose in Workflow"],
            [
                [
                    "Golden",
                    "Before running agent",
                    "input, expected_output, expected_tools",
                    "Defines the benchmark scenario and desired behavior.",
                ],
                [
                    "ToolCall",
                    "Before &amp; after run",
                    "name, input_parameters",
                    "Represents either an expected tool or an actually observed tool call.",
                ],
                [
                    "EvaluationDataset",
                    "Dataset container",
                    "goldens=[...], test_cases=[...]",
                    "Holds goldens and drives trace evaluation via evals_iterator().",
                ],
                [
                    "LLMTestCase",
                    "After running agent",
                    "input, actual_output, expected_output, tools_called, expected_tools",
                    "Snapshot of one real agent run evaluated by single-turn metrics.",
                ],
                [
                    "CallbackHandler",
                    "During agent.invoke()",
                    "callbacks=[CallbackHandler()]",
                    "Hooks into LangChain to record the live span/trace tree automatically.",
                ],
            ],
            [0.20, 0.16, 0.30, 0.34],
            styles,
            header_color=TEAL_600,
        )
    )

    story.append(
        code_block(
            "Pattern: Converting a Golden into an LLMTestCase",
            '''# 1. Define expectation beforehand (Golden)
golden = Golden(
    input="I am user123, I would like a refund for the book and the pen",
    expected_output="A refund ticket for 30$ has been issued successfully",
    expected_tools=[
        ToolCall(name="get_user_purchase_history", input_parameters={"user": "user123"}),
        ToolCall(name="get_today_date", input_parameters={}),
        ToolCall(name="calculate_right_refund", input_parameters={"user": "user123", "items": [{"name": "book"}, {"name": "pen"}]}),
        ToolCall(name="issue_refund_ticket", input_parameters={"user": "user123", "refund_amount": 30}),
    ],
)

# 2. Run agent once with CallbackHandler()
response = agent.invoke(
    {"messages": [{"role": "user", "content": golden.input}]},
    config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
)

# 3. Collect actual output & observed tool calls into LLMTestCase
test_case = LLMTestCase(
    input=golden.input,
    actual_output=response["structured_response"].answer,
    expected_output=golden.expected_output,
    tools_called=tools_called,
    expected_tools=golden.expected_tools,
)''',
            styles,
        )
    )

    # 5.3
    story.extend(section_header("5.3", "TRACE VS OUTPUT", "Two Evaluation Paradigms & Single-Run Pipeline", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "DeepEval splits agent evaluation into two complementary families: <b>Trace-Based Metrics</b> (which inspect the "
            "live execution span tree recorded by <code>CallbackHandler</code>) and <b>Single-Turn Component Metrics</b> (which "
            "inspect the populated <code>LLMTestCase</code>). Understanding why both families are needed is essential.",
            styles["body"],
        )
    )
    story.extend(two_stage_eval_diagram(styles))

    story.append(
        step_card(
            "STAGE 1",
            "Trace-Based Evaluation via dataset.evals_iterator()",
            "4 Behavioral Metrics",
            "CallbackHandler streams every LLM thinking step, tool invocation, and tool observation to DeepEval's active span.",
            [
                "Evaluates: TaskCompletionMetric, StepEfficiencyMetric, PlanQualityMetric, and PlanAdherenceMetric.",
                "Does NOT require manually building LLMTestCase fields—it reads the full LangChain trace directly.",
                "Crucial detail: agent.invoke() MUST include callbacks=[CallbackHandler()] inside its config dictionary.",
            ],
            "Remind trainees: forgetting CallbackHandler() makes trace metrics report missing trace data or fail silently.",
            styles,
            accent=PURPLE_700,
        )
    )
    story.append(
        step_card(
            "STAGE 2",
            "Single-Turn Evaluation via evaluate(test_cases=...)",
            "3 Output & Tool Metrics",
            "Once the agent finishes, your script extracts structured_response.answer and tool_calls into an LLMTestCase.",
            [
                "Evaluates: ArgumentCorrectnessMetric, ToolCorrectnessMetric, and GEval (Answer Correctness).",
                "Reusing the exact response from Stage 1 avoids running the agent twice—saving tokens and ensuring trace vs. output scores refer to the exact same run!",
                "Keep test_cases in a local Python list inside main() rather than mutating dataset.test_cases across repeated runs.",
            ],
            None,
            styles,
            accent=EMERALD_600,
        )
    )

    # 5.4 Span Tree Deep Dive
    story.extend(section_header("5.4", "EXECUTION SPANS", "What CallbackHandler Records Inside a Trace Tree", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Unlike a single flat string, DeepEval's <code>CallbackHandler</code> captures a nested tree of spans mirroring "
            "every internal LangGraph transition. Trace judges inspect this tree to tell whether an agent formed a coherent plan "
            "before acting and whether every tool invocation moved closer to the goal.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Captured Hierarchical Span Tree (Conceptual Trace View)",
            '''[Agent Span] LangGraph (input: "I am user123, refund book and pen")
 ├── [LLM Span] ChatOpenAI (decides to look up customer history first)
 │     └── tool_call: get_user_purchase_history({"user": "user123"})
 ├── [Tool Span] get_user_purchase_history -> {"book": ..., "pen": ...}
 ├── [LLM Span] ChatOpenAI (decides to verify current date for 30-day rule)
 │     └── tool_call: get_today_date({})
 ├── [Tool Span] get_today_date -> "2026-10-15"
 ├── [LLM Span] ChatOpenAI (calculates total refund amount)
 │     └── tool_call: calculate_right_refund({"user": "user123", "items": [...]})
 ├── [Tool Span] calculate_right_refund -> "the value of the refund is: 30"
 ├── [LLM Span] ChatOpenAI (issues simulated ticket + returns Answer)
 │     └── tool_call: issue_refund_ticket({"user": "user123", "refund_amount": 30})
 └── [Output] Answer(answer="A refund ticket for $30...", conversation=False)''',
            styles,
        )
    )

    # 5.5
    story.extend(section_header("5.5", "CACHE, PARALLELISM & VARIANCE", "Controlling Caching, Thresholds & Judge Behavior", styles, tag_color=EMERALD_600))
    story.append(
        Paragraph(
            "When running classroom labs, trainees are often surprised that DeepEval evaluates multiple test cases in parallel "
            "(displaying green progress bars) and that scores can shift slightly between runs. The runner controls this cleanly via "
            "<code>CacheConfig</code> and <code>DisplayConfig</code>.",
            styles["body"],
        )
    )
    story.extend(
        framed_image(
            assets_dir / "Screenshot 2026-10-15 180859.png",
            "Figure 5.2 — Real terminal output showing DeepEval evaluating 8 test cases in parallel with live progress bars.",
            styles,
            max_height=1.75 * inch,
            bg=SLATE_900,
        )
    )
    story.extend(
        styled_table(
            "Table 5.3 — DeepEval Runner Configuration Reference",
            ["Config Option", "Value Used in eval_all.py", "Effect During Training Labs"],
            [
                ["CacheConfig(use_cache=False)", "False", "Forces fresh LLM judge calls rather than reading stale cached scores."],
                ["CacheConfig(write_cache=False)", "False", "Avoids accumulating stale evaluation artifacts inside .deepeval/."],
                ["DisplayConfig(inspect_after_run=False)", "False", "Prevents opening Confident AI browser tabs on headless SSH servers."],
                ["include_reason=True", "True", "Instructs the judge to return a human-readable Reason explaining its score."],
                ["verbose_mode=True", "True (on GEval)", "Prints detailed Chain-of-Thought steps used by GEval during scoring."],
            ],
            [0.34, 0.20, 0.46],
            styles,
            header_color=EMERALD_600,
        )
    )

    story.append(
        do_avoid_pair(
            "Designing Clean Evaluation Experiments",
            [
                "Disable DeepEval cache (<code>use_cache=False</code>) when testing prompt or model edits.",
                "Store collected <code>LLMTestCase</code> objects in a fresh local list when calling <code>evaluate()</code>.",
                "Keep <code>include_reason=True</code> so judges explain <i>why</i> a score passed or failed.",
            ],
            [
                "Never compare evaluation scores after changing two variables at once (e.g., changing both model and system prompt).",
                "Do not leave <code>inspect_after_run=True</code> on headless SSH servers or background web subprocesses.",
                "Avoid setting arbitrary 1.00 thresholds on natural-language GEval rubrics—0.80 allows valid phrasing variation.",
            ],
            styles,
        )
    )

    # 5.6 LLMTestCase Field Matrix
    story.extend(section_header("5.6", "API SPECIFICATION", "Complete Golden & LLMTestCase Field Matrix", styles, tag_color=TEAL_600))
    story.extend(
        styled_table(
            "Table 5.4 — Field Mapping Between Golden, Agent Output, and LLMTestCase",
            ["Field Name", "Python Type", "Source", "Metrics Consuming This Field"],
            [
                ["input", "str", "golden.input", "All 7 metrics (context of user request)."],
                ["actual_output", "str", "response['structured_response'].answer", "Answer Correctness (GEval), ArgumentCorrectness."],
                ["expected_output", "str | None", "golden.expected_output", "Answer Correctness (GEval)."],
                ["tools_called", "list[ToolCall] | None", "Extracted from response['messages']", "ToolCorrectness, ArgumentCorrectness."],
                ["expected_tools", "list[ToolCall] | None", "golden.expected_tools", "ToolCorrectnessMetric."],
            ],
            [0.20, 0.22, 0.28, 0.30],
            styles,
            header_color=TEAL_600,
        )
    )

    # 5.7 LLM-as-a-Judge Bias & Variance
    story.extend(section_header("5.7", "JUDGE RELIABILITY", "Managing LLM-as-a-Judge Variance & Bias in Training Labs", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Because DeepEval metrics invoke an LLM Judge to score reasoning and output correctness, two consecutive runs of "
            "the exact same agent can differ slightly (for example, scoring <code>0.85</code> vs. <code>0.90</code>). Teaching trainees "
            "how to interpret and minimize judge variance builds mature engineering habits.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 5.5 — Four Sources of Judge Variance & Mitigation Strategies",
            ["Variance / Bias Source", "How It Manifests in Class", "Best Mitigation"],
            [
                ["Agent Non-Determinism", "Agent picks different phrasing or extra lookup on run #2.", "Use single-pass Stage 1 + Stage 2 reuse (as in eval_all.py)."],
                ["Judge Reasoning Noise", "Free-tier / lightweight models shift border scores slightly.", "Set realistic thresholds (0.80) and read Reasons alongside scores."],
                ["Verbosity Bias", "Judges sometimes prefer longer replies over concise ones.", "Write explicit GEval steps prioritizing logical conclusions over length."],
                ["Reference Date Drift", "Live clock moves relative to static sample dates.", "Pin REFUND_REFERENCE_DATE during automated grading runs."],
            ],
            [0.24, 0.38, 0.38],
            styles,
            header_color=INDIGO_600,
        )
    )

    story.extend(
        module_checklist(
            5,
            [
                ("[ ] 1", "Explain the difference between Golden (expectation) and LLMTestCase (observed run).", "All Learners"),
                ("[ ] 2", "Show where CallbackHandler() attaches inside agent.invoke(..., config=...).", "All Learners"),
                ("[ ] 3", "Walk through the nested span tree captured by CallbackHandler in Section 5.4.", "Trainer / All"),
                ("[ ] 4", "Verify why CacheConfig(use_cache=False) prevents misleading stale passes during labs.", "All Learners"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
