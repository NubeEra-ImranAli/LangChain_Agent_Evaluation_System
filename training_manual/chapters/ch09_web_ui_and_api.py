"""Module 09 (Advanced): Interactive Web Interface & Live SSE Evaluation Streaming."""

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
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, SLATE_900, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=9,
            kicker="WEB INTERFACE & STREAMING",
            audience="Trainers, Analysts & Full-Stack Engineers (Advanced)",
            title="Interactive Web Interface & Live SSE Evaluation Streaming (web/)",
            subtitle=(
                "Replace terminal-only workflows with a zero-extra-dependency aiohttp Web Application "
                "serving Refund Agent Chat, Tool Traces, Live Evaluation Streaming, Dataset Tables, and .env Settings."
            ),
            intro_text=(
                "In classroom workshops and stakeholder demos, asking non-developers to read raw Python tracebacks in SSH "
                "terminals creates unnecessary friction. Because <code>aiohttp==3.14.4</code> is already installed in the locked "
                "environment, <b>web/server.py</b> and <b>web/index.html</b> deliver a complete, responsive browser workspace on "
                "port <code>3000</code> using zero extra disk packages—preserving server storage while keeping the entire "
                "LangChain + DeepEval engine interactive."
            ),
            outcomes=[
                "Navigate all 4 tabs of the Web UI: Refund Agent Chat, DeepEval Evaluations, Dataset &amp; Customers, and API Settings.",
                "Explain how web/server.py safely runs blocking LangChain agent.invoke() calls inside asyncio.to_thread() with AGENT_LOCK.",
                "Trace how _serialize_turn_tool_trace() isolates tool invocations for the latest conversation turn.",
                "Understand how Server-Sent Events (SSE) stream live unbuffered subprocess stdout from all 16 scripts.",
                "Explain the security controls built into ALLOWED_SCRIPTS, API key masking, and hot-reload .env updates.",
            ],
            styles=styles,
            theme_name="cobalt",
        )
    )

    # 9.1
    story.extend(section_header("9.1", "UI WALKTHROUGH", "Four-Tab Web Application Overview", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Figure 9.1 shows the live Web UI rendering an actual Refund Agent conversation. Notice how the top status bar "
            "immediately reports the active <b>Agent Model</b> (<code>auto</code>), <b>Eval Judge</b> (<code>auto</code>), and "
            "<b>masked API key</b> (<code>gw-u_...dcdc</code>), giving trainers instant visual confirmation before running live demos.",
            styles["body"],
        )
    )
    story.extend(
        framed_image(
            assets_dir / "web_ui_preview.png",
            "Figure 9.1 — Interactive Web UI (web/index.html) showing Refund Agent Chat, sample prompts, and per-turn Tool Trace.",
            styles,
            max_height=3.0 * inch,
            bg=SLATE_900,
        )
    )

    story.extend(
        styled_table(
            "Table 9.1 — Web UI Tabs & Underlying HTTP Endpoints",
            ["Web Tab / Feature", "Backend Endpoint", "Operational Behavior"],
            [
                ["Header Pills &amp; Initial Load", "GET /api/health", "Returns models, masked key, base URL, 16 scripts, 7 goldens &amp; 10 customers."],
                ["Refund Agent Chat", "POST /api/chat", "Invokes refund agent by thread_id, returns answer, conversation flag &amp; tools."],
                ["DeepEval Evaluations", "GET /api/eval/stream", "Streams live stdout/stderr over SSE from allowlisted eval scripts."],
                ["Dataset &amp; Customers", "GET /api/health", "Renders golden expectations &amp; agent/data.py purchase dates in clean tables."],
                ["API Settings", "POST /api/env", "Updates .env (chmod 600) and reloads models, agent &amp; eval_model in memory."],
            ],
            [0.24, 0.24, 0.52],
            styles,
            header_color=BLUE_600,
        )
    )

    # 9.2
    story.extend(section_header("9.2", "BACKEND ARCHITECTURE", "Concurrency, Thread Isolation & Tool Tracing in web/server.py", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Integrating a synchronous LangChain agent (<code>agent.invoke</code>) inside an asynchronous <code>aiohttp</code> web "
            "server requires two engineering safeguards: (1) offloading blocking LLM HTTP requests to a worker thread via "
            "<code>asyncio.to_thread(_invoke)</code> so the event loop stays responsive for health checks and SSE streams; and "
            "(2) guarding shared <code>InMemorySaver</code> state with an <code>asyncio.Lock()</code> (<code>AGENT_LOCK</code>).",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "web/server.py — Per-Turn Tool Trace Extraction & Async Lock",
            '''def _serialize_turn_tool_trace(messages: list[Any]) -> list[dict[str, Any]]:
    """Extract tool invocations and results from the most recent conversation turn."""
    last_human_idx = 0
    for idx, msg in enumerate(messages):
        if getattr(msg, "type", "") == "human":
            last_human_idx = idx
    turn_messages = messages[last_human_idx:]

    tool_outputs: dict[str, str] = {}
    for msg in turn_messages:
        if getattr(msg, "type", "") == "tool":
            call_id = getattr(msg, "tool_call_id", "")
            if call_id:
                tool_outputs[call_id] = str(getattr(msg, "content", ""))

    trace: list[dict[str, Any]] = []
    for msg in turn_messages:
        for tc in getattr(msg, "tool_calls", None) or []:
            call_id = tc.get("id", "")
            trace.append({
                "name": tc.get("name", ""),
                "args": tc.get("args", {}),
                "output": tool_outputs.get(call_id, ""),
            })
    return trace''',
            styles,
        )
    )

    # 9.3 API Reference
    story.extend(section_header("9.3", "HTTP API REFERENCE", "Complete Request & Response Schemas for web/server.py", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Developers building custom frontends, Slack bots, or CI scripts on top of <code>web/server.py</code> can call its "
            "clean JSON and SSE endpoints directly.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "HTTP API Reference — POST /api/chat & POST /api/env",
            '''# POST /api/chat Request
{
  "message": "I am user131. Please refund only my mouse.",
  "thread_id": "a1c75700-2b51-490d-b2df-dd2ff8ccb858"
}

# POST /api/chat Response (HTTP 200)
{
  "thread_id": "a1c75700-2b51-490d-b2df-dd2ff8ccb858",
  "answer": "no refund will be issued because you are not eligible due to ...",
  "conversation": false,
  "tool_calls": [
    { "name": "get_user_purchase_history", "args": {"user": "user131"}, "output": "{...}" },
    { "name": "get_today_date", "args": {"user": "user131"}, "output": "2026-12-17" }
  ]
}

# POST /api/env Request (Hot-Reload Settings)
{
  "openai_api_key": "gw-u_...",
  "openai_base_url": "https://apigw.nubeera.com/v1",
  "openai_model": "auto"
}''',
            styles,
        )
    )

    # 9.4
    story.extend(section_header("9.4", "SSE STREAMING & SECURITY", "Live Evaluation Subprocess Streaming & Allowlist Security", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Because DeepEval benchmarks take 30–120+ seconds to complete, a normal blocking HTTP GET/POST would time out or look "
            "frozen. Instead, <code>handle_eval_stream</code> spawns Python unbuffered (<code>python -u</code>) via "
            "<code>asyncio.create_subprocess_exec</code> and pushes every line immediately to the browser's <code>EventSource</code> "
            "using Server-Sent Events (<code>event: start</code>, <code>event: log</code>, <code>event: done</code>).",
            styles["body"],
        )
    )
    story.append(
        step_card(
            "SECURITY",
            "Built-in Safeguards in web/server.py",
            "Security Controls",
            "Exposing an evaluation runner on a server IP requires strict input and secret safeguards:",
            [
                "Strict Script Allowlist (ALLOWED_SCRIPTS): Only .py files explicitly discovered inside evaluations/ and understanding_metrics/ (excluding dataset.py and model.py) can execute. Arbitrary path traversal or shell commands are rejected with HTTP 400.",
                "Subprocess Cancellation Cleanup: Clicking Stop in the Web UI closes EventSource, triggering CancelledError -> proc.terminate() / proc.kill() so zombie Python evaluations never linger.",
                "API Key Masking: _mask_secret() exposes only prefix/suffix (e.g., gw-u_...dcdc) on GET /api/health—raw tokens never travel to browser JavaScript.",
                "Atomic Hot Reload: POST /api/env writes .env with chmod 600 and runs importlib.reload() on models, agent, and evaluations/model.",
            ],
            "If you host this server on a public IP in class, combine it with GCP source-IP restrictions or an SSH tunnel so unauthorized visitors cannot consume API gateway credits.",
            styles,
            accent=TEAL_600,
        )
    )

    story.append(
        code_block(
            "web/server.py — SSE Streaming Subprocess Handler",
            '''script_path = ALLOWED_SCRIPTS.get(script_rel)
if not script_path:
    return web.json_response({"error": f"Unknown script '{script_rel}'."}, status=400)

env["PYTHONUNBUFFERED"] = "1"
env["PYTHONPATH"] = f"{AGENT_DIR}:{EVAL_DIR}:{env.get('PYTHONPATH', '')}"

proc = await asyncio.create_subprocess_exec(
    sys.executable, "-u", str(script_path),
    cwd=str(REPO_ROOT), env=env,
    stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
)
while True:
    line = await proc.stdout.readline()
    if not line:
        break
    await send_event("log", {"line": line.decode("utf-8", errors="replace")})
code = await proc.wait()
await send_event("done", {"exit_code": code})''',
            styles,
        )
    )

    story.append(
        do_avoid_pair(
            "Operating the Web UI in Classroom Demos",
            [
                "Click <b>New Conversation</b> in the Chat tab before testing a different customer ID so previous turn memory resets cleanly.",
                "Use <code>understanding_metrics/step_efficiency.py</code> (2 cases) when demonstrating live SSE logs on a tight time budget.",
                "Inspect the expandable <b>Tools called</b> box under each reply to show learners exact JSON arguments.",
            ],
            [
                "Never test two unrelated customer personas in the same thread without resetting—InMemorySaver remembers earlier usernames.",
                "Do not run shell strings via <code>create_subprocess_shell</code>; always preserve <code>create_subprocess_exec</code> + <code>ALLOWED_SCRIPTS</code>.",
                "Avoid leaving full-benchmark runs unattended if rate limits apply on free gateway routes.",
            ],
            styles,
        )
    )

    # 9.5 SSE Wire Format & Browser EventSource
    story.extend(section_header("9.5", "SSE WIRE PROTOCOL", "How Browser EventSource Consumes Live Evaluation Logs", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Teaching how Server-Sent Events work over plain HTTP gives learners a lightweight alternative to WebSockets for "
            "one-way terminal streaming. Every event written by <code>web/server.py</code> follows the exact wire format below:",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Live SSE Event Stream Wire Format & Browser Handler (web/index.html)",
            '''# Wire frames emitted by handle_eval_stream():
event: start
data: {"script": "understanding_metrics/step_efficiency.py"}

event: log
data: {"line": "Evaluating: What is 8 multiplied by 6?\\n"}

event: done
data: {"exit_code": 0}

// Browser EventSource client inside web/index.html:
evalSource = new EventSource(`/api/eval/stream?script=${encodeURIComponent(script)}`);
evalSource.addEventListener("log", (e) => {
  const payload = JSON.parse(e.data);
  evalTerminal.textContent += payload.line;
});
evalSource.addEventListener("done", (e) => {
  const payload = JSON.parse(e.data);
  evalStatus.textContent = `Finished (exit code ${payload.exit_code})`;
  evalSource.close();
});''',
            styles,
        )
    )

    # 9.6 Extending the Web UI
    story.extend(section_header("9.6", "EXTENDING THE WEB UI", "Adding Access Control & Report Export to web/server.py", styles, tag_color=PURPLE_700))
    story.extend(
        styled_table(
            "Table 9.2 — Recommended Production Extensions for web/server.py",
            ["Extension Feature", "Where to Add It", "Implementation Approach"],
            [
                ["HTTP Basic / Token Auth", "aiohttp web.middleware", "Require Authorization header or session cookie when exposing port 3000 publicly."],
                ["Download Eval Log (.txt)", "web/index.html JS button", "Create a Blob([evalTerminal.textContent]) download link in the Evaluations tab."],
                ["Persistent Chat History", "Replace InMemorySaver", "Use langgraph-checkpoint-sqlite so threads survive service restarts."],
                ["Concurrent Eval Lock", "web/server.py global semaphore", "Limit simultaneous eval subprocesses to 1–2 on small cloud VMs."],
            ],
            [0.24, 0.26, 0.50],
            styles,
            header_color=PURPLE_700,
        )
    )

    story.extend(
        module_checklist(
            9,
            [
                ("[ ] 1", "Verify GET /api/health returns all 16 scripts, 7 goldens, and masked API key.", "All Learners"),
                ("[ ] 2", "Send a multi-turn query in Refund Agent Chat and inspect the per-turn Tool Trace box.", "All Learners"),
                ("[ ] 3", "Stream understanding_metrics/step_efficiency.py in the Evaluations tab and test Stop.", "Trainer / All"),
                ("[ ] 4", "Explain how ALLOWED_SCRIPTS prevents arbitrary code execution via query params.", "Trainer / All"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
