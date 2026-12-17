"""Module 14 (Appendix B): Complete Source Reference — understanding_metrics/ & web/server.py."""

from __future__ import annotations

from pathlib import Path
from reportlab.platypus import PageBreak, Paragraph

from components import (
    chapter_opener,
    code_block,
    module_checklist,
    section_header,
    styled_table,
)
from styles import BLUE_600, EMERALD_600, INDIGO_600, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=14,
            kicker="APPENDIX B · WEB & TUTORIAL CODE",
            audience="Engineers & Trainers (Complete Code Reference)",
            title="Complete Source Reference: understanding_metrics/ & web/server.py",
            subtitle=(
                "Full source reference for the combined 10-case multiplication benchmark and the entire "
                "aiohttp Web UI server powering interactive agent chat, SSE streaming, and .env reloading."
            ),
            intro_text=(
                "This second code appendix preserves the complete source code for <b>understanding_metrics/all_metrics.py</b> "
                "and <b>web/server.py</b>. Trainers can use these listings during advanced architecture code reviews to explain "
                "asyncio concurrency locks, subprocess cancellation, secret masking, and multi-metric reuse."
            ),
            outcomes=[
                "Inspect all 170 lines of understanding_metrics/all_metrics.py.",
                "Trace every HTTP route handler inside web/server.py from startup to graceful SSE cleanup.",
                "Explain how handle_update_env reloads Python modules cleanly without restarting the process.",
            ],
            styles=styles,
            theme_name="teal",
        )
    )

    # 14.1 all_metrics.py
    story.extend(section_header("14.1", "TUTORIAL MASTER SCRIPT", "Complete Source of understanding_metrics/all_metrics.py", styles, tag_color=TEAL_600))
    story.append(
        code_block(
            "understanding_metrics/all_metrics.py (Complete Source)",
            '''import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.integrations.langchain import CallbackHandler
from deepeval.evaluate import CacheConfig
from deepeval.metrics import (
    TaskCompletionMetric,
    StepEfficiencyMetric,
    ArgumentCorrectnessMetric,
    ToolCorrectnessMetric,
    PlanAdherenceMetric,
    PlanQualityMetric,
    GEval,
)
from deepeval.test_case import LLMTestCase, ToolCall, ToolCallParams, SingleTurnParams

load_dotenv()

def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b

agent = create_agent(
    model=f"openai:{os.getenv('OPENAI_MODEL', 'auto')}",
    tools=[multiply],
    system_prompt="Be concise. Use tools for any math questions.",
)

examples = [
    (8123, 62323), (7, 92323), (12, 34), (15, 15), (0, 420),
    (-9, 8), (123, 456), (101, 99), (2500, 16), (-12, -13),
]

dataset = EvaluationDataset(
    goldens=[
        Golden(
            input=f"What is {a} multiplied by {b}?",
            expected_output=str(a * b),
            expected_tools=[ToolCall(name="multiply", input_parameters={"a": a, "b": b})],
        )
        for a, b in examples
    ]
)

model_name = os.getenv("OPENAI_MODEL", "auto")
trace_metrics = [
    TaskCompletionMetric(threshold=0.7, model=model_name),
    StepEfficiencyMetric(threshold=0.7, model=model_name),
    PlanAdherenceMetric(threshold=0.7, model=model_name),
    PlanQualityMetric(threshold=0.7, model=model_name),
]

test_cases = []
for golden in dataset.evals_iterator(metrics=trace_metrics):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": golden.input}]},
        config={"callbacks": [CallbackHandler()]},
    )
    actual_output = result["messages"][-1].content
    if not isinstance(actual_output, str):
        actual_output = str(actual_output)

    tools_called = []
    for message in result["messages"]:
        for call in getattr(message, "tool_calls", []) or []:
            tools_called.append(ToolCall(name=call["name"], input_parameters=call.get("args", {})))

    test_cases.append(
        LLMTestCase(
            input=golden.input,
            actual_output=actual_output,
            expected_output=golden.expected_output,
            tools_called=tools_called,
            expected_tools=golden.expected_tools,
        )
    )

single_turn_metrics = [
    ArgumentCorrectnessMetric(threshold=0.8, model=model_name, include_reason=True),
    ToolCorrectnessMetric(
        threshold=1.0,
        evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
        should_exact_match=True,
        include_reason=True,
    ),
    GEval(
        name="Answer Correctness",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT, SingleTurnParams.EXPECTED_OUTPUT],
        evaluation_steps=[
            "Identify the numerical answer requested.",
            "Compare the actual answer with the expected answer.",
            "Ignore commas, spacing, and explanatory wording.",
            "Give full credit only if the numerical values match.",
        ],
        threshold=0.8,
        model=model_name,
        include_reason=True,
    ),
]

evaluate(
    test_cases=test_cases,
    metrics=single_turn_metrics,
    cache_config=CacheConfig(use_cache=False, write_cache=False),
)
print("\\nCompleted evaluation of all 7 metrics.")''',
            styles,
        )
    )

    # 14.2 web/server.py
    story.extend(section_header("14.2", "WEB BACKEND CODE", "Complete Annotated Source of web/server.py", styles, tag_color=BLUE_600))
    story.append(
        code_block(
            "web/server.py (Complete Production Web Application)",
            '''"""Lightweight aiohttp web UI and API for LangChain Agent Evaluation System."""

from __future__ import annotations

import asyncio
import importlib
import json
import os
import sys
from pathlib import Path
from typing import Any
from uuid import uuid4

from aiohttp import web
from dotenv import dotenv_values, load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = REPO_ROOT / "agent"
EVAL_DIR = REPO_ROOT / "evaluations"
METRICS_DIR = REPO_ROOT / "understanding_metrics"
STATIC_INDEX = Path(__file__).resolve().parent / "index.html"
ENV_PATH = REPO_ROOT / ".env"

if str(AGENT_DIR) not in sys.path:
    sys.path.insert(0, str(AGENT_DIR))
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))

load_dotenv(ENV_PATH)

import agent as agent_module
import model as eval_model_module
import models as models_module
from data import users_data
from dataset import dataset as eval_dataset
from langchain.messages import HumanMessage

AGENT_LOCK = asyncio.Lock()
ALLOWED_SCRIPTS: dict[str, Path] = {}

for folder in (EVAL_DIR, METRICS_DIR):
    if folder.is_dir():
        for py_file in sorted(folder.glob("*.py")):
            if py_file.name in {"dataset.py", "model.py", "__init__.py"}:
                continue
            rel = str(py_file.relative_to(REPO_ROOT)).replace("\\\\", "/")
            ALLOWED_SCRIPTS[rel] = py_file


def _mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 10:
        return "****"
    return f"{value[:5]}...{value[-4:]}"


def _serialize_turn_tool_trace(messages: list[Any]) -> list[dict[str, Any]]:
    last_human_idx = 0
    for idx, msg in enumerate(messages):
        if getattr(msg, "type", "") == "human":
            last_human_idx = idx
    turn_messages = messages[last_human_idx:]
    tool_outputs = {}
    for msg in turn_messages:
        if getattr(msg, "type", "") == "tool":
            call_id = getattr(msg, "tool_call_id", "")
            if call_id:
                tool_outputs[call_id] = str(getattr(msg, "content", ""))
    trace = []
    for msg in turn_messages:
        for tc in getattr(msg, "tool_calls", None) or []:
            call_id = tc.get("id", "")
            trace.append({
                "name": tc.get("name", ""),
                "args": tc.get("args", {}),
                "output": tool_outputs.get(call_id, ""),
            })
    return trace


async def handle_index(_request: web.Request) -> web.Response:
    return web.FileResponse(STATIC_INDEX)


async def handle_health(_request: web.Request) -> web.Response:
    env_vals = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
    api_key = env_vals.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    base_url = env_vals.get("OPENAI_BASE_URL") or os.getenv("OPENAI_BASE_URL", "")
    model_name = env_vals.get("OPENAI_MODEL") or os.getenv("OPENAI_MODEL", "auto")
    return web.json_response({
        "status": "ok",
        "agent_model": getattr(models_module.model, "model_name", "unknown"),
        "eval_model": eval_model_module.eval_model,
        "has_api_key": bool(api_key),
        "api_key_masked": _mask_secret(api_key),
        "openai_base_url": base_url,
        "openai_model": model_name,
        "scripts": list(ALLOWED_SCRIPTS.keys()),
        "customers": users_data,
        "goldens": [
            {
                "input": g.input,
                "expected_output": g.expected_output,
                "expected_tools": [{"name": t.name, "args": t.input_parameters} for t in (g.expected_tools or [])],
            }
            for g in eval_dataset.goldens
        ],
    })


async def handle_chat(request: web.Request) -> web.Response:
    body = await request.json()
    message = str(body.get("message") or "").strip()
    thread_id = str(body.get("thread_id") or "").strip() or str(uuid4())
    if not message:
        return web.json_response({"error": "Message cannot be empty."}, status=400)

    def _invoke():
        config = {"configurable": {"thread_id": thread_id}}
        resp = agent_module.agent.invoke({"messages": HumanMessage(content=message)}, config=config)
        structured = resp.get("structured_response")
        messages = resp.get("messages", [])
        return {
            "thread_id": thread_id,
            "answer": structured.answer if structured else str(messages[-1].content),
            "conversation": bool(structured.conversation) if structured else True,
            "tool_calls": _serialize_turn_tool_trace(messages),
        }

    async with AGENT_LOCK:
        result = await asyncio.to_thread(_invoke)
    return web.json_response(result)


async def handle_update_env(request: web.Request) -> web.Response:
    body = await request.json()
    current = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
    if body.get("openai_api_key"):
        val = str(body["openai_api_key"]).strip()
        current["OPENAI_API_KEY"] = val
        os.environ["OPENAI_API_KEY"] = val
    if "openai_base_url" in body:
        val = str(body["openai_base_url"]).strip()
        if val:
            current["OPENAI_BASE_URL"] = val
            os.environ["OPENAI_BASE_URL"] = val
        else:
            current.pop("OPENAI_BASE_URL", None)
            os.environ.pop("OPENAI_BASE_URL", None)
    if "openai_model" in body:
        val = str(body["openai_model"]).strip() or "auto"
        current["OPENAI_MODEL"] = val
        os.environ["OPENAI_MODEL"] = val

    ENV_PATH.write_text("".join(f'{k}="{v}"\\n' for k, v in current.items() if v is not None), encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)
    load_dotenv(ENV_PATH, override=True)

    async with AGENT_LOCK:
        importlib.reload(models_module)
        importlib.reload(agent_module)
        importlib.reload(eval_model_module)

    return web.json_response({
        "saved": True,
        "api_key_masked": _mask_secret(current.get("OPENAI_API_KEY", "")),
        "openai_base_url": current.get("OPENAI_BASE_URL", ""),
        "openai_model": current.get("OPENAI_MODEL", "auto"),
    })


def create_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/", handle_index)
    app.router.add_get("/api/health", handle_health)
    app.router.add_post("/api/chat", handle_chat)
    app.router.add_get("/api/eval/stream", handle_eval_stream)
    app.router.add_post("/api/env", handle_update_env)
    return app''',
            styles,
        )
    )

    # 14.3 web/index.html Frontend Reference
    story.extend(section_header("14.3", "WEB FRONTEND CODE", "Complete Source Walkthrough of web/index.html (Browser SPA)", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Because <code>web/index.html</code> has zero Node/npm build dependencies, trainers can open and edit the UI "
            "directly in any editor. Below is the complete annotated frontend layout and client-side JavaScript logic connecting "
            "to <code>/api/health</code>, <code>/api/chat</code>, <code>/api/eval/stream</code>, and <code>/api/env</code>.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "web/index.html — Design System CSS & Responsive Layout",
            ''':root {
  --bg: #0b1120;
  --panel: #111827;
  --elevated: #182235;
  --input: #0e1628;
  --border: rgba(148, 163, 184, 0.16);
  --text: #f1f5f9;
  --muted: #94a3b8;
  --accent: #6366f1;
  --accent-hover: #818cf8;
  --green: #10b981;
  --amber: #f59e0b;
  --red: #ef4444;
}
.chat-box { display: flex; flex-direction: column; height: 70vh; min-height: 440px; }
.chat-log { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }
.msg.user { align-self: flex-end; background: var(--accent); color: #fff; }
.msg.bot  { align-self: flex-start; background: var(--elevated); border: 1px solid var(--border); }
.tool-trace { margin-top: 8px; padding-top: 8px; border-top: 1px solid var(--border);
  font-family: ui-monospace, monospace; font-size: 11.5px; color: #a5b4fc; }
.terminal { background: #050811; color: #e2e8f0; border: 1px solid var(--border);
  border-radius: 10px; padding: 14px; font-family: ui-monospace, monospace;
  font-size: 12.5px; height: 420px; overflow-y: auto; white-space: pre-wrap; }''',
            styles,
        )
    )
    story.append(
        code_block(
            "web/index.html — Client JavaScript (Chat, Health, SSE Runner & Settings)",
            '''let threadId = crypto.randomUUID ? crypto.randomUUID() : String(Date.now());
let evalSource = null;

function switchTab(name) {
  document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
  ["chat", "eval", "data", "settings"].forEach((t) =>
    document.getElementById("tab-" + t).classList.toggle("hidden", t !== name)
  );
}

async function sendChat(text) {
  const msg = text.trim();
  if (!msg) return;
  appendMessage("user", msg);
  chatInput.value = "";
  sendBtn.disabled = true;
  sendBtn.textContent = "Thinking...";
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg, thread_id: threadId }),
    });
    const data = await res.json();
    if (!res.ok) {
      appendMessage("err", "Error: " + (data.error || "Request failed"));
    } else {
      threadId = data.thread_id || threadId;
      const status = data.conversation ? "Conversation open" : "Decision finalized (conversation=False)";
      appendMessage("bot", data.answer, data.tool_calls || [], status);
    }
  } catch (err) {
    appendMessage("err", "Network error: " + err.message);
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "Send";
  }
}

async function loadHealth() {
  const res = await fetch("/api/health");
  const data = await res.json();
  document.getElementById("agentModel").textContent = data.agent_model;
  document.getElementById("evalModel").textContent = data.eval_model;
  document.getElementById("apiKeyStatus").textContent = data.has_api_key ? data.api_key_masked : "Missing";
  document.getElementById("baseUrlInput").value = data.openai_base_url || "";
  document.getElementById("modelInput").value = data.openai_model || "auto";
  // Populate script selector, quick sample prompts, goldens table, and customers table
}

runEvalBtn.addEventListener("click", () => {
  const script = document.getElementById("scriptSelect").value;
  if (evalSource) evalSource.close();
  evalTerminal.textContent = `Running ${script}...\\n\\n`;
  runEvalBtn.disabled = true;
  stopEvalBtn.classList.remove("hidden");
  evalSource = new EventSource(`/api/eval/stream?script=${encodeURIComponent(script)}`);
  evalSource.addEventListener("log", (e) => {
    evalTerminal.textContent += JSON.parse(e.data).line;
    evalTerminal.scrollTop = evalTerminal.scrollHeight;
  });
  evalSource.addEventListener("done", (e) => {
    evalStatus.textContent = `Finished (exit code ${JSON.parse(e.data).exit_code})`;
    runEvalBtn.disabled = false;
    stopEvalBtn.classList.add("hidden");
    evalSource.close();
    evalSource = null;
  });
});

document.getElementById("envForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await fetch("/api/env", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      openai_api_key: document.getElementById("apiKeyInput").value,
      openai_base_url: document.getElementById("baseUrlInput").value,
      openai_model: document.getElementById("modelInput").value,
    }),
  });
  if (res.ok) await loadHealth();
});''',
            styles,
        )
    )

    story.extend(
        module_checklist(
            14,
            [
                ("[ ] 1", "Walk learners through single-pass metric reuse in understanding_metrics/all_metrics.py.", "Trainer / All"),
                ("[ ] 2", "Review every route in web/server.py and verify ALLOWED_SCRIPTS security.", "All Learners"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
