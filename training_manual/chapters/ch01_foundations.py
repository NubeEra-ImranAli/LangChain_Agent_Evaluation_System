"""Module 01 (Basic): Course Orientation, Trainer Guide & AI Agent Fundamentals."""

from __future__ import annotations

from pathlib import Path
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, Spacer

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
from diagrams import agent_loop_diagram
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=1,
            kicker="ORIENTATION & FUNDAMENTALS",
            audience="Trainers & All Learners (Basic)",
            title="Course Orientation, Trainer Guide & AI Agent Fundamentals",
            subtitle=(
                "Understand how tool-using LangChain agents work, why traditional unit tests fall short, "
                "and how this 12-module training path progresses from beginner concepts to production deployment."
            ),
            intro_text=(
                "Welcome to the official Trainer and Practitioner Manual for the <b>LangChain Agent Evaluation System</b>. "
                "In modern AI engineering, generating a fluent text reply is the easy part—the real engineering challenge is "
                "ensuring an autonomous agent respects business rules, selects the right tools, passes accurate arguments, "
                "and avoids costly hallucinations. This manual guides learners step by step from basic Python setup and "
                "single-agent reasoning loops through all seven DeepEval evaluation metrics, interactive Web UI streaming, "
                "custom API gateway routing, and cloud deployment."
            ),
            outcomes=[
                "Explain the architectural difference between a stateless LLM prompt and a stateful, tool-using AI agent.",
                "Trace the 4-stage reasoning loop (User Input -> LLM Reasoning -> Tool Execution -> Structured Reply).",
                "Navigate the two learning tracks inside the repository: understanding_metrics/ and evaluations/.",
                "Follow the 3-day Trainer Delivery Roadmap across Basic, Intermediate, and Advanced modules.",
                "Use the built-in Refund Support Agent domain to teach policy verification, edge cases, and failure triage.",
                "Master all 14 core AI agent and DeepEval engineering terms in the foundational glossary.",
            ],
            styles=styles,
            theme_name="purple",
        )
    )

    story.append(
        callout_box(
            "TRAINER FACILITATION NOTE — HOW TO USE THIS MANUAL IN CLASS",
            (
                "Each module opens with explicit <b>Learning Outcomes</b> and ends with an <b>Operational Sign-Off Checklist</b>. "
                "For mixed-experience cohorts, teach <b>Modules 01–04</b> on Day 1 (Basic Agent Engineering), "
                "<b>Modules 05–08</b> on Day 2 (DeepEval Metrics &amp; Automated Pipelines), and <b>Modules 09–12</b> on Day 3 "
                "(Web UI, NubeEra Gateway, Cloud Operations, and Hands-On Labs). Encourage trainees to run commands on the "
                "Web UI first before reading source files so concepts click visually."
            ),
            styles,
            kind="trainer",
        )
    )

    # 1.1
    story.extend(section_header("1.1", "CURRICULUM ROADMAP", "Basic to Advanced Learning Progression", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Trainees enter AI engineering courses with varying levels of Python and LLM familiarity. "
            "Instead of jumping straight into multi-metric evaluation code, this manual builds knowledge in three progressive tiers. "
            "Each tier builds directly upon artifacts created in the previous tier so learners see how prompts, tools, memory, "
            "goldens, traces, and web endpoints fit together as one cohesive system.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.1 — Three-Tier Training Progression (Basic -> Intermediate -> Advanced)",
            ["Tier & Modules", "Target Audience", "Core Technical Focus", "Hands-On Deliverable"],
            [
                [
                    "Tier 1: Basic\n(Modules 01–03)",
                    "Beginners, Analysts, QA Staff",
                    "AI agent concepts, Python 3.12 + uv setup, .env secrets, system prompts, Pydantic schemas, InMemorySaver.",
                    "Working Refund Agent conversation in CLI or Web UI.",
                ],
                [
                    "Tier 2: Intermediate\n(Modules 04–07)",
                    "Python Developers &amp; Prompt Engineers",
                    "@tool design, sample customer data, Golden vs. LLMTestCase, CallbackHandler tracing, 7 DeepEval metrics.",
                    "Standalone metric runs on multiplication &amp; refund agents.",
                ],
                [
                    "Tier 3: Advanced\n(Modules 08–12)",
                    "AI Engineers, Tech Leads, DevOps",
                    "Two-stage eval_all.py pipeline, date alignment, aiohttp SSE server, NubeEra gateway routing, GCP systemd.",
                    "Live public/tunneled Web UI &amp; custom GEval benchmark.",
                ],
            ],
            [0.18, 0.20, 0.36, 0.26],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 1.2
    story.extend(section_header("1.2", "CORE CONCEPTS", "Chatbot vs. Tool-Using AI Agent", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Many beginners confuse a standard ChatGPT-style prompt completion with an AI Agent. "
            "A plain LLM call is <b>stateless</b> and relies purely on static training weights—it cannot look up today's date, "
            "query a customer's purchase history, or issue a refund ticket. By contrast, a <b>LangChain Agent</b> wraps the LLM "
            "inside an iterative control loop with access to external Python functions (tools), conversation memory, and a "
            "strict output schema.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.2 — Standard LLM Completion vs. LangChain Tool-Using Agent",
            ["Dimension", "Standard LLM Prompt", "LangChain Refund Agent (This Project)"],
            [
                ["Knowledge Source", "Frozen pre-training weights only", "Live tool calls into agent/data.py &amp; system clock"],
                ["Execution Pattern", "Single request -> single text reply", "Multi-step reasoning loop until task completes"],
                ["Memory", "None unless manually re-sent", "LangGraph InMemorySaver keyed by thread_id"],
                ["Output Format", "Unstructured free-form prose", "Validated Pydantic Answer(answer, conversation)"],
                ["Action Capability", "Advisory text only", "Executes lookup, calculation, and simulated ticket tools"],
                ["How to Evaluate", "Simple text similarity / accuracy", "7 metrics: trace plan, efficiency, tools, args &amp; answer"],
            ],
            [0.20, 0.35, 0.45],
            styles,
            header_color=TEAL_600,
        )
    )

    story.extend(agent_loop_diagram(styles))

    # 1.3
    story.extend(section_header("1.3", "EXECUTION CYCLE", "Step-by-Step Walkthrough of One Agent Turn", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "When a trainee sends the message <i>'I am user131. Please refund only my mouse.'</i>, the agent does not guess the answer. "
            "Walk learners through the four concrete steps happening behind the scenes inside LangGraph and LangChain:",
            styles["body"],
        )
    )
    story.append(
        step_card(
            "STEP 1",
            "User Message & Memory Thread Loading",
            "Client / Web UI",
            "The client wraps the user text in a HumanMessage and passes a unique thread_id inside config.",
            [
                "InMemorySaver checks whether prior messages exist for that thread_id.",
                "If this is a follow-up turn (e.g., supplying a missing username), prior turns are automatically replayed into context.",
                "Evaluation runners generate a fresh uuid4() thread_id for every test case so goldens never leak context into each other.",
            ],
            "Always demonstrate thread_id isolation in class—reusing one thread_id across unrelated test cases causes cross-test contamination!",
            styles,
            accent=BLUE_600,
        )
    )
    story.append(
        step_card(
            "STEP 2",
            "Policy Reasoning & Iterative Tool Calling",
            "LLM + Tools",
            "The language model reads agent_system_prompt alongside JSON schemas generated from the 4 @tool functions.",
            [
                "Call 1: Invokes get_user_purchase_history(user='user131') to discover desk_lamp ($28, 2026-10-4) and mouse ($20, 2026-10-4).",
                "Call 2: Invokes get_today_date() to obtain the current date (e.g., 2026-12-17) for the 30-day eligibility check.",
                "Conditional Call 3: Only if eligible, calls calculate_right_refund(...) and issue_refund_ticket(...); if expired (&gt;30 days), skips ticket issuance.",
            ],
            "Notice how the model may still call calculate_right_refund before refusing, or skip it directly—DeepEval StepEfficiencyMetric scores whether extra steps were wasteful.",
            styles,
            accent=INDIGO_600,
        )
    )
    story.append(
        step_card(
            "STEP 3",
            "Structured Output Validation & Trace Capture",
            "Pydantic + DeepEval",
            "Once the LLM has gathered sufficient tool evidence, it produces the final structured response.",
            [
                "LangChain maps the final output into the Pydantic Answer(answer: str, conversation: bool) model.",
                "If the decision is final (refund approved or denied), conversation becomes False; if waiting for a username, True.",
                "Every HumanMessage, AIMessage (with tool_calls), and ToolMessage stays in response['messages'] for DeepEval inspection.",
            ],
            None,
            styles,
            accent=PURPLE_700,
        )
    )

    # 1.4
    story.extend(section_header("1.4", "DOMAIN & REPOSITORY MAP", "Why Refund Support & Complete Project Map", styles, tag_color=EMERALD_600))
    story.append(
        Paragraph(
            "Why does this project teach AI evaluation using a <b>customer refund support agent</b> instead of a generic trivia bot? "
            "Because refund support packs high-value, unambiguous business rules into a small footprint: customer identity lookup, "
            "date-window validation (30 days, non-future), partial-item filtering (refund only what was asked), non-existent item rejection, "
            "and quote-only inquiries without issuing tickets. Trainees immediately recognize why getting the final dollar amount wrong "
            "or issuing an unauthorized ticket is unacceptable.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.3 — Complete Repository File Map (NubeEra-ImranAli/LangChain_Agent_Evaluation_System)",
            ["File / Folder", "Category", "Operational Purpose & Key Contents"],
            [
                ["agent/agent.py", "Agent Core", "Builds LangChain refund agent with InMemorySaver, Answer schema &amp; 4 tools."],
                ["agent/tools.py", "Agent Tools", "Defines @tool functions: purchase lookup, today's date, refund calc &amp; ticket."],
                ["agent/data.py", "Sample Data", "In-memory dictionary users_data with 10 sample customers (user123..user132)."],
                ["agent/prompts.py", "Policy Rules", "System prompt enforcing 6 refund eligibility and communication guidelines."],
                ["agent/objects.py", "Schemas", "Pydantic classes Answer(answer, conversation) and PurchaseItem(name)."],
                ["agent/models.py", "LLM Config", "Initializes ChatOpenAI via init_chat_model reading OPENAI_MODEL from .env."],
                ["evaluations/dataset.py", "Eval Data", "Defines 7 DeepEval Golden scenarios with expected outputs and tools."],
                ["evaluations/eval_all.py", "Main Runner", "Two-stage runner evaluating all 7 metrics in a single pass per golden."],
                ["evaluations/*.py", "Single Evals", "Individual scripts for task, step, plan, tool, argument, and answer metrics."],
                ["evaluations/model.py", "Judge Config", "Reads OPENAI_MODEL (default 'auto') for DeepEval LLM-as-a-Judge."],
                ["understanding_metrics/", "Tutorials", "8 minimal multiplication-agent scripts isolating each metric clearly."],
                ["web/server.py &amp; index.html", "Web UI", "aiohttp web app serving Chat, Live SSE Eval Runner, Dataset &amp; Settings."],
                ["training_manual/", "Docs Suite", "Modular Python + ReportLab source files generating this 100+ page manual."],
                ["docs/*.pptx", "Slides", "11-slide executive PowerPoint deck summarizing the complete project."],
                [".env &amp; .env.example", "Config", "Holds OPENAI_API_KEY, OPENAI_BASE_URL, and OPENAI_MODEL cleanly."],
            ],
            [0.27, 0.16, 0.57],
            styles,
            header_color=EMERALD_600,
        )
    )
    story.extend(
        framed_image(
            assets_dir / "agent_tools.jpg",
            "Figure 1.2 — Conceptual view of the Refund Support Agent coordinating database lookup, date validation, calculation, and ticket issuance.",
            styles,
            max_height=2.35 * inch,
        )
    )

    # 1.5 Trainer Facilitation & Persona Guide
    story.extend(section_header("1.5", "TRAINER PLAYBOOK", "Classroom Facilitation, Audience Adaptation & Live Demos", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Trainers often deliver this material to mixed groups consisting of software engineers, QA testers, product managers, "
            "and IT operations leads. Use the facilitation matrix below to adapt explanations and live demonstrations for each persona "
            "without losing classroom momentum.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.4 — Audience-Specific Teaching Angles for Trainers",
            ["Learner Role", "What Resonates Most", "Best Live Demo to Show First"],
            [
                ["Python / AI Developers", "Tool schemas, InMemorySaver threads, Pydantic Answer, CallbackHandler spans.", "Open agent/agent.py + trace response['messages'] live."],
                ["QA / Test Engineers", "Golden vs. LLMTestCase, ToolCallParams.INPUT_PARAMETERS, GEval thresholds.", "Run understanding_metrics/tool_correctness.py &amp; break an arg."],
                ["Product / Support Leads", "Policy compliance, 30-day rule, partial refunds, invalid user safety.", "Demo user126 mixed cart &amp; user999 in the Web UI Chat tab."],
                ["DevOps / Cloud Admins", "uv locked envs, .env secret masking, systemd service, SSH tunneling.", "Show systemctl status, journalctl logs, and API Settings reload."],
            ],
            [0.22, 0.40, 0.38],
            styles,
            header_color=PURPLE_700,
        )
    )

    # 1.6 Foundational Glossary
    story.extend(section_header("1.6", "VOCABULARY", "Foundational Glossary of AI Agent & Evaluation Terms", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Review these 14 core terms during the first hour of Day 1 so every learner shares precise vocabulary throughout "
            "all remaining modules and lab exercises.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.5 — Essential 14-Term Vocabulary for Trainees",
            ["Term", "Plain-English Definition", "Where Seen in Repo"],
            [
                ["ReAct Loop", "Reason -> Act -> Observe cycle where an LLM invokes tools repeatedly until ready.", "agent/agent.py"],
                ["@tool Decorator", "Turns a Python function + docstring into a JSON schema callable by an LLM.", "agent/tools.py"],
                ["Structured Output", "Forces the LLM response into a strict Pydantic model (Answer) instead of free text.", "agent/objects.py"],
                ["Checkpointer", "Persists conversation state across turns using a unique thread_id key.", "InMemorySaver in agent.py"],
                ["Golden", "Pre-defined test input + expected output + expected tools created before a run.", "evaluations/dataset.py"],
                ["LLMTestCase", "Actual observed agent output + actual tools_called packaged for scoring.", "evaluations/eval_all.py"],
                ["Execution Trace", "Full chronological span tree of LLM calls, prompts, and tool results.", "CallbackHandler()"],
                ["LLM-as-a-Judge", "Using a second evaluation LLM to score behavior against rubrics (0.0–1.0).", "evaluations/model.py"],
                ["Threshold", "Minimum score (e.g., 0.80 or 0.90) required for a metric to be marked PASS.", "build_metrics()"],
                ["GEval", "DeepEval customizable judge defined via natural-language evaluation_steps.", "answer_correctness.py"],
                ["CacheConfig", "Controls whether DeepEval reads/writes cached judge scores in .deepeval/.", "eval_all.py"],
                ["SSE Streaming", "Server-Sent Events pushing live line-by-line evaluation logs to browsers.", "web/server.py"],
                ["API Gateway", "Single OpenAI-compatible router (apigw.nubeera.com/v1) managing provider keys.", ".env (OPENAI_BASE_URL)"],
                ["Date Alignment", "Synchronizing test purchase dates with reference date inside get_today_date().", "agent/data.py"],
            ],
            [0.20, 0.56, 0.24],
            styles,
            header_color=INDIGO_600,
        )
    )

    story.append(
        do_avoid_pair(
            "Trainer Mindset: Teaching Agentic Systems Effectively",
            [
                "Start every session by showing real tool inputs and outputs in the Web UI before opening Python files.",
                "Demonstrate a failing test case first (e.g., an expired purchase or partial refund) so learners appreciate why traces matter.",
                "Emphasize that evaluation metrics measure both <b>process</b> (traces) and <b>outcome</b> (answers &amp; tool params).",
            ],
            [
                "Do not introduce all 7 DeepEval metrics on slide one without first building intuition on the 4-tool agent loop.",
                "Never skip the difference between prompt-enforced rules and deterministic code validation.",
                "Avoid running eval_all.py blindly in class without first explaining API call volume and runtime.",
            ],
            styles,
        )
    )

    # 1.7 LangGraph Internals
    story.extend(section_header("1.7", "ARCHITECTURE DEEP DIVE", "How LangGraph Executes LangChain Agents Under the Hood", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Although <code>agent/agent.py</code> calls a single high-level function <code>create_agent(...)</code>, the returned "
            "object is a compiled <b>LangGraph StateGraph</b>. Understanding its internal nodes helps intermediate learners grasp "
            "why tool loops terminate cleanly, how state checkpoints work, and why traces show nested LLM and Tool spans.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.6 — Internal StateGraph Nodes Generated by create_agent()",
            ["Graph Node / Edge", "Responsibility", "Data Read / Written"],
            [
                ["Agent / Model Node", "Invokes ChatOpenAI with bound tool schemas &amp; system prompt.", "Reads messages state; appends AIMessage (with tool_calls or final reply)."],
                ["Conditional Router Edge", "Inspects last AIMessage.tool_calls.", "Routes to Tools Node if tool calls exist; routes to Structured Output / END otherwise."],
                ["ToolNode", "Executes Python @tool functions matching requested names &amp; args.", "Appends ToolMessage(content=..., tool_call_id=...) for every tool call."],
                ["Response Format Step", "Validates final output against Pydantic Answer(answer, conversation).", "Populates response['structured_response'] cleanly."],
                ["InMemorySaver Checkpointer", "Saves state snapshot after each superstep.", "Keyed by config['configurable']['thread_id']."],
            ],
            [0.24, 0.36, 0.40],
            styles,
            header_color=BLUE_600,
        )
    )

    # 1.8 Pre-Class Diagnostic
    story.extend(section_header("1.8", "TRAINER DIAGNOSTIC", "Pre-Class Cohort Readiness Check & Icebreaker", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Before diving into Module 02 setup, spend 10 minutes asking these 5 quick diagnostic questions aloud. "
            "Their answers immediately reveal whether to move briskly through Python basics or spend extra time on schemas and CLI tools.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 1.7 — 5-Minute Pre-Class Readiness Questions for Trainers",
            ["#", "Diagnostic Question for Cohort", "What Trainer Listens For"],
            [
                ["1", "Who has written a Python function with type hints and a docstring?", "Confirms readiness for @tool schemas in Module 04."],
                ["2", "How does an LLM 'call' a Python function—does it execute Python itself?", "Clarify: LLM emits JSON arguments; Python runtime executes the function."],
                ["3", "Have you used virtual environments (venv/conda/uv) before?", "Determines pacing for uv sync --locked in Module 02."],
                ["4", "Why can't assert output == expected_output test an AI agent reliably?", "Introduces semantic equivalence &amp; trace evaluation in Module 05."],
                ["5", "If an agent approves the right refund amount but calls 6 wrong tools first, is it healthy?", "Motivates StepEfficiency &amp; ToolCorrectness metrics."],
            ],
            [0.06, 0.46, 0.48],
            styles,
            header_color=TEAL_600,
        )
    )

    story.extend(
        module_checklist(
            1,
            [
                ("[ ] 1", "Verify trainees can explain the difference between a plain LLM call and a tool-using agent.", "Trainer / All"),
                ("[ ] 2", "Walk through Figure 1.1 and trace how HumanMessage -> ToolMessage -> Answer flows.", "Trainer"),
                ("[ ] 3", "Explain the two learning tracks: understanding_metrics/ (basics) vs. evaluations/ (refund agent).", "Trainer / All"),
                ("[ ] 4", "Review the 14 glossary terms in Table 1.5 and LangGraph nodes in Table 1.6.", "All Learners"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
