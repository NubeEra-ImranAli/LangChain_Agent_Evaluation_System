"""Module 06 (Intermediate): Deep Dive into the 4 Trace Metrics (understanding_metrics/)."""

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
            chapter_num=6,
            kicker="TRACE METRICS DEEP DIVE",
            audience="Developers & Trainers (Intermediate)",
            title="Trace Metrics Deep Dive & Standalone Labs (understanding_metrics/)",
            subtitle=(
                "Master TaskCompletionMetric, StepEfficiencyMetric, PlanQualityMetric, and PlanAdherenceMetric "
                "using minimal multiplication-agent labs before tackling full refund evaluations."
            ),
            intro_text=(
                "Before evaluating a multi-rule refund workflow, trainees learn far faster on a tiny, crystal-clear task: "
                "a 1-tool multiplication agent (<code>multiply(a: int, b: int) -> int</code>). The <b>understanding_metrics/</b> "
                "directory isolates each DeepEval metric inside a ~30-line script. In this module, we dissect all four "
                "<b>execution trace metrics</b>—and examine a real live output from our NubeEra gateway run showing why an agent "
                "that gets the right math answer can still score <code>0.12</code> on Step Efficiency!"
            ),
            outcomes=[
                "Run and interpret task_completion.py, step_efficiency.py, plan_quality.py, and plan_adherence.py.",
                "Understand how DeepEval's LLM Judge reads LangChain execution traces captured by CallbackHandler.",
                "Diagnose why StepEfficiencyMetric penalizes redundant LLM follow-up calls even when math is right.",
                "Explain the difference between Plan Quality (was the plan sound?) and Plan Adherence (did execution follow it?).",
                "Know how understanding_metrics/*.py scripts were adapted to honor OPENAI_MODEL from .env.",
            ],
            styles=styles,
            theme_name="teal",
        )
    )

    # 6.1
    story.extend(section_header("6.1", "ISOLATED LEARNING TRACK", "The Multiplication Agent Pattern in understanding_metrics/", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Every trace tutorial in <code>understanding_metrics/</code> shares the same clean scaffold: one simple "
            "<code>multiply(a, b)</code> tool, a concise system prompt, two arithmetic goldens (<code>8 * 6</code> and "
            "<code>7 * 9</code>), and a single DeepEval metric passed to <code>dataset.evals_iterator(metrics=...)</code>. "
            "Because there is no complex refund policy to distract learners, 100% of classroom focus stays on what the metric measures.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 6.1 — The 4 Trace-Based Metrics Compared",
            ["Metric Class", "File in understanding_metrics/", "Question the Judge Answers", "Failure Signal"],
            [
                [
                    "TaskCompletionMetric",
                    "task_completion.py",
                    "Did the agent satisfy the user's request &amp; task goal?",
                    "Skipped tool, wrong answer, or ignored constraints.",
                ],
                [
                    "StepEfficiencyMetric",
                    "step_efficiency.py",
                    "Did the agent achieve the task in minimal necessary steps?",
                    "Repeated lookups, extra reasoning loops, or needless calls.",
                ],
                [
                    "PlanQualityMetric",
                    "plan_quality.py",
                    "Was the agent's internal plan coherent &amp; suitable?",
                    "Missing verification step or illogical tool ordering.",
                ],
                [
                    "PlanAdherenceMetric",
                    "plan_adherence.py",
                    "Did actual tool execution match the agent's stated plan?",
                    "Agent planned A->B->C but improvised or skipped B.",
                ],
            ],
            [0.24, 0.25, 0.28, 0.23],
            styles,
            header_color=TEAL_600,
        )
    )

    # 6.2 TaskCompletionMetric
    story.extend(section_header("6.2", "METRIC 1", "TaskCompletionMetric — Evaluating End-to-End Goal Achievement", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "<b>TaskCompletionMetric</b> checks whether the overall trajectory accomplished the user's goal. When an explicit "
            "<code>task=...</code> rubric is passed (as in <code>evaluations/task_completion.py</code> and <code>eval_all.py</code>), "
            "the judge checks every policy condition in that rubric. When omitted (as in <code>understanding_metrics/task_completion.py</code>), "
            "DeepEval infers task intent directly from the conversation trace.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "understanding_metrics/task_completion.py (Complete Source)",
            '''import os
from langchain.agents import create_agent
from deepeval.integrations.langchain import CallbackHandler
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import TaskCompletionMetric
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

dataset = EvaluationDataset(goldens=[
    Golden(input="What is 8 multiplied by 6?"),
    Golden(input="What is 7 multiplied by 9?"),
])

metrics = [TaskCompletionMetric(model=os.getenv("OPENAI_MODEL", "auto"))]

for golden in dataset.evals_iterator(metrics=metrics):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    # 6.3 StepEfficiencyMetric + Real Output Analysis
    story.extend(section_header("6.3", "METRIC 2", "StepEfficiencyMetric & Real Live Gateway Output Analysis", styles, tag_color=BLUE_600))
    story.append(
        code_block(
            "understanding_metrics/step_efficiency.py (Adapted for .env OPENAI_MODEL)",
            '''import os
from langchain.agents import create_agent
from deepeval.integrations.langchain import CallbackHandler
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import StepEfficiencyMetric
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

dataset = EvaluationDataset(goldens=[
    Golden(input="What is 8 multiplied by 6?"),
    Golden(input="What is 7 multiplied by 9?"),
])

metrics = [StepEfficiencyMetric(model=os.getenv("OPENAI_MODEL", "auto"))]

for golden in dataset.evals_iterator(metrics=metrics):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    story.append(
        callout_box(
            "REAL CLASSROOM CASE STUDY — LIVE RUN ON NUBEERA GATEWAY (STEP EFFICIENCY = 0.12)",
            (
                "When we executed <code>understanding_metrics/step_efficiency.py</code> live via the Web UI against "
                "<code>https://apigw.nubeera.com/v1</code> (<code>model='auto'</code>), the agent computed <b>48</b> and <b>63</b> "
                "accurately—yet <b>Step Efficiency scored 0.12 (0/2 passed)</b>! Why? Inspecting the Judge Reason revealed: "
                "<i>'The tool result \"63\" was already the complete answer, so the final LLM call was superfluous enrichment.'</i> "
                "This is a gold-standard teaching moment: it shows learners how trace metrics catch latency &amp; token overhead that "
                "plain accuracy tests completely miss—and prompts discussion on calibrating thresholds vs. system prompts!"
            ),
            styles,
            kind="trainer",
        )
    )

    story.extend(
        styled_table(
            "Table 6.2 — Dissecting What Happened in Live StepEfficiency Run (test_case_0 & test_case_1)",
            ["Phase", "Trace Step Observed", "Why Judge Penalized Efficiency"],
            [
                ["1", "HumanMessage: 'What is 7 multiplied by 9?'", "Valid initial user prompt."],
                ["2", "LLM Call #1 -> tool_call multiply(a=7, b=9)", "Necessary step to invoke the calculator tool."],
                ["3", "ToolMessage: '63'", "Correct numeric result already obtained."],
                ["4", "LLM Call #2 -> AIMessage('63')", "Strict StepEfficiency judge viewed final wrapping turn as superfluous enrichment, scoring 0.12."],
            ],
            [0.10, 0.42, 0.48],
            styles,
            header_color=BLUE_600,
        )
    )

    # 6.4 PlanQuality & PlanAdherence
    story.extend(section_header("6.4", "METRIC 3 & 4", "PlanQualityMetric & PlanAdherenceMetric", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "<b>PlanQualityMetric</b> and <b>PlanAdherenceMetric</b> examine how an agent structures and executes multi-step "
            "reasoning. Trainers often encounter confusion between these two metrics; use the Architect &amp; Builder analogy below:",
            styles["body"],
        )
    )
    story.append(
        step_card(
            "ANALYTIC PAIR",
            "Plan Quality vs. Plan Adherence (The Architect & Builder Analogy)",
            "Trace Judges",
            "Think of Plan Quality as grading the blueprint and Plan Adherence as grading whether the builder followed it.",
            [
                "PlanQualityMetric: Inspects the agent's implicit/explicit reasoning plan before/during actions. Did the agent recognize it must verify customer history AND today's date BEFORE issuing a refund ticket?",
                "PlanAdherenceMetric: Compares the observed execution steps against that plan. Even a brilliant plan fails Adherence if the agent skips a planned check mid-run.",
                "Real Pattern in Refund Benchmark (README baseline): Plan Adherence scored 0.88 (87.5% pass), whereas Plan Quality scored 0.28 (0% pass)—because the agent acted correctly step-by-step without explicitly articulating a full upfront plan in its reasoning trace!",
            ],
            "If PlanQualityMetric scores low across all cases while TaskCompletion is high, inspect whether the model uses hidden reasoning tokens or needs explicit Chain-of-Thought planning instructions.",
            styles,
            accent=PURPLE_700,
        )
    )

    story.append(
        code_block(
            "understanding_metrics/plan_quality.py & plan_adherence.py (Complete Pattern)",
            '''import os
from langchain.agents import create_agent
from deepeval.integrations.langchain import CallbackHandler
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import PlanQualityMetric, PlanAdherenceMetric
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

dataset = EvaluationDataset(goldens=[
    Golden(input="What is 8 multiplied by 6?"),
    Golden(input="What is 7 multiplied by 9?"),
])

# Swap between PlanQualityMetric(...) and PlanAdherenceMetric(...)
metrics = [PlanQualityMetric(model=os.getenv("OPENAI_MODEL", "auto"))]

for golden in dataset.evals_iterator(metrics=metrics):
    agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"callbacks": [CallbackHandler()]},
    )''',
            styles,
        )
    )

    # 6.5 Judge Scoring Guide for Trainers
    story.extend(section_header("6.5", "TRAINER GUIDE", "How to Coach Learners on Interpreting Trace Metric Scores", styles, tag_color=EMERALD_600))
    story.extend(
        styled_table(
            "Table 6.3 — Diagnostic Playbook When a Trace Metric Fails",
            ["Failing Pattern", "Most Likely Root Cause", "Classroom Tuning Action"],
            [
                ["TaskCompletion &lt; 0.80", "Agent violated policy rule or ignored part of request.", "Tighten agent/prompts.py instructions or check tool docstrings."],
                ["StepEfficiency &lt; 0.80", "Redundant tool calls or noisy intermediate turns.", "Remove ambiguity in system prompt; trim extra tool calls."],
                ["PlanQuality &lt; 0.80", "Model jumps straight to tool call without outlining plan.", "Add explicit 'Plan your verification steps before calling tools' prompt guidance."],
                ["PlanAdherence &lt; 0.80", "Agent stated plan A->B->C but skipped step B.", "Simplify tool contracts or check conflicting prompt instructions."],
            ],
            [0.24, 0.36, 0.40],
            styles,
            header_color=EMERALD_600,
        )
    )

    story.append(
        do_avoid_pair(
            "Teaching Trace Metrics Effectively",
            [
                "Always read the full DeepEval <b>Reason</b> column aloud in class—scores alone don't tell engineers what to fix.",
                "Show how changing <code>system_prompt</code> from 'Be concise.' to explicit step guidance alters Plan Quality &amp; Step Efficiency.",
                "Run <code>understanding_metrics/</code> first in every training batch to keep API costs tiny during conceptual learning.",
            ],
            [
                "Never treat a low StepEfficiency score on a simple ReAct agent as a broken math tool—check whether the ReAct post-tool summarization turn triggered the penalty.",
                "Do not forget <code>model=os.getenv('OPENAI_MODEL', 'auto')</code> when instantiating metrics without arguments (default falls back to gpt-4o!).",
                "Avoid ignoring <code>include_reason=True</code> when building custom evaluation pipelines.",
            ],
            styles,
        )
    )

    # 6.6 Diagnostic Quadrant Matrix
    story.extend(section_header("6.6", "DIAGNOSTIC QUADRANT", "Combining All 4 Trace Metrics into Actionable Triage", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "When evaluating a real agent, never look at one trace metric in isolation. Use the 4-quadrant diagnostic table below "
            "to show learners how combinations of Task Completion, Step Efficiency, Plan Quality, and Plan Adherence pinpoint "
            "the exact engineering fix.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 6.4 — 4-Metric Trace Diagnostic Matrix for AI Engineers",
            ["Observed Metric Pattern", "Diagnosis", "Recommended Fix"],
            [
                ["Task HIGH, Efficiency LOW", "Agent solved the task correctly but took redundant calls or extra wrap-up turns.", "Trim verbose prompt instructions; inspect extra LLM turns."],
                ["Task HIGH, Plan Quality LOW", "Agent succeeded implicitly without articulating a clear multi-step plan.", "Add explicit planning guidelines in system prompt if transparency needed."],
                ["Plan Quality HIGH, Adherence LOW", "Agent wrote a good plan but diverged or skipped a check mid-execution.", "Clarify @tool docstrings and reduce conflicting constraints."],
                ["Task LOW, Tool Efficiency HIGH", "Agent finished fast (1–2 steps) by skipping mandatory verification tools!", "Strengthen prompt rules forcing get_today_date() &amp; lookup first."],
            ],
            [0.28, 0.36, 0.36],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 6.7 Classroom Discussion Questions
    story.extend(section_header("6.7", "FACILITATION PROMPTS", "Trainer Discussion Prompts & Live Classroom Experiment", styles, tag_color=TEAL_600))
    story.append(
        step_card(
            "DEMO EXPERIMENT",
            "Live 5-Minute Prompt-Tuning Experiment on step_efficiency.py",
            "Trainer Projector",
            "Run step_efficiency.py once unmodified, record the score, then edit only system_prompt:",
            [
                "Run A (Baseline): system_prompt='Be concise.' -> Observe tool call + final enrichment turn.",
                "Run B (Strict): system_prompt='Call multiply once and respond with ONLY the numeric result.'",
                "Discuss with learners: How did StepEfficiency score and Judge Reason change between Run A and Run B?",
            ],
            "This 5-minute experiment makes trace metrics tangible—students immediately see how prompt wording changes graph behavior.",
            styles,
            accent=TEAL_600,
        )
    )

    story.extend(
        module_checklist(
            6,
            [
                ("[ ] 1", "Run understanding_metrics/task_completion.py and inspect the trace report.", "All Learners"),
                ("[ ] 2", "Run understanding_metrics/step_efficiency.py and explain why superfluous calls reduce score.", "All Learners"),
                ("[ ] 3", "Contrast PlanQualityMetric vs. PlanAdherenceMetric in plain English.", "All Learners"),
                ("[ ] 4", "Verify all 4 scripts read OPENAI_MODEL from .env cleanly.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
