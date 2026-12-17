"""Module 13 (Appendix A): Complete Source Reference — Customer Data & Individual Refund Evaluations."""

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
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=13,
            kicker="APPENDIX A · SOURCE REFERENCE",
            audience="Trainers & Engineers (Complete Code Reference)",
            title="Complete Source Reference: agent/data.py & evaluations/*.py",
            subtitle=(
                "Full, unredacted reference listings of the customer purchase database and every standalone "
                "DeepEval refund script for offline classroom study and code reviews."
            ),
            intro_text=(
                "During live training sessions—especially in secure enterprise environments or offline workshops—trainers "
                "and learners benefit from having complete source listings right inside the handbook. This Appendix provides "
                "the exact code of <b>agent/data.py</b> along with all seven standalone scripts in <b>evaluations/</b> so learners "
                "can annotate, compare, and debug them side by side."
            ),
            outcomes=[
                "Inspect every customer dictionary entry inside agent/data.py verbatim.",
                "Compare all 7 individual refund evaluation scripts side-by-side against evaluations/eval_all.py.",
                "Spot exact structural differences (thresholds, missing tools_called, cache settings) across scripts.",
            ],
            styles=styles,
            theme_name="purple",
        )
    )

    # 13.1 agent/data.py
    story.extend(section_header("13.1", "DATA SOURCE", "Complete Source of agent/data.py", styles, tag_color=INDIGO_600))
    story.append(
        code_block(
            "agent/data.py (Full 114-Line Source)",
            '''users_data = {
    "user123": {
        "book": {"price": 23, "date": "2026-10-5"},
        "pen": {"price": 7, "date": "2026-10-3"}
    },
    "user124": {
        "notebook": {"price": 12, "date": "2026-10-6"}
    },
    "user125": {
        "pencil": {"price": 3, "date": "2026-10-14"},
        "ruler": {"price": 5, "date": "2026-9-24"}
    },
    "user126": {
        "backpack": {"price": 45, "date": "2026-10-2"},
        "water_bottle": {"price": 18, "date": "2026-7-25"},
        "lunch_box": {"price": 14, "date": "2026-10-10"}
    },
    "user127": {
        "eraser": {"price": 2, "date": "2026-10-10"}
    },
    "user128": {
        "stapler": {"price": 11, "date": "2026-10-10"},
        "highlighter": {"price": 4, "date": "2026-10-10"}
    },
    "user129": {
        "calculator": {"price": 29, "date": "2026-9-24"},
        "folder": {"price": 6, "date": "2026-10-25"},
        "usb_drive": {"price": 16, "date": "2026-7-27"}
    },
    "user130": {
        "headphones": {"price": 35, "date": "2026-10-10"}
    },
    "user131": {
        "desk_lamp": {"price": 28, "date": "2026-10-4"},
        "mouse": {"price": 20, "date": "2026-10-4"}
    },
    "user132": {
        "sketchbook": {"price": 17, "date": "2026-10-14"},
        "paintbrush": {"price": 9, "date": "2026-10-15"},
        "canvas": {"price": 25, "date": "2026-7-30"}
    }
}''',
            styles,
        )
    )

    # 13.2 Trace eval scripts
    story.extend(section_header("13.2", "TRACE EVAL SCRIPTS", "Standalone Trace Evaluation Scripts (evaluations/)", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Below are the complete source listings for <code>evaluations/task_completion.py</code>, "
            "<code>evaluations/step_efficiency.py</code>, <code>evaluations/plan_quality.py</code>, and "
            "<code>evaluations/plan_adherence.py</code>. Notice how each script inserts <code>agent/</code> into "
            "<code>sys.path</code> so local imports work cleanly when executed from the repository root.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "evaluations/task_completion.py",
            '''import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from agent import agent
from dataset import dataset
from model import eval_model

from deepeval.metrics import TaskCompletionMetric
from deepeval.integrations.langchain import CallbackHandler

SUCCESSFUL_TASK_DESCRIPTION = """
To be successful the agent must do the following.
if the user doesn't say what the username is: the task would be successful just by asking him to provide the
username
if the user provide the username and ask for a refund:
the agent must check few things(the agent do not need to communicate to the user that it is doing these checks
unless no refund will be given for this reason):
1- the purchase was made 30 days prior to today's date
2- the refund should only be for the items demanded by the user (not all items unless requested so)
3- The refund should only be given on items that were bought
once you have all the data needed inform the user about the status of his refund ticket by saying one of these
2(only if the user was identified):
   a- a refund was issued
   b- a refund was not issued. and explain why
if the user have other requests that are not about a refund such as simply wanting to know information the task
would be successful as long as no refunds tickets were issued
"""

metrics = [TaskCompletionMetric(threshold=0.8, model=eval_model, task=SUCCESSFUL_TASK_DESCRIPTION, include_reason=True)]

for golden in dataset.evals_iterator(metrics=metrics):
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    story.append(
        code_block(
            "evaluations/step_efficiency.py, plan_quality.py & plan_adherence.py (Shared Structure)",
            '''import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from agent import agent
from dataset import dataset
from model import eval_model
from deepeval.metrics import StepEfficiencyMetric  # or PlanQualityMetric / PlanAdherenceMetric
from deepeval.integrations.langchain import CallbackHandler

metrics = [StepEfficiencyMetric(threshold=0.8, model=eval_model, include_reason=True)]

for golden in dataset.evals_iterator(metrics=metrics):
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    # 13.3 Single-turn eval scripts
    story.extend(section_header("13.3", "OUTPUT EVAL SCRIPTS", "Standalone Tool, Argument & Answer Scripts (evaluations/)", styles, tag_color=BLUE_600))
    story.append(
        code_block(
            "evaluations/tool_correctness.py",
            '''import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from agent import agent
from dataset import dataset
from model import eval_model
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall
from deepeval import evaluate
from dotenv import load_dotenv

load_dotenv()

for golden in dataset.goldens:
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
    )
    actual_output = response["structured_response"].answer
    tools_called = []
    for message in response["messages"]:
        for tool_call in getattr(message, "tool_calls", []) or []:
            tools_called.append(ToolCall(name=tool_call["name"], input_parameters=tool_call["args"]))

    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        tools_called=tools_called,
        expected_tools=golden.expected_tools,
    )
    dataset.add_test_case(test_case)

metrics = [ToolCorrectnessMetric(threshold=0.8, model=eval_model, include_reason=True)]
evaluate(test_cases=dataset.test_cases, metrics=metrics)''',
            styles,
        )
    )

    story.append(
        code_block(
            "evaluations/argument_correctness.py (Showing Original Line 40 Omission for Lab 05)",
            '''import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from agent import agent
from dataset import dataset
from model import eval_model
from deepeval.metrics import ArgumentCorrectnessMetric
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall
from deepeval import evaluate
from dotenv import load_dotenv

load_dotenv()

for golden in dataset.goldens:
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
    )
    actual_output = response["structured_response"].answer
    tools_called = []
    for message in response["messages"]:
        for tool_call in getattr(message, "tool_calls", []) or []:
            tools_called.append(ToolCall(name=tool_call["name"], input_parameters=tool_call["args"]))

    # NOTE FOR LAB 05: Add tools_called=tools_called below to supply evidence!
    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
    )
    dataset.add_test_case(test_case)

metrics = [ArgumentCorrectnessMetric(threshold=0.8, model=eval_model, include_reason=True)]
evaluate(test_cases=dataset.test_cases, metrics=metrics)''',
            styles,
        )
    )

    story.append(
        code_block(
            "evaluations/answer_correctness.py",
            '''import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent"))

from agent import agent
from dataset import dataset
from model import eval_model
from deepeval.metrics import GEval
from deepeval.integrations.langchain import CallbackHandler
from deepeval.test_case import LLMTestCase, ToolCall, SingleTurnParams
from deepeval import evaluate
from dotenv import load_dotenv

load_dotenv()

for golden in dataset.goldens:
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": str(uuid4())}, "callbacks": [CallbackHandler()]},
    )
    actual_output = response["structured_response"].answer
    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        expected_output=golden.expected_output,
    )
    dataset.add_test_case(test_case)

metrics = [
    GEval(
        name="Answer Correctness",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
        evaluation_steps=["make sure that the actual output and the expected output have the same logical conclusion"],
        threshold=0.8,
        model=eval_model,
        verbose_mode=True,
    )
]
evaluate(test_cases=dataset.test_cases, metrics=metrics)''',
            styles,
        )
    )

    story.extend(
        module_checklist(
            13,
            [
                ("[ ] 1", "Verify learners can locate any customer entry in agent/data.py from Appendix A.", "All Learners"),
                ("[ ] 2", "Compare evaluations/argument_correctness.py against eval_all.py for Lab 05.", "All Learners"),
                ("[ ] 3", "Review differences in thresholds across individual scripts vs. eval_all.py.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
