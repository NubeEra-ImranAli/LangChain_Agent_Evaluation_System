"""Module 03 (Basic -> Intermediate): Building the LangChain Refund Support Agent."""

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
            chapter_num=3,
            kicker="BUILDING THE AGENT",
            audience="Developers & Prompt Engineers (Basic -> Int)",
            title="Building the LangChain Refund Support Agent (agent/)",
            subtitle=(
                "Examine every component that transforms a base language model into a stateful, policy-compliant "
                "Refund Support Agent: model loader, system prompt, Pydantic Answer schema, and InMemorySaver."
            ),
            intro_text=(
                "The <b>agent/</b> directory contains six concise Python modules that together implement a complete, "
                "production-style customer support agent. Rather than hiding complexity behind deep abstractions, each file "
                "handles one responsibility cleanly: <b>models.py</b> configures the LLM, <b>prompts.py</b> defines policy rules, "
                "<b>objects.py</b> enforces structured outputs, <b>data.py</b> holds purchase records, <b>tools.py</b> exposes "
                "actions, and <b>agent.py</b> wires everything together via LangChain's <code>create_agent</code>."
            ),
            outcomes=[
                "Configure LangChain's init_chat_model cleanly for both OpenAI and custom gateways via .env.",
                "Deconstruct all 6 refund policy directives inside agent/prompts.py.",
                "Explain how Pydantic's Answer(answer, conversation) model drives multi-turn termination.",
                "Understand how LangGraph's InMemorySaver maintains conversation history per thread_id.",
                "Trace a complete 3-turn interactive refund dialogue from missing username to final ticket decision.",
            ],
            styles=styles,
            theme_name="emerald",
        )
    )

    # 3.1
    story.extend(section_header("3.1", "MODEL CONFIGURATION", "Configuring the LLM Provider in agent/models.py", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "In LangChain 1.x, <code>init_chat_model()</code> provides a unified factory to instantiate chat models without "
            "hardcoding vendor SDK boilerplate. Originally, the upstream repository set <code>model='gpt-6-luna'</code>. "
            "To support custom OpenAI-compatible gateways like NubeEra (<code>https://apigw.nubeera.com/v1</code>) where "
            "routing uses <code>model='auto'</code>, we explicitly load <code>OPENAI_MODEL</code> from <code>.env</code> "
            "and specify <code>model_provider='openai'</code>.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "agent/models.py",
            '''import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
model = init_chat_model(
    model=os.getenv("OPENAI_MODEL", "auto"),
    model_provider="openai",
)''',
            styles,
        )
    )
    story.append(
        callout_box(
            "WHY model_provider='openai' IS CRITICAL FOR CUSTOM MODEL NAMES",
            (
                "When you pass a well-known name like <code>gpt-4o</code>, LangChain infers the OpenAI provider automatically. "
                "When you pass a gateway alias like <code>auto</code> or a custom open-weight model ID, LangChain cannot guess "
                "the provider from the string alone and raises a ValueError unless <code>model_provider='openai'</code> is supplied. "
                "Under the hood, LangChain creates a <code>ChatOpenAI</code> instance that automatically reads "
                "<code>OPENAI_API_KEY</code> and <code>OPENAI_BASE_URL</code> from environment variables."
            ),
            styles,
            kind="info",
        )
    )

    # 3.2
    story.extend(section_header("3.2", "POLICY PROMPTING", "Dissecting agent/prompts.py Line by Line", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "The system prompt in <code>agent/prompts.py</code> acts as the agent's behavioral contract. "
            "Every rule inside this prompt maps directly to a corresponding evaluation scenario inside "
            "<code>evaluations/dataset.py</code> and <code>TaskCompletionMetric</code>'s rubric.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "agent/prompts.py",
            '''agent_system_prompt="""
you are a specialized agent who is responsible for refunds in customer support.
your task is to investigate first then if eligible give a refund for the customer.
these are the guideliens that MUST be respected:
1- no refund can be issued after 30 days of the purchase and no purchase can be after the current date.
2- you must identify which customer we are working with first then identify the history order of this customer
3- only refund what the customer ask for. for example if the customer purchase 2 items but only want to return one.
only return a refund for the item desired
4- refunds can only be for items that the customer really purchased.
5- once you have all the data needed inform the user about the status of the refund by saying on of those 2 things:
    a- a refund ticket with the amount (included the amount of the refund) was issued and should be arriving soon to your bank account
    b- no refund will be issued because you are not eligible due to (explain to the customer why they are not eligible for refund)
6- if no purchase history was found in data that means that the user is not valid and does not exists do not
tell him about the purchase history but tell him the username was not valid and ask for a valid username

rely on the right tools to get the needed information or perform the right task such as:
1- get_user_purchase_history
2- calculate_right_refund
3- issue_refund_ticket
4- Check_current_date
"""''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 3.1 — Mapping System Prompt Rules to Expected Tools & Evaluation Metrics",
            ["Prompt Rule", "Business Requirement", "Tools Required", "Primary Metrics Checking It"],
            [
                ["Rule 1: 30-Day &amp; Future Check", "Deny refunds &gt;30 days old or dated after today", "get_today_date", "TaskCompletion, ToolCorrectness"],
                ["Rule 2: Identify Customer First", "Verify username &amp; lookup history before acting", "get_user_purchase_history", "PlanQuality, PlanAdherence"],
                ["Rule 3: Requested Items Only", "Calculate &amp; refund only specifically named items", "calculate_right_refund", "ArgumentCorrectness, GEval"],
                ["Rule 4: Purchased Items Only", "Reject refund if item not in customer's history", "get_user_purchase_history", "TaskCompletion, GEval"],
                ["Rule 5: Explicit Outcome", "State ticket amount issued OR exact denial reason", "issue_refund_ticket (if eligible)", "Answer Correctness (GEval)"],
                ["Rule 6: Invalid User Handling", "Do not fabricate history; ask for valid username", "get_user_purchase_history", "TaskCompletion, ArgumentCorrectness"],
            ],
            [0.22, 0.30, 0.24, 0.24],
            styles,
            header_color=TEAL_600,
        )
    )

    story.append(
        callout_box(
            "TRAINER OBSERVATION — SPOTTING PROMPT BUGS IN CLASS",
            (
                "Ask trainees to look closely at the bottom of <code>agent/prompts.py</code>: line 4 lists "
                "<code>Check_current_date</code>, whereas the actual Python tool in <code>agent/tools.py</code> is named "
                "<code>get_today_date</code>! Why does the agent still work? Because LangChain binds the real tool JSON schemas "
                "from <code>tools=[...]</code> separately. However, aligning prompt names with exact tool names reduces LLM confusion "
                "and improves <b>Plan Quality</b> and <b>Plan Adherence</b> scores!"
            ),
            styles,
            kind="trainer",
        )
    )

    # 3.3
    story.extend(section_header("3.3", "STRUCTURED SCHEMAS", "Pydantic Answer & PurchaseItem Models (agent/objects.py)", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "When an AI agent interacts with a frontend web UI or an automated test runner, parsing free-form text to decide "
            "whether the conversation is over is brittle. By passing <code>response_format=Answer</code> to "
            "<code>create_agent(...)</code>, LangChain forces the model to return a validated Pydantic object containing two fields: "
            "<code>answer</code> (user-facing reply) and <code>conversation</code> (boolean continuation signal).",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "agent/objects.py",
            '''from pydantic import BaseModel, Field


class Answer(BaseModel):
    answer: str = Field(description="the answer that is needed for the user question")
    conversation: bool = Field(
        description="This is an indicator to know if the conversation"
        "should still continue or no. if the agent has made the decision about the refund this should be False"
        "if the conversation still need more talk then it's True",
        default=True,
    )


class PurchaseItem(BaseModel):
    name: str = Field(description="name of the item puchased")''',
            styles,
        )
    )

    story.append(
        step_card(
            "CONCEPT",
            "How response_format=Answer Creates a Tool Call in Traces",
            "Important for Eval",
            "When inspecting response['messages'], trainees will notice a synthetic tool call named 'Answer'!",
            [
                "Under the hood, LangChain implements structured output via either provider JSON schema or a synthetic tool named Answer.",
                "In our NubeEra Gateway run (Chapter 10), tools_called contained: get_user_purchase_history, get_today_date, calculate_right_refund, and Answer.",
                "Keep this in mind during ToolCorrectnessMetric labs: if an agent emits Answer as a tool call while expected_tools omits it, exact matching behavior matters!",
            ],
            "Demonstrate this directly in the Web UI Chat tab—the Tool Trace panel renders the Answer structured output tool call visibly.",
            styles,
            accent=PURPLE_700,
        )
    )

    # 3.4
    story.extend(section_header("3.4", "AGENT ASSEMBLY & MEMORY", "Wiring create_agent & InMemorySaver (agent/agent.py)", styles, tag_color=EMERALD_600))
    story.append(
        Paragraph(
            "Let's inspect <code>agent/agent.py</code>. Notice how cleanly all pieces come together: the model, the system prompt, "
            "the 4 Python tools, the <code>Answer</code> response schema, and LangGraph's <code>InMemorySaver</code> checkpointer.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "agent/agent.py",
            '''from models import model
from tools import calculate_right_refund, get_today_date
from tools import issue_refund_ticket, get_user_purchase_history
from dotenv import load_dotenv
from langchain.agents import create_agent
from prompts import agent_system_prompt
from objects import Answer
from langgraph.checkpoint.memory import InMemorySaver
from langchain.messages import HumanMessage
from uuid import uuid4

load_dotenv()

agent = create_agent(
    model=model,
    system_prompt=agent_system_prompt,
    tools=[calculate_right_refund, get_user_purchase_history, issue_refund_ticket, get_today_date],
    response_format=Answer,
    checkpointer=InMemorySaver(),
)

def run_conversation():
    config = {"configurable": {"thread_id": str(uuid4())}}
    text = "I would like to request a refund"
    print(text)
    question = HumanMessage(content=text)
    conversation = True

    while conversation:
        response = agent.invoke({"messages": question}, config=config)
        structured_response = response["structured_response"]
        print(structured_response.answer)
        conversation = structured_response.conversation
        if conversation:
            user_input = input("reply: \\n")
            question = HumanMessage(content=user_input)

    print("the job is done!")''',
            styles,
        )
    )

    # 3.5 Line-by-line annotation table
    story.extend(section_header("3.5", "CODE ANNOTATION", "Line-by-Line Explanation of agent/agent.py", styles, tag_color=INDIGO_600))
    story.extend(
        styled_table(
            "Table 3.2 — Every Key Symbol & Call Inside agent/agent.py",
            ["Line / Symbol", "Component", "What It Does at Runtime"],
            [
                ["load_dotenv()", "python-dotenv", "Loads OPENAI_API_KEY, OPENAI_BASE_URL &amp; OPENAI_MODEL from .env."],
                ["create_agent(...)", "LangChain 1.4.4", "Builds a compiled LangGraph ReAct agent graph binding model + tools + prompt."],
                ["tools=[...]", "Tool Registry", "Converts all 4 @tool functions into OpenAI-compatible JSON schemas."],
                ["response_format=Answer", "Output Schema", "Guarantees response['structured_response'] is a validated Answer instance."],
                ["checkpointer=InMemorySaver()", "LangGraph State", "Stores message history in RAM keyed by configurable.thread_id."],
                ["thread_id: str(uuid4())", "Session Isolation", "Generates a unique conversation ID so tests never bleed into each other."],
                ["agent.invoke(..., config=...)", "Execution Trigger", "Runs the tool loop synchronously and returns final state + messages."],
                ["structured_response.conversation", "Loop Guard", "Keeps interactive while-loop alive until a final decision sets False."],
            ],
            [0.28, 0.20, 0.52],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 3.6 Multi-turn trace walkthrough
    story.extend(section_header("3.6", "MULTI-TURN DEMO", "Tracing a 3-Turn Conversation with InMemorySaver", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Demonstrate the multi-turn state machine live in the Web UI Chat tab. Notice how <code>conversation</code> remains "
            "<code>True</code> while information is incomplete, then flips to <code>False</code> the moment a policy decision is reached:",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 3.3 — Multi-Turn Dialogue State Progression (Single thread_id)",
            ["Turn", "User Sends", "Tools Invoked", "Agent Answer & conversation Flag"],
            [
                ["Turn 1", "'I want a refund please.'", "(None — username missing)", "'Please provide your username so I can check your order history.' (conversation=True)"],
                ["Turn 2", "'I am user999, refund my book.'", "get_user_purchase_history('user999')", "'Username user999 is not valid. Please enter a valid username.' (conversation=True)"],
                ["Turn 3", "'Sorry, I am user123. Refund my pen.'", "get_user_purchase_history, get_today_date, (calc/ticket if <=30d)", "Issues $7 ticket or denies if &gt;30 days old (conversation=False)"],
            ],
            [0.09, 0.25, 0.28, 0.38],
            styles,
            header_color=PURPLE_700,
        )
    )

    story.append(
        do_avoid_pair(
            "Agent Configuration & State Management",
            [
                "Assign a fresh <code>str(uuid4())</code> thread_id per independent customer session or evaluation case.",
                "Access <code>response['structured_response'].answer</code> whenever reading the validated output string.",
                "Keep <code>agent/</code> importable cleanly by adding <code>agent/</code> to <code>sys.path</code> when launching from root.",
            ],
            [
                "Never reuse a static thread_id like <code>'1'</code> across multiple DeepEval test cases—memory from Case 1 corrupts Case 2.",
                "Do not deploy <code>InMemorySaver</code> as-is in multi-worker production servers; replace with SQLite/Postgres checkpointer so state survives restarts.",
                "Never run <code>python agent/agent.py</code> expecting interactive output without uncommenting <code>run_conversation()</code> or using the Web UI.",
            ],
            styles,
        )
    )

    # 3.7 Prompt Evolution
    story.extend(section_header("3.7", "PROMPT EVOLUTION", "Comparing Weak Prompts vs. Policy-Complete System Prompts", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "A common beginner mistake is writing a one-line prompt such as <i>'You are a helpful refund agent.'</i> "
            "Table 3.4 illustrates why explicit numbered policies and exact tool names inside <code>agent/prompts.py</code> "
            "dramatically improve <b>Task Completion</b> and <b>Plan Quality</b>.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 3.4 — Prompt Design Progression: Naive Prompt vs. Production-Ready Policy Prompt",
            ["Policy Dimension", "Naive V1 Prompt (Fails Evals)", "Structured Policy Prompt (agent/prompts.py)"],
            [
                ["Eligibility Window", "Not mentioned -> refunds 80-day old items.", "Rule 1: No refund after 30 days and no future purchase dates."],
                ["Customer Identification", "Guesses or invents order details.", "Rule 2 &amp; 6: Identify customer first; reject invalid users without guessing."],
                ["Partial Cart Requests", "Refunds entire order history automatically.", "Rule 3: Refund ONLY the items specifically requested by customer."],
                ["Unpurchased Items", "Calculates $0 or hallucinates price.", "Rule 4: Refunds valid ONLY for items present in purchase history."],
                ["Response Clarity", "Ambiguous text ('okay, done').", "Rule 5: State exact ticket amount issued OR specific denial reason."],
            ],
            [0.22, 0.36, 0.42],
            styles,
            header_color=BLUE_600,
        )
    )

    # 3.8 Inspecting Checkpointer State
    story.extend(section_header("3.8", "STATE INSPECTION", "Inspecting InMemorySaver Checkpoints Programmatically", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Advanced learners can inspect the exact saved conversation history inside LangGraph's <code>InMemorySaver</code> "
            "at any moment by calling <code>agent.get_state(config)</code>. This confirms why passing a unique "
            "<code>thread_id</code> cleanly isolates every user and every Golden scenario.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Inspecting Live Checkpointer State in Python",
            '''from uuid import uuid4
from agent import agent
from langchain.messages import HumanMessage

cfg = {"configurable": {"thread_id": str(uuid4())}}
resp = agent.invoke({"messages": [HumanMessage(content="I want a refund")]}, config=cfg)

snapshot = agent.get_state(cfg)
print("Saved message count:", len(snapshot.values["messages"]))
print("Structured answer:", snapshot.values.get("structured_response"))
print("Next graph node:", snapshot.next)  # () when turn is complete''',
            styles,
        )
    )

    story.extend(
        module_checklist(
            3,
            [
                ("[ ] 1", "Verify agent/models.py uses OPENAI_MODEL='auto' with model_provider='openai'.", "All Learners"),
                ("[ ] 2", "Map all 6 rules in agent/prompts.py to business behavior and tool usage.", "All Learners"),
                ("[ ] 3", "Explain the two fields of Answer(answer, conversation) in agent/objects.py.", "All Learners"),
                ("[ ] 4", "Demonstrate the 3-turn trajectory (Table 3.3) showing conversation=True -> False.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
