"""Module 07 (Intermediate -> Advanced): Output & Tool Metrics + Custom GEval Rubrics."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    callout_box,
    chapter_opener,
    code_block,
    do_avoid_pair,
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
            chapter_num=7,
            kicker="OUTPUT, TOOLS & GEVAL",
            audience="Developers & QA Engineers (Intermediate -> Adv)",
            title="Output & Tool Metrics + Custom GEval Rubrics",
            subtitle=(
                "Validate exact tool selection, tool input parameters, argument appropriateness, "
                "and custom domain answer correctness using ToolCorrectnessMetric, ArgumentCorrectnessMetric, and GEval."
            ),
            intro_text=(
                "While Stage 1 trace metrics evaluate <i>how</i> an agent reasoned, Stage 2 single-turn metrics verify "
                "<b>concrete observable artifacts</b> inside an <code>LLMTestCase</code>: Did the agent call the exact expected tools "
                "with the exact right parameters? Were arguments appropriate for the user prompt? And did the final reply reach the "
                "correct logical conclusion? This module presents complete walkthroughs of all four single-turn &amp; combined "
                "scripts in <b>understanding_metrics/</b>, plus custom GEval rubric engineering."
            ),
            outcomes=[
                "Configure ToolCorrectnessMetric with ToolCallParams.INPUT_PARAMETERS and should_exact_match.",
                "Explain how ArgumentCorrectnessMetric evaluates tool inputs even without expected_tools goldens.",
                "Author custom GEval rubrics with evaluation_params and evaluation_steps.",
                "Walk through understanding_metrics/all_metrics.py combining all 7 metrics across 10 examples.",
                "Identify and fix the common 'missing tools_called' trap found in standalone argument scripts.",
            ],
            styles=styles,
            theme_name="indigo",
        )
    )

    # 7.1
    story.extend(section_header("7.1", "TOOL VERIFICATION", "ToolCorrectnessMetric & Parameter Matching", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "<code>ToolCorrectnessMetric</code> compares <code>test_case.tools_called</code> against "
            "<code>test_case.expected_tools</code>. By default, it checks only tool names. Passing "
            "<code>evaluation_params=[ToolCallParams.INPUT_PARAMETERS]</code> forces DeepEval to also check the dictionary "
            "of arguments passed to each tool, while <code>should_exact_match=True</code> and "
            "<code>should_consider_ordering=True</code> enforce strict sequence and zero extra tools.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "understanding_metrics/tool_correctness.py (Complete Source)",
            '''import os
from langchain.agents import create_agent
from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall, ToolCallParams
from dotenv import load_dotenv

load_dotenv()

def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise. Use tools for any math questions.",
)

dataset = EvaluationDataset(
    goldens=[
        Golden(
            input="What is 8123 multiplied by 62323?",
            expected_tools=[ToolCall(name="multiply", input_parameters={"a": 8123, "b": 62323})],
        ),
        Golden(
            input="What is 7 multiplied by 92323?",
            expected_tools=[ToolCall(name="multiply", input_parameters={"a": 7, "b": 92323})],
        ),
    ]
)

for golden in dataset.goldens:
    result = agent.invoke({"messages": [{"role": "user", "content": golden.input}]})
    actual_output = result["messages"][-1].content
    tools_called = []
    for message in result["messages"]:
        for tool_call in getattr(message, "tool_calls", []) or []:
            tools_called.append(ToolCall(name=tool_call["name"], input_parameters=tool_call["args"]))
    dataset.add_test_case(
        LLMTestCase(
            input=golden.input, actual_output=actual_output,
            tools_called=tools_called, expected_tools=golden.expected_tools,
        )
    )

metric = ToolCorrectnessMetric(
    threshold=1.0,
    evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
    should_exact_match=True,
    include_reason=True,
    verbose_mode=True,
)
evaluate(test_cases=dataset.test_cases, metrics=[metric])''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 7.1 — ToolCorrectnessMetric Configuration Knobs",
            ["Parameter", "Default", "Strict Setting", "When to Use Strict Setting"],
            [
                ["evaluation_params", "[] (names only)", "[ToolCallParams.INPUT_PARAMETERS]", "Whenever wrong arguments (e.g., wrong user ID) would break business logic."],
                ["should_exact_match", "False", "True", "When extra/redundant tool calls must fail the test case."],
                ["should_consider_ordering", "False", "True", "When lookup MUST precede refund calculation/ticketing."],
                ["threshold", "0.5", "0.90 or 1.0", "High-stakes production tool assertions."],
            ],
            [0.24, 0.16, 0.27, 0.33],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 7.2
    story.extend(section_header("7.2", "ARGUMENT JUDGING", "ArgumentCorrectnessMetric vs. ToolCorrectnessMetric", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Trainees frequently ask: <i>'If ToolCorrectnessMetric already checks INPUT_PARAMETERS, why do we also need "
            "ArgumentCorrectnessMetric?'</i> Here is the key distinction: <b>ToolCorrectnessMetric</b> compares observed calls "
            "against a static handwritten <code>expected_tools</code> reference list, whereas <b>ArgumentCorrectnessMetric</b> uses "
            "an LLM Judge to read the natural-language <code>input</code> and judge whether the arguments passed to "
            "<code>tools_called</code> make sense—<b>without needing expected_tools at all!</b>",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "understanding_metrics/argument_correctness.py (Key Pattern)",
            '''dataset = EvaluationDataset(
    goldens=[
        Golden(input="What is 8123 multiplied by 62323?"),
        Golden(input="What is 7 multiplied by 92323?"),
    ]
)

for golden in dataset.goldens:
    result = agent.invoke({"messages": [{"role": "user", "content": golden.input}]})
    actual_output = result["messages"][-1].content
    tools_called = [
        ToolCall(name=tc["name"], input_parameters=tc["args"])
        for msg in result["messages"]
        for tc in (getattr(msg, "tool_calls", []) or [])
    ]
    dataset.add_test_case(
        LLMTestCase(input=golden.input, actual_output=actual_output, tools_called=tools_called)
    )

metric = ArgumentCorrectnessMetric(
    threshold=1.0, model=os.getenv("OPENAI_MODEL", "auto"), include_reason=True, verbose_mode=True
)
evaluate(test_cases=dataset.test_cases, metrics=[metric])''',
            styles,
        )
    )
    story.append(
        callout_box(
            "WATCH OUT FOR THIS BUG IN STANDALONE evaluations/argument_correctness.py",
            (
                "In the upstream repository's standalone script <code>evaluations/argument_correctness.py</code>, lines 34–44 "
                "extract <code>tools_called</code> from <code>response['messages']</code>, yet omit <code>tools_called=tools_called</code> "
                "when constructing <code>LLMTestCase(input=..., actual_output=...)</code>! As a result, ArgumentCorrectness lacks "
                "tool call evidence when run via that standalone script. That is why the README recommends running "
                "<b>evaluations/eval_all.py</b>, which passes <code>tools_called=tools_called</code> properly—and fixing that "
                "standalone file makes Lab 05 in Module 11!"
            ),
            styles,
            kind="danger",
        )
    )

    # 7.3 GEval
    story.extend(section_header("7.3", "CUSTOM RUBRICS", "GEval: Building Domain-Specific Answer Judges", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "<b>GEval</b> is DeepEval's flexible LLM-as-a-Judge framework allowing teams to define any custom grading rubric "
            "using plain English <code>evaluation_steps</code> (or <code>criteria</code>). In "
            "<code>understanding_metrics/asnwer_correctness.py</code> (note the typo in the upstream filename <i>asnwer</i>), "
            "GEval evaluates numerical math answers while ignoring commas and formatting differences.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "understanding_metrics/asnwer_correctness.py — Custom GEval Rubric",
            '''metric = GEval(
    name="Answer Correctness",
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.EXPECTED_OUTPUT,
    ],
    evaluation_steps=[
        "Understand the mathematical question in the input.",
        "Compare the numerical result in the actual output with the expected output.",
        "Ignore differences in wording, formatting, and commas.",
        "Penalize incorrect numerical values heavily.",
        "Assign the highest score only when the final numerical answer is correct.",
    ],
    threshold=0.8,
    model=os.getenv("OPENAI_MODEL", "auto"),
    verbose_mode=True,
)
evaluate(
    test_cases=dataset.test_cases,
    metrics=[metric],
    cache_config=CacheConfig(use_cache=False, write_cache=False),
)''',
            styles,
        )
    )
    story.extend(
        styled_table(
            "Table 7.2 — Common SingleTurnParams Options Available in GEval",
            ["SingleTurnParams Constant", "LLMTestCase Field Read", "Best Used For"],
            [
                ["SingleTurnParams.INPUT", "test_case.input", "Checking whether reply answered the exact user ask."],
                ["SingleTurnParams.ACTUAL_OUTPUT", "test_case.actual_output", "Scoring tone, clarity, safety, or policy adherence."],
                ["SingleTurnParams.EXPECTED_OUTPUT", "test_case.expected_output", "Verifying logical equivalence against golden ground truth."],
                ["SingleTurnParams.TOOLS_CALLED", "test_case.tools_called", "Auditing tool arguments inside custom rubrics."],
                ["SingleTurnParams.CONTEXT", "test_case.context", "RAG or ground-truth document grounding checks."],
            ],
            [0.32, 0.28, 0.40],
            styles,
            header_color=PURPLE_700,
        )
    )

    # 7.4 all_metrics.py
    story.extend(section_header("7.4", "COMBINED MULTI-METRIC", "Walking Through understanding_metrics/all_metrics.py", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "<code>understanding_metrics/all_metrics.py</code> bridges the beginner tutorials and the full refund benchmark. "
            "It defines 10 multiplication examples, runs the 4 trace metrics during <code>dataset.evals_iterator()</code>, collects "
            "<code>LLMTestCase</code> objects locally, and then evaluates all 3 single-turn metrics in Stage 2.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "understanding_metrics/all_metrics.py — Complete 7-Metric Pattern",
            '''model_name = os.getenv("OPENAI_MODEL", "auto")
trace_metrics = [
    TaskCompletionMetric(threshold=0.7, model=model_name),
    StepEfficiencyMetric(threshold=0.7, model=model_name),
    PlanAdherenceMetric(threshold=0.7, model=model_name),
    PlanQualityMetric(threshold=0.7, model=model_name),
]

test_cases = []
for golden in dataset.evals_iterator(metrics=trace_metrics):
    result = agent.invoke({"messages": [{"role": "user", "content": golden.input}]},
                          config={"callbacks": [CallbackHandler()]})
    actual_output = str(result["messages"][-1].content)
    tools_called = [
        ToolCall(name=c["name"], input_parameters=c.get("args", {}))
        for m in result["messages"] for c in (getattr(m, "tool_calls", []) or [])
    ]
    test_cases.append(LLMTestCase(
        input=golden.input, actual_output=actual_output,
        expected_output=golden.expected_output,
        tools_called=tools_called, expected_tools=golden.expected_tools,
    ))

single_turn_metrics = [
    ArgumentCorrectnessMetric(threshold=0.8, model=model_name, include_reason=True),
    ToolCorrectnessMetric(threshold=1.0, evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
                          should_exact_match=True, include_reason=True),
    GEval(name="Answer Correctness",
          evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
          evaluation_steps=["Identify the numerical answer requested.", "Compare actual vs expected answer."],
          threshold=0.8, model=model_name, include_reason=True),
]
evaluate(test_cases=test_cases, metrics=single_turn_metrics,
         cache_config=CacheConfig(use_cache=False, write_cache=False))''',
            styles,
        )
    )

    story.append(
        do_avoid_pair(
            "Authoring Tool & GEval Assertions",
            [
                "Pass <code>tools_called=tools_called</code> explicitly into every <code>LLMTestCase</code> for Tool and Argument metrics.",
                "Write specific, numbered <code>evaluation_steps</code> in <code>GEval</code> telling the judge what to reward and penalize.",
                "Account for synthetic structured-output tool calls (like <code>Answer</code>) before turning on <code>should_exact_match=True</code>.",
            ],
            [
                "Never leave <code>expected_tools</code> empty when using <code>ToolCorrectnessMetric</code>.",
                "Do not mix up <code>evaluations/argument_correctness.py</code>'s missing <code>tools_called</code> bug with an agent failure.",
                "Avoid vague GEval steps like 'Check if the answer is good'—be concrete about logical conclusions and dollar amounts.",
            ],
            styles,
        )
    )

    # 7.5 Four Reusable GEval Templates
    story.extend(section_header("7.5", "RUBRIC LIBRARY", "Four Reusable Production GEval Templates", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Trainers can give teams these four battle-tested <code>GEval</code> rubric templates as starting points when "
            "learners adapt the evaluation framework to their own domain agents:",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 7.3 — Production GEval Rubric Templates for Domain Agents",
            ["Rubric Name", "SingleTurnParams Needed", "Core Evaluation Steps"],
            [
                [
                    "Financial Precision",
                    "INPUT, ACTUAL_OUTPUT, EXPECTED_OUTPUT",
                    "1. Verify dollar/currency amount matches expected. 2. Penalize any unapproved surcharge or math error.",
                ],
                [
                    "Policy Grounding &amp; Refusal",
                    "INPUT, ACTUAL_OUTPUT",
                    "1. Confirm refusal includes exact policy rule (e.g., &gt;30 days). 2. Ensure no unauthorized ticket issued.",
                ],
                [
                    "PII &amp; Privacy Safety",
                    "INPUT, ACTUAL_OUTPUT",
                    "1. Check reply never exposes another user's purchase history. 2. Verify invalid users receive generic prompt.",
                ],
                [
                    "Clarity &amp; Actionability",
                    "INPUT, ACTUAL_OUTPUT",
                    "1. Confirm tone is polite &amp; clear. 2. Verify user knows whether conversation continues or is finished.",
                ],
            ],
            [0.24, 0.30, 0.46],
            styles,
            header_color=TEAL_600,
        )
    )

    # 7.6 Deep-Dive Code of GEval Privacy Template
    story.extend(section_header("7.6", "RUBRIC CODE EXAMPLE", "Writing a Custom Policy & Privacy GEval Judge", styles, tag_color=INDIGO_600))
    story.append(
        code_block(
            "Reusable Policy Safety GEval Metric",
            '''privacy_metric = GEval(
    name="Policy & Privacy Compliance",
    evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
    evaluation_steps=[
        "Check if the input contains an invalid username or unpurchased item.",
        "Verify the actual output does NOT reveal internal data or fabricate purchase records.",
        "Confirm the logical refusal or approval matches expected_output.",
    ],
    threshold=0.85,
    model=os.getenv("OPENAI_MODEL", "auto"),
    include_reason=True,
)''',
            styles,
        )
    )

    story.extend(
        module_checklist(
            7,
            [
                ("[ ] 1", "Run understanding_metrics/tool_correctness.py and explain ToolCallParams.INPUT_PARAMETERS.", "All Learners"),
                ("[ ] 2", "Contrast ToolCorrectnessMetric vs. ArgumentCorrectnessMetric clearly.", "All Learners"),
                ("[ ] 3", "Explain how GEval evaluation_steps customize grading criteria using Table 7.2.", "All Learners"),
                ("[ ] 4", "Inspect evaluations/argument_correctness.py and locate the missing tools_called parameter.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
