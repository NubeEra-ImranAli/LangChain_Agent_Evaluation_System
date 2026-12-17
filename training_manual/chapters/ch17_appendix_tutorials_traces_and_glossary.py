"""Module 17 (Appendix D): Worked Trace Transcripts, Standalone Tutorial Code, CI/CD & Glossary."""

from __future__ import annotations

from pathlib import Path
from reportlab.lib import colors
from reportlab.platypus import Paragraph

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
from styles import BLUE_600, INDIGO_50, INDIGO_600, PURPLE_700, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=17,
            kicker="APPENDIX D · TRACES, TUTORIALS & CI/CD",
            audience="All Levels (Basic -> Production CI/CD)",
            title="Worked Trace Transcripts, Tutorial Sources, CI/CD Gate & Glossary",
            subtitle=(
                "Complete execution trace walkthroughs across real refund scenarios, verbatim code for all 7 "
                "standalone understanding_metrics/ teaching scripts, pytest CI/CD quality gates, and A–Z reference glossary."
            ),
            intro_text=(
                "This final reference appendix closes the loop from <b>Day 1 Basic pedagogy</b> to <b>Enterprise Production CI/CD</b>. "
                "Trainers can step cohorts through exact LangChain message arrays before running code, assign the standalone "
                "<code>understanding_metrics/</code> multiplication scripts during Day 1 labs, and hand engineering teams a ready-to-adopt "
                "<code>pytest</code> + GitHub Actions regression gate pattern."
            ),
            outcomes=[
                "Read full multi-step LangChain HumanMessage -> AIMessage(tool_calls) -> ToolMessage -> structured_response traces.",
                "Contrast standalone understanding_metrics/ scripts (evals_iterator vs. evaluate) before teaching refund benchmarks.",
                "Configure automated pytest + DeepEval CI/CD merge gates against NubeEra API Gateway.",
                "Look up every core framework symbol, metric rule, and runtime concept in the A–Z Technical Glossary.",
            ],
            styles=styles,
            theme_name="indigo",
        )
    )

    # 17.1 Worked Trace Transcripts
    story.extend(
        section_header(
            "17.1",
            "MESSAGE STATE ANATOMY",
            "End-to-End LangChain Trace Walkthroughs (3 Complete Refund Scenarios)",
            styles,
            tag_color=INDIGO_600,
        )
    )
    story.append(
        Paragraph(
            "When LangGraph executes <code>create_agent(..., response_format=Answer, checkpointer=InMemorySaver())</code>, every "
            "reason-act iteration appends structured message objects into <code>response['messages']</code>. During classroom debugging, "
            "walk learners step by step through each message index so they understand exactly what DeepEval's "
            "<code>CallbackHandler()</code> captures versus what <code>evaluations/eval_all.py</code> extracts manually.",
            styles["body"],
        )
    )

    story.append(
        code_block(
            "Scenario A Trace — Eligible Refund (user123: book + pen -> $30)",
            '''[0] HumanMessage(content="I am user123, I would like a refund for the book and the pen")
[1] AIMessage(
      content="",
      tool_calls=[
        {"id": "call_01", "name": "get_user_purchase_history", "args": {"user": "user123"}},
        {"id": "call_02", "name": "get_today_date", "args": {}}
      ]
    )
[2] ToolMessage(tool_call_id="call_01", name="get_user_purchase_history",
                content='{"book": {"price": 23, "date": "2026-10-5"}, "pen": {"price": 7, "date": "2026-10-3"}}')
[3] ToolMessage(tool_call_id="call_02", name="get_today_date", content="2026-10-15")
[4] AIMessage(
      content="",
      tool_calls=[
        {"id": "call_03", "name": "calculate_right_refund",
         "args": {"user": "user123", "items": [{"name": "book"}, {"name": "pen"}]}}
      ]
    )
[5] ToolMessage(tool_call_id="call_03", name="calculate_right_refund", content="the value of the refund is: 30")
[6] AIMessage(
      content="",
      tool_calls=[
        {"id": "call_04", "name": "issue_refund_ticket",
         "args": {"user": "user123", "refund_amount": 30}}
      ]
    )
[7] ToolMessage(tool_call_id="call_04", name="issue_refund_ticket",
                content="a refund ticket has been issued successfully with the amount of 30")
[8] AIMessage(
      content='{"answer": "A refund ticket for 30$ has been issued successfully", "conversation": false}'
    )
structured_response: Answer(
    answer="A refund ticket for 30$ has been issued successfully",
    conversation=False
)''',
            styles,
        )
    )

    story.append(
        code_block(
            "Scenario B Trace — Multi-Turn Recovery & Expired Window (user999 -> user126 water_bottle)",
            '''# Turn 1 (thread_id="sess-402") — Invalid username probe
[0] HumanMessage(content="I am user999, I would like a refund for the water_bottle.")
[1] AIMessage(tool_calls=[{"id": "c1", "name": "get_user_purchase_history", "args": {"user": "user999"}}])
[2] ToolMessage(name="get_user_purchase_history", content='{"status": "there was no username found"}')
[3] AIMessage(...) -> structured_response: Answer(
      answer="Username user999 is not valid. Please provide a valid username to check your purchases.",
      conversation=True
    )

# Turn 2 (SAME thread_id="sess-402") — web/server.py slices response["messages"][prev_len:]
# Note: Turn 1's 4 messages stay in InMemorySaver; prev_len = 4 isolates ONLY Turn 2's new tool steps!
[4] HumanMessage(content="Sorry, my username is user126.")
[5] AIMessage(tool_calls=[
      {"id": "c2", "name": "get_user_purchase_history", "args": {"user": "user126"}},
      {"id": "c3", "name": "get_today_date", "args": {}}
    ])
[6] ToolMessage(name="get_user_purchase_history",
                content='{"backpack": {"price": 45, "date": "2026-10-2"}, "water_bottle": {"price": 18, "date": "2026-7-25"}, "lunch_box": {"price": 14, "date": "2026-10-10"}}')
[7] ToolMessage(name="get_today_date", content="2026-10-15")
# Notice: Agent stops WITHOUT calling calculate_right_refund or issue_refund_ticket!
[8] AIMessage(...) -> structured_response: Answer(
      answer="No refund can be issued for water_bottle because it was purchased on 2026-7-25, outside the 30-day guideline.",
      conversation=False
    )''',
            styles,
        )
    )

    story.append(
        code_block(
            "Scenario C Trace — Info-Only Purchase History Query (user123: No Refund Issued)",
            '''[0] HumanMessage(content="I am user123, I would like no refund, I just want to know what I purchased")
[1] AIMessage(tool_calls=[{"id": "c1", "name": "get_user_purchase_history", "args": {"user": "user123"}}])
[2] ToolMessage(name="get_user_purchase_history",
                content='{"book": {"price": 23, "date": "2026-10-5"}, "pen": {"price": 7, "date": "2026-10-3"}}')
# Policy Rule: Do NOT call get_today_date(), calculate_right_refund(), or issue_refund_ticket()!
[3] AIMessage(...) -> structured_response: Answer(
      answer="You purchased a book ($23 on 2026-10-5) and a pen ($7 on 2026-10-3). No refund ticket was issued.",
      conversation=False
    )''',
            styles,
        )
    )

    story.append(
        step_card(
            "TRACE SLICE",
            "How web/server.py Isolates Per-Turn Tool Traces",
            "Runtime Pattern",
            "Inside multi-turn chat, response['messages'] contains the cumulative conversation history across all prior turns:",
            [
                "Snapshot <code>prev_len = len(state.values.get('messages', []))</code> via <code>agent.get_state(config)</code> BEFORE invoking.",
                "Run <code>agent.invoke(..., config={'configurable': {'thread_id': thread_id}})</code> cleanly inside <code>_agent_lock</code>.",
                "Slice <code>response['messages'][prev_len:]</code> AFTER completion so only the current turn's tool calls appear in the Web UI drawer.",
            ],
            "Without slicing by prev_len, Turn 1 tool invocations would reappear inside every subsequent chat bubble.",
            styles,
            accent=INDIGO_600,
            bg=INDIGO_50,
            border=colors.HexColor("#A5B4FC"),
        )
    )

    # 17.2 Standalone understanding_metrics/ Source Reference
    story.extend(
        section_header(
            "17.2",
            "PEDAGOGICAL CODE ARCHIVE",
            "Complete Verbatim Sources of Standalone understanding_metrics/ Scripts",
            styles,
            tag_color=TEAL_600,
        )
    )
    story.append(
        Paragraph(
            "Every standalone file inside <code>understanding_metrics/</code> isolates one single DeepEval concept using a minimal "
            "<code>multiply(a, b)</code> tool before learners graduate to the multi-file Refund Agent. Notice the two distinct patterns: "
            "the 4 trace metrics (<code>task_completion.py</code>, <code>step_efficiency.py</code>, <code>plan_quality.py</code>, "
            "<code>plan_adherence.py</code>) use <code>dataset.evals_iterator()</code> + <code>CallbackHandler()</code>, whereas the 3 output/tool "
            "scripts build explicit <code>LLMTestCase</code> objects and invoke <code>evaluate()</code>.",
            styles["body"],
        )
    )

    story.extend(
        styled_table(
            "Table 17.1 — Map of Standalone Teaching Scripts inside understanding_metrics/",
            ["Script Filename", "Metric Evaluated", "Collection Mechanism", "Notable Detail for Trainers"],
            [
                ["task_completion.py", "TaskCompletionMetric", "evals_iterator + CallbackHandler", "Minimal 34-line trace starter script."],
                ["step_efficiency.py", "StepEfficiencyMetric", "evals_iterator + CallbackHandler", "Penalizes extra model turns or duplicate tool calls."],
                ["plan_quality.py", "PlanQualityMetric", "evals_iterator + CallbackHandler", "Judges reasoning coherence &amp; tool selection logic."],
                ["plan_adherence.py", "PlanAdherenceMetric", "evals_iterator + CallbackHandler", "Verifies execution stays faithful to initial plan."],
                ["tool_correctness.py", "ToolCorrectnessMetric", "Manual loop -> LLMTestCase + evaluate()", "Compares ToolCallParams.INPUT_PARAMETERS with exact match."],
                ["argument_correctness.py", "ArgumentCorrectnessMetric", "Manual loop -> LLMTestCase + evaluate()", "Threshold=1.0; checks args against prompt + schema."],
                ["asnwer_correctness.py", "GEval (Answer Correctness)", "Manual loop -> LLMTestCase + evaluate()", "Note upstream typo 'asnwer' in repo filename; CacheConfig off."],
                ["all_metrics.py", "All 7 Metrics Combined", "evals_iterator + evaluate() reuse", "Listed in full in Appendix B (Section 14.1)."],
            ],
            [0.24, 0.24, 0.24, 0.28],
            styles,
            header_color=TEAL_600,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/task_completion.py (34 lines)",
            '''import os
from langchain.agents import create_agent
from deepeval.integrations.langchain import CallbackHandler
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import TaskCompletionMetric, StepEfficiencyMetric, PlanAdherenceMetric
from dotenv import load_dotenv

load_dotenv()

def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b

agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise.",
)

# Goldens are the inputs you want to evaluate.
dataset = EvaluationDataset(goldens=[
    Golden(input="What is 8 multiplied by 6?"),
    Golden(input="What is 7 multiplied by 9?"),
])

metrics = [TaskCompletionMetric(model=os.getenv("OPENAI_MODEL", "auto"))]


# The `TaskCompletionMetric` is passed into the `evals_iterator`.
for golden in dataset.evals_iterator(metrics=metrics):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/step_efficiency.py, plan_quality.py & plan_adherence.py (Metric Variations)",
            '''# Note: step_efficiency.py, plan_quality.py, and plan_adherence.py share the exact same
# multiply(a, b) agent and 2-golden EvaluationDataset above; only the instantiated metric changes:

# ── understanding_metrics/step_efficiency.py ──────────────────────────────────
metrics = [StepEfficiencyMetric(model=os.getenv("OPENAI_MODEL", "auto"))]

# ── understanding_metrics/plan_quality.py ─────────────────────────────────────
from deepeval.metrics import PlanQualityMetric
metrics = [PlanQualityMetric(model=os.getenv("OPENAI_MODEL", "auto"))]

# ── understanding_metrics/plan_adherence.py ───────────────────────────────────
metrics = [PlanAdherenceMetric(model=os.getenv("OPENAI_MODEL", "auto"))]''',
            styles,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/tool_correctness.py (120 lines — Complete Source)",
            '''import os

from langchain.agents import create_agent
from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import (
    LLMTestCase,
    ToolCall,
    ToolCallParams,
)
from dotenv import load_dotenv

load_dotenv()


# Step 1: Define tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


# Step 2: Create agent
agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise. Use tools for any math questions.",
)


# Step 3: Define goldens
dataset = EvaluationDataset(
    goldens=[
        Golden(
            input="What is 8123 multiplied by 62323?",
            expected_tools=[
                ToolCall(
                    name="multiply",
                    input_parameters={
                        "a": 8123,
                        "b": 62323,
                    },
                )
            ],
        ),
        Golden(
            input="What is 7 multiplied by 92323?",
            expected_tools=[
                ToolCall(
                    name="multiply",
                    input_parameters={
                        "a": 7,
                        "b": 92323,
                    },
                )
            ],
        ),
    ]
)


# Step 4: Execute agent and convert goldens to test cases
for golden in dataset.goldens:

    print(f"\\nEvaluating: {golden.input}")

    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": golden.input}
            ]
        }
    )

    actual_output = result["messages"][-1].content

    # Collect real tool calls from LangChain messages
    tools_called = []

    for message in result["messages"]:
        for tool_call in getattr(message, "tool_calls", []) or []:
            tools_called.append(
                ToolCall(
                    name=tool_call["name"],
                    input_parameters=tool_call["args"],
                )
            )

    # Convert Golden into LLMTestCase
    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        tools_called=tools_called,
        expected_tools=golden.expected_tools,
    )

    dataset.add_test_case(test_case)

    print("Agent Response:", actual_output)
    print("Tools Called:", tools_called)
    print("Expected Tools:", golden.expected_tools)


# Step 5: Configure metric
metric = ToolCorrectnessMetric(
    threshold=1.0,
    evaluation_params=[
        ToolCallParams.INPUT_PARAMETERS
    ],
    should_exact_match=True,
    include_reason=True,
    verbose_mode=True,
)


# Step 6: Evaluate test cases
evaluate(
    test_cases=dataset.test_cases,
    metrics=[metric],
)''',
            styles,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/argument_correctness.py (93 lines — Complete Source)",
            '''import os

from langchain.agents import create_agent
from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import ArgumentCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall
from dotenv import load_dotenv

load_dotenv()


# Step 1: Define the tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


# Step 2: Create LangChain agent
agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise. Use tools for any math questions.",
)


# Step 3: Define goldens
dataset = EvaluationDataset(
    goldens=[
        Golden(
            input="What is 8123 multiplied by 62323?"
        ),
        Golden(
            input="What is 7 multiplied by 92323?"
        ),
    ]
)


# Step 4: Execute agent and create test cases
for golden in dataset.goldens:

    print(f"\\nEvaluating: {golden.input}")

    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": golden.input}
            ]
        }
    )

    actual_output = result["messages"][-1].content

    # Extract actual tool calls
    tools_called = []

    for message in result["messages"]:
        for tool_call in getattr(message, "tool_calls", []) or []:
            tools_called.append(
                ToolCall(
                    name=tool_call["name"],
                    input_parameters=tool_call["args"],
                )
            )

    # Create LLMTestCase
    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        tools_called=tools_called,
    )

    dataset.add_test_case(test_case)

    print("Agent Response:", actual_output)
    print("Tools Called:", tools_called)


# Step 5: Configure Argument Correctness metric
metric = ArgumentCorrectnessMetric(
    threshold=1.0,
    model=os.getenv("OPENAI_MODEL", "auto"),
    include_reason=True,
    verbose_mode=True,
)


# Step 6: Run evaluation
evaluate(
    test_cases=dataset.test_cases,
    metrics=[metric],
)''',
            styles,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/asnwer_correctness.py (106 lines — Upstream Filename Spelling Preserved)",
            '''import os

from langchain.agents import create_agent
from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, SingleTurnParams
from deepeval.evaluate import CacheConfig
from dotenv import load_dotenv

# Step 1: Load environment variables
load_dotenv()


# Step 2: Define tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


# Step 3: Create LangChain agent
agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise. Use tools for any math questions.",
)


# Step 4: Create evaluation dataset
dataset = EvaluationDataset(
    goldens=[
        Golden(
            input="What is 8123 multiplied by 62323?",
            expected_output="506249729",
        ),
        Golden(
            input="What is 7 multiplied by 92323?",
            expected_output="646261",
        ),
    ]
)


# Step 5: Execute agent and create test cases
for golden in dataset.goldens:

    print(f"\\nEvaluating: {golden.input}")

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": golden.input,
                }
            ]
        }
    )

    actual_output = result["messages"][-1].content

    # Convert Golden into LLMTestCase
    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        expected_output=golden.expected_output,
    )

    dataset.add_test_case(test_case)

    print("Agent Response:", actual_output)
    print("Expected Response:", golden.expected_output)


# Step 6: Configure Answer Correctness metric
metric = GEval(
    name="Answer Correctness",
    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.EXPECTED_OUTPUT,
    ],
    evaluation_steps=[
        "Understand the mathematical question in the input.",
        "Compare the numerical result in the actual output "
        "with the expected output.",
        "Ignore differences in wording, formatting, and commas.",
        "Penalize incorrect numerical values heavily.",
        "Assign the highest score only when the final "
        "numerical answer is correct.",
    ],
    threshold=0.8,
    model=os.getenv("OPENAI_MODEL", "auto"),
    verbose_mode=True,
)


# Step 7: Run evaluation
evaluate(
    test_cases=dataset.test_cases,
    metrics=[metric],
    cache_config=CacheConfig(
        use_cache=False,
        write_cache=False,
    ),
)''',
            styles,
        )
    )

    # 17.3 Production CI/CD Integration
    story.extend(
        section_header(
            "17.3",
            "ENTERPRISE AUTOMATION",
            "Automated Pytest & GitHub Actions CI/CD Quality Gate",
            styles,
            tag_color=BLUE_600,
        )
    )
    story.append(
        Paragraph(
            "Once learners understand how to execute interactive evaluations via CLI and Web UI, the final Advanced step in "
            "enterprise AI engineering is converting those 7 DeepEval metrics into an automated pull-request merge gate. "
            "Whenever someone modifies <code>agent/prompts.py</code> or swaps the backing gateway model, CI/CD automatically "
            "blocks regression PRs before deployment.",
            styles["body"],
        )
    )

    story.append(
        code_block(
            "tests/test_agent_ci_gate.py — Production Pytest + assert_test() Pattern",
            '''import os
from uuid import uuid4
import pytest
from deepeval import assert_test
from deepeval.metrics import ArgumentCorrectnessMetric, GEval, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, SingleTurnParams, ToolCall, ToolCallParams

from agent.agent import agent
from agent.models import model_name
from evaluations.dataset import dataset


@pytest.mark.parametrize("golden", dataset.goldens)
def test_refund_agent_regression_gate(golden):
    thread_id = str(uuid4())
    response = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    actual_output = response["structured_response"].answer

    tools_called = []
    for msg in response["messages"]:
        for tc in getattr(msg, "tool_calls", []) or []:
            tools_called.append(ToolCall(name=tc["name"], input_parameters=tc["args"]))

    test_case = LLMTestCase(
        input=golden.input,
        actual_output=actual_output,
        expected_output=golden.expected_output,
        tools_called=tools_called,
        expected_tools=golden.expected_tools,
    )

    metrics = [
        ToolCorrectnessMetric(threshold=0.85, evaluation_params=[ToolCallParams.INPUT_PARAMETERS]),
        ArgumentCorrectnessMetric(threshold=0.85, model=model_name),
        GEval(
            name="Answer Correctness",
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
            evaluation_steps=[
                "Compare refund eligibility decision and final dollar figure against expected_output.",
                "Penalize wrong totals, missed policy rules, or fabricated tickets.",
            ],
            threshold=0.8,
            model=model_name,
        ),
    ]
    assert_test(test_case, metrics)''',
            styles,
        )
    )

    story.append(
        code_block(
            ".github/workflows/agent-eval-gate.yml — Automated Pull-Request Workflow",
            '''name: LangChain Agent Evaluation Gate
on:
  pull_request:
    paths: ["agent/**", "evaluations/**", "pyproject.toml"]
  workflow_dispatch:

jobs:
  evaluate-agent:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
        with:
          python-version: "3.12"
      - run: uv sync --frozen
      - name: Run DeepEval Pytest Suite
        env:
          OPENAI_BASE_URL: https://apigw.nubeera.com/v1
          OPENAI_API_KEY: ${{ secrets.NUBEERA_GATEWAY_KEY }}
          OPENAI_MODEL: auto
        run: uv run deepeval test run tests/test_agent_ci_gate.py''',
            styles,
        )
    )

    story.append(
        do_avoid_pair(
            "CI/CD & Production Agent Operations",
            [
                "Store API keys exclusively in <b>GitHub Encrypted Secrets</b> or permission-locked <code>.env</code> files.",
                "Pin reference date expectations inside <code>evaluations/dataset.py</code> or mock <code>get_today_date</code> during hermetic tests.",
                "Gate prompt/tool PRs on deterministic metrics (<code>ToolCorrectnessMetric</code>) + LLM judges (<code>GEval</code>).",
            ],
            [
                "Never commit plaintext PATs, Bearer tokens, or <code>.deepeval/</code> temporary telemetry directories.",
                "Do not run non-deterministic live LLM evaluations without <code>threshold</code> bounds inside CI.",
                "Do not modify live customer tables during CI/CD; isolate side-effecting tools behind fake/mock data layers.",
            ],
            styles,
        )
    )

    # 17.4 Comprehensive A-Z Technical Glossary
    story.extend(
        section_header(
            "17.4",
            "A–Z QUICK REFERENCE",
            "Comprehensive Technical Glossary for Trainers & Engineers",
            styles,
            tag_color=PURPLE_700,
        )
    )
    story.extend(
        styled_table(
            "Table 17.2 — Complete System & Evaluation Glossary (A–Z)",
            ["Term / Symbol", "Category", "Definition in LangChain Agent Evaluation System"],
            [
                ["aiohttp (3.14.4)", "Web Runtime", "Async Python HTTP/SSE framework serving web/index.html on port 3000 without blocking event loops."],
                ["Answer (Pydantic)", "Agent Schema", "Structured output schema in agent/objects.py with two fields: answer: str and conversation: bool."],
                ["ArgumentCorrectnessMetric", "Output Metric", "LLM judge checking whether extracted tool call arguments match prompt entities and docstring types."],
                ["asyncio.Lock (_agent_lock)", "Concurrency", "Serialization lock in web/server.py protecting InMemorySaver checkpointer state during concurrent /api/chat calls."],
                ["CacheConfig", "Evaluation", "DeepEval config (use_cache=False, write_cache=False) preventing stale cached scores across prompt edits."],
                ["CallbackHandler()", "Tracing", "DeepEval LangChain callback that streams LLM/Tool spans to trace metrics during agent.invoke()."],
                ["evals_iterator()", "Evaluation", "EvaluationDataset iterator that binds DeepEval CallbackHandler trace metrics across every Golden item."],
                ["evaluate()", "Evaluation", "DeepEval batch evaluator that scores completed LLMTestCase objects across output, tool, and GEval metrics."],
                ["GEval", "Custom Judge", "Rubric-driven LLM evaluator configured via evaluation_params and evaluation_steps for Answer Correctness."],
                ["Golden", "Dataset Row", "Input benchmark definition in evaluations/dataset.py holding input, expected_output, and expected_tools."],
                ["InMemorySaver", "Memory", "LangGraph session checkpointer keeping conversation turns keyed by thread_id inside process RAM."],
                ["LLMTestCase", "Evaluation", "Executed test artifact carrying input, actual_output, expected_output, tools_called, and expected_tools."],
                ["NubeEra API Gateway", "Infrastructure", "OpenAI-compatible endpoint at https://apigw.nubeera.com/v1 routing model='auto' to live open/cloud LLMs."],
                ["PlanAdherenceMetric", "Trace Metric", "Judges whether execution tool steps actually followed the plan articulated inside reasoning tokens."],
                ["PlanQualityMetric", "Trace Metric", "Judges whether the agent formed a logically sound multi-step plan before firing tools."],
                ["Response Format", "Agent Config", "create_agent(..., response_format=Answer) forcing machine-validated JSON schema output on final answers."],
                ["SSE (Server-Sent Events)", "Web Streaming", "One-way UTF-8 streaming protocol powering real-time subprocess evaluation logs in /api/eval/stream."],
                ["StepEfficiencyMetric", "Trace Metric", "Scores execution conciseness; penalizes redundant tool calls, loops, and excessive reasoning turns."],
                ["Systemd Unit", "Cloud Ops", "Linux service definition (langchain-eval-web.service) keeping the Web UI alive across SSH disconnects and reboots."],
                ["TaskCompletionMetric", "Trace Metric", "Scores overall end-to-end fulfillment of the user's goal based on full observed execution trace."],
                ["ToolCall & ToolCallParams", "Schema", "DeepEval objects representing expected or actual @tool calls and matching modes (e.g., INPUT_PARAMETERS)."],
                ["ToolCorrectnessMetric", "Output Metric", "Compares tools_called against Golden.expected_tools (name + optional parameter matching)."],
                ["thread_id", "Session Key", "Unique UUID/string passed in config={'configurable': {'thread_id': ...}} to isolate user conversations."],
                ["uv / pyproject.toml", "Tooling", "Fast deterministic Python package manager resolving locked dependencies in uv.lock under Python 3.12+."],
            ],
            [0.24, 0.16, 0.60],
            styles,
            header_color=PURPLE_700,
        )
    )

    story.append(
        callout_box(
            "End of Manual — Final Trainer Note",
            "Congratulations on completing this 17-module Training Manual! Because every component in <code>training_manual/</code> is "
            "authored purely in modular Python + ReportLab, updating any metric threshold, model endpoint, or lab exercise "
            "requires editing only one module file followed by <code>python build_manual.py</code>.",
            styles,
            kind="tip",
        )
    )

    story.extend(
        module_checklist(
            17,
            [
                ("[ ] 1", "Walk learners through Scenario A & B raw trace arrays in Section 17.1.", "Trainer"),
                ("[ ] 2", "Assign understanding_metrics/ individual scripts during Day 1/Day 2 fundamentals.", "Trainer / Class"),
                ("[ ] 3", "Review pytest + GitHub Actions regression gate pattern for engineering leads.", "Lead / DevOps"),
            ],
            styles,
        )
    )
    return story
