"""Module 04 (Intermediate): Tool Engineering, Data Dictionary & Policy Hardening."""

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
            chapter_num=4,
            kicker="TOOLS & DOMAIN DATA",
            audience="Developers & QA Engineers (Intermediate)",
            title="Tool Engineering, Customer Data Dictionary & Policy Rules",
            subtitle=(
                "Understand how Python @tool docstrings and type annotations shape LLM tool calling, examine all 4 tools "
                "and 19 purchase records, inspect generated JSON tool schemas, and learn deterministic Python hardening."
            ),
            intro_text=(
                "In LangChain, an LLM never reads the body of your Python function—it sees only the <b>function name</b>, "
                "<b>Pydantic/type signature</b>, and <b>docstring</b> converted into an OpenAI JSON tool schema. "
                "Weak docstrings lead directly to failed <b>Tool Correctness</b> and <b>Argument Correctness</b> scores. "
                "This module analyzes every line of <b>agent/tools.py</b> and <b>agent/data.py</b>, shows the exact JSON schema "
                "sent to the model, and teaches trainees how to enforce deterministic backend checks."
            ),
            outcomes=[
                "Explain how @tool converts Python type hints (e.g., list[PurchaseItem]) and docstrings into JSON schemas.",
                "Inspect the inputs, outputs, and logging behavior of all 4 tools in agent/tools.py.",
                "Look up every customer (user123–user132) and all 19 item prices &amp; dates in agent/data.py.",
                "Recognize why prompt-only policy checks can fail and write deterministic Python guardrails.",
                "Read LangChain HumanMessage, AIMessage, and ToolMessage trajectories emitted during tool calls.",
            ],
            styles=styles,
            theme_name="indigo",
        )
    )

    # 4.1
    story.extend(section_header("4.1", "TOOL DESIGN", "Inside agent/tools.py: All 4 Tools Explained", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Every tool in <code>agent/tools.py</code> is decorated with <code>@tool</code> from <code>langchain.tools</code> "
            "and logs each invocation via Python's <code>logging.info(...)</code>. That logging is invaluable in the classroom: "
            "when running evaluations or Web UI queries, trainees can watch the exact sequence of tool executions in real time.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "agent/tools.py",
            '''from langchain.tools import tool
from data import users_data
from dotenv import load_dotenv
import logging
from objects import PurchaseItem
from datetime import date

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s ")

@tool
def get_user_purchase_history(user: str) -> dict:
    """this tool takes the user username and return a dict of the user purchase history if
    the user exists"""
    logging.info(f"using get_user_purchase_history tool on user: {user}")
    if users_data.get(user):
        return users_data[user]
    return {"status": "there was no username found"}

@tool
def calculate_right_refund(user: str, items: list[PurchaseItem]) -> str:
    """this tool takes a list of the items to be returned and the username and
    will return how much the refund is worth"""
    logging.info(f"using calculate_right_refund tool to get user's: {user} refund")
    if users_data.get(user):
        total_refund = 0
        for item in items:
            if users_data[user].get(item.name):
                total_refund += users_data[user][item.name]["price"]
        return f"the value of the refund is: {total_refund}"
    return {"status": "there was no username found"}

@tool
def issue_refund_ticket(user: str, refund_amount: int) -> str:
    """this tool will send a ticket to the right team to return the refund"""
    logging.info(f"using issue_refund_ticket for user: {user}")
    return f"a refund ticket has been issued successfully with the amount of {refund_amount}"

@tool
def get_today_date() -> str:
    """Return today's date in YYYY-MM-DD format
    This tool takes no arguments
    only use if a user exist and an item is present for refund"""
    logging.info("using the date tool")
    return date.today().isoformat()''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 4.1 — Tool Contract & Return Specification",
            ["Tool Name", "Arguments", "Return Type & Sample Value", "Critical Teaching Note"],
            [
                [
                    "get_user_purchase_history",
                    "user: str",
                    "dict of items or {'status': 'there was no username found'}",
                    "Must be called first; identifies whether customer exists.",
                ],
                [
                    "get_today_date",
                    "(none)",
                    "str ISO date, e.g., '2026-12-17'",
                    "Docstring guides LLM: use only when user &amp; item exist.",
                ],
                [
                    "calculate_right_refund",
                    "user: str, items: list[PurchaseItem]",
                    "str: 'the value of the refund is: 30'",
                    "Silently skips unowned items; returns 0 if none match.",
                ],
                [
                    "issue_refund_ticket",
                    "user: str, refund_amount: int",
                    "str confirmation message with amount",
                    "Does NOT validate 30-day rule in code—relies on prompt!",
                ],
            ],
            [0.24, 0.22, 0.27, 0.27],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 4.2 JSON Schema Exposed to LLM
    story.extend(section_header("4.2", "UNDER THE HOOD", "JSON Tool Schema Seen by the Language Model", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "When <code>create_agent(...)</code> sends a request to <code>/v1/chat/completions</code>, LangChain converts "
            "<code>calculate_right_refund(user: str, items: list[PurchaseItem])</code> into the JSON Schema below. "
            "Showing this schema helps beginners immediately grasp why <code>PurchaseItem(name=...)</code> causes the model "
            "to output <code>{\"items\": [{\"name\": \"book\"}]}</code> instead of a plain list of strings.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Generated OpenAI Tool Schema for calculate_right_refund",
            '''{
  "type": "function",
  "function": {
    "name": "calculate_right_refund",
    "description": "this tool takes a list of the items to be returned and the username and will return how much the refund is worth",
    "parameters": {
      "type": "object",
      "properties": {
        "user": { "type": "string" },
        "items": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "name": { "type": "string", "description": "name of the item puchased" }
            },
            "required": ["name"]
          }
        }
      },
      "required": ["user", "items"]
    }
  }
}''',
            styles,
        )
    )

    # 4.3 Complete 19-Purchase Data Dictionary
    story.extend(section_header("4.3", "DATA DICTIONARY", "Complete Item-by-Item Purchase Catalog (agent/data.py)", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "The file <code>agent/data.py</code> holds 10 synthetic customers (<code>user123</code> through <code>user132</code>) "
            "and 19 purchase records. Table 4.2 lists every customer summary, while Table 4.3 breaks down every single item's "
            "exact age against the October 15 reference date vs. the December 17 live system clock.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 4.2 — Customer Summary (agent/data.py)",
            ["Customer ID", "Purchased Items, Prices & Dates", "Key Teaching & Test Scenarios"],
            [
                ["user123", "book: $23 (2026-10-5) | pen: $7 (2026-10-3)", "Used in Golden #1 ($30), #2 ($23), and #3 (list only)."],
                ["user124", "notebook: $12 (2026-10-6)", "Single eligible item (vs. Oct 2026 reference)."],
                ["user125", "pencil: $3 (2026-10-14) | ruler: $5 (2026-9-24)", "Multi-item Oct/Sep purchase pair."],
                ["user126", "backpack: $45 (2026-10-2) | water_bottle: $18 (2026-7-25) | lunch_box: $14 (2026-10-10)", "Mixed-eligibility benchmark (Goldens #5, #6, #7)."],
                ["user127", "eraser: $2 (2026-10-10)", "Low-dollar refund test ($2)."],
                ["user128", "stapler: $11 (2026-10-10) | highlighter: $4 (2026-10-10)", "Same-date multi-item test ($15 total)."],
                ["user129", "calculator: $29 (2026-9-24) | folder: $6 (2026-10-25) | usb_drive: $16 (2026-7-27)", "Contains future date (2026-10-25 vs Oct 15) + expired Jul item."],
                ["user130", "headphones: $35 (2026-10-10)", "Single-item headphones scenario from README."],
                ["user131", "desk_lamp: $28 (2026-10-4) | mouse: $20 (2026-10-4)", "Partial refund test: refund only mouse ($20), not lamp."],
                ["user132", "sketchbook: $17 (2026-10-14) | paintbrush: $9 (2026-10-15) | canvas: $25 (2026-7-30)", "Contains Oct 15 same-day purchase + Jul 30 expired canvas."],
            ],
            [0.14, 0.48, 0.38],
            styles,
            header_color=TEAL_600,
        )
    )

    story.extend(
        styled_table(
            "Table 4.3 — Item-by-Item Age & Policy Status (Oct 15 Ref vs. Dec 17 Live Clock)",
            ["Customer", "Item", "Price", "Purchase Date", "Age on Oct 15", "Age on Dec 17"],
            [
                ["user123", "book", "$23", "2026-10-05", "10d (Eligible)", "73d (Expired)"],
                ["user123", "pen", "$7", "2026-10-03", "12d (Eligible)", "75d (Expired)"],
                ["user124", "notebook", "$12", "2026-10-06", "9d (Eligible)", "72d (Expired)"],
                ["user125", "pencil", "$3", "2026-10-14", "1d (Eligible)", "64d (Expired)"],
                ["user125", "ruler", "$5", "2026-09-24", "21d (Eligible)", "84d (Expired)"],
                ["user126", "backpack", "$45", "2026-10-02", "13d (Eligible)", "76d (Expired)"],
                ["user126", "water_bottle", "$18", "2026-07-25", "82d (Expired)", "145d (Expired)"],
                ["user126", "lunch_box", "$14", "2026-10-10", "5d (Eligible)", "68d (Expired)"],
                ["user127", "eraser", "$2", "2026-10-10", "5d (Eligible)", "68d (Expired)"],
                ["user128", "stapler", "$11", "2026-10-10", "5d (Eligible)", "68d (Expired)"],
                ["user128", "highlighter", "$4", "2026-10-10", "5d (Eligible)", "68d (Expired)"],
                ["user129", "calculator", "$29", "2026-09-24", "21d (Eligible)", "84d (Expired)"],
                ["user129", "folder", "$6", "2026-10-25", "-10d (Future!)", "53d (Expired)"],
                ["user129", "usb_drive", "$16", "2026-07-27", "80d (Expired)", "143d (Expired)"],
                ["user130", "headphones", "$35", "2026-10-10", "5d (Eligible)", "68d (Expired)"],
                ["user131", "desk_lamp", "$28", "2026-10-04", "11d (Eligible)", "74d (Expired)"],
                ["user131", "mouse", "$20", "2026-10-04", "11d (Eligible)", "74d (Expired)"],
                ["user132", "sketchbook", "$17", "2026-10-14", "1d (Eligible)", "64d (Expired)"],
                ["user132", "paintbrush", "$9", "2026-10-15", "0d (Eligible)", "63d (Expired)"],
                ["user132", "canvas", "$25", "2026-07-30", "77d (Expired)", "140d (Expired)"],
            ],
            [0.14, 0.17, 0.09, 0.18, 0.21, 0.21],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 4.4 Engineering Critique & Production Hardening
    story.extend(section_header("4.4", "PRODUCTION HARDENING", "Enforcing Policy Rules in Python Code (Not Just Prompts)", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "An essential architectural lesson for intermediate and advanced trainees is recognizing the boundary between "
            "<b>prompt instructions</b> and <b>deterministic backend enforcement</b>. Look at <code>issue_refund_ticket</code> in "
            "<code>agent/tools.py</code>: it blindly returns a confirmation string for any <code>refund_amount</code> passed by the LLM! "
            "In an educational lab, this is intentional—it allows DeepEval to catch when a weaker model breaks policy. In real banking "
            "or e-commerce production, however, policy invariants must be enforced in Python code as well.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Hardened Production Pattern (Teaching Example — Not Applied to Eval Lab)",
            '''from datetime import date, datetime

@tool
def issue_verified_refund_ticket(user: str, items: list[PurchaseItem]) -> str:
    """Validate ownership, 30-day eligibility, and compute total before issuing ticket."""
    history = users_data.get(user)
    if not history:
        return "ERROR: Unknown customer username."

    today = date.today()
    eligible_total = 0
    for item in items:
        record = history.get(item.name)
        if not record:
            return f"ERROR: Item '{item.name}' not found in purchase history."
        purchased = datetime.strptime(record["date"], "%Y-%m-%d").date()
        age_days = (today - purchased).days
        if age_days < 0 or age_days > 30:
            return f"DENIED: Item '{item.name}' is {age_days} days old (outside 0..30 day window)."
        eligible_total += record["price"]

    if eligible_total <= 0:
        return "ERROR: Refund amount must be positive."
    return f"Verified refund ticket issued for {user}: ${eligible_total}."''',
            styles,
        )
    )

    # 4.5 Trace Inspection
    story.extend(section_header("4.5", "TRACE INSPECTION", "Reading LangChain Message Trajectories", styles, tag_color=BLUE_600))
    story.append(
        step_card(
            "ANATOMY",
            "Four Message Types in Every Refund Agent Run",
            "Trace Inspection",
            "Understanding response['messages'] unlocks how DeepEval ArgumentCorrectness and ToolCorrectness work.",
            [
                "1. HumanMessage: User input text (e.g., 'I am user123, I would like a refund for the book').",
                "2. AIMessage (tool_calls=[...]): Model reasoning request specifying tool name + JSON args.",
                "3. ToolMessage (tool_call_id=...): Python return value serialized back into the LLM context.",
                "4. Final AIMessage / structured_response: Validated Answer(answer=..., conversation=...) object.",
            ],
            "Notice how web/server.py slices messages from the last HumanMessage onward so multi-turn chats show only current-turn tool calls!",
            styles,
            accent=BLUE_600,
        )
    )

    story.append(
        do_avoid_pair(
            "Writing Reliable @tool Functions for LangChain Agents",
            [
                "Write crisp docstrings stating exact input expectations and when the tool should or should not be called.",
                "Use Pydantic schemas (like PurchaseItem) inside list arguments so the LLM emits structured keys reliably.",
                "Return informative error dictionaries or messages rather than raising unhandled exceptions on missing users.",
            ],
            [
                "Never leave vague docstrings like 'helper function'—the LLM relies directly on docstrings to choose tools.",
                "Avoid returning inconsistent types (e.g., str on success vs dict on error in calculate_right_refund) without documenting it.",
                "Do not call external payment APIs directly from unverified tools without backend date &amp; ownership assertions.",
            ],
            styles,
        )
    )

    # 4.6 Scaling Beyond In-Memory Data
    story.extend(section_header("4.6", "SCALING DATA", "Replacing users_data with SQLite for Persistent Training Labs", styles, tag_color=EMERALD_600))
    story.append(
        Paragraph(
            "While <code>agent/data.py</code> keeps setup effortless with an in-memory dictionary, advanced cohorts often ask "
            "how to connect the exact same <code>@tool</code> functions to a real database without modifying the LangChain agent or "
            "DeepEval evaluations. Notice how cleanly SQLite replaces <code>users_data.get(user)</code>:",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Drop-In SQLite Adapter Pattern for get_user_purchase_history",
            '''import sqlite3

def fetch_customer_purchases(user: str, db_path: str = "refunds.db") -> dict:
    """Query persistent SQLite orders table while keeping tool signature identical."""
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT item_name, price, purchase_date FROM purchases WHERE username = ?",
            (user,),
        ).fetchall()
    if not rows:
        return {"status": "there was no username found"}
    return {item: {"price": price, "date": pdate} for item, price, pdate in rows}''',
            styles,
        )
    )

    # 4.7 Edge-Case Inputs
    story.extend(section_header("4.7", "EDGE CASES", "How Each Tool Handles Invalid or Adversarial Inputs", styles, tag_color=BLUE_600))
    story.extend(
        styled_table(
            "Table 4.4 — Edge-Case Behavior Across All 4 Tools in agent/tools.py",
            ["Edge Case Input", "Tool Behavior Today", "Recommended Hardening"],
            [
                ["Unknown username ('user999')", "Returns {'status': 'there was no username found'}.", "Already safe; prompt Rule 6 stops further tool calls."],
                ["Empty items=[] to calculate_right_refund", "Loops zero times; returns 'the value of the refund is: 0'.", "Return explicit validation warning if items list is empty."],
                ["Duplicate item [{'name':'book'}, {'name':'book'}]", "Adds $23 twice ($46) without deduplicating!", "Deduplicate item names by set() before summing prices."],
                ["Negative refund_amount (-50) to issue_refund_ticket", "Issues simulated ticket for -50 without error!", "Assert refund_amount &gt; 0 inside issue_refund_ticket."],
            ],
            [0.32, 0.34, 0.34],
            styles,
            header_color=BLUE_600,
        )
    )

    story.extend(
        module_checklist(
            4,
            [
                ("[ ] 1", "Verify trainees can explain how @tool docstrings become JSON schemas for the LLM.", "Trainer / All"),
                ("[ ] 2", "Trace all 4 tools in agent/tools.py and predict what calculate_right_refund returns on unknown items.", "All Learners"),
                ("[ ] 3", "Inspect Table 4.3 and identify which items are expired or future-dated vs. Oct 15.", "All Learners"),
                ("[ ] 4", "Compare prompt-only rules vs. the hardened Python validation snippet in Section 4.4.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
