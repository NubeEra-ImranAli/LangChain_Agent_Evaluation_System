"""Lightweight aiohttp web UI and API for LangChain Agent Evaluation System."""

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

import agent as agent_module  # noqa: E402
import models as models_module  # noqa: E402
from data import users_data  # noqa: E402
from dataset import dataset as eval_dataset  # noqa: E402
from langchain.messages import HumanMessage  # noqa: E402
import model as eval_model_module  # noqa: E402

AGENT_LOCK = asyncio.Lock()
ALLOWED_SCRIPTS: dict[str, Path] = {}

for folder in (EVAL_DIR, METRICS_DIR):
    if folder.is_dir():
        for py_file in sorted(folder.glob("*.py")):
            if py_file.name in {"dataset.py", "model.py", "__init__.py"}:
                continue
            rel = str(py_file.relative_to(REPO_ROOT)).replace("\\", "/")
            ALLOWED_SCRIPTS[rel] = py_file


def _mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 10:
        return "****"
    return f"{value[:5]}...{value[-4:]}"


def _serialize_turn_tool_trace(messages: list[Any]) -> list[dict[str, Any]]:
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
            trace.append(
                {
                    "name": tc.get("name", ""),
                    "args": tc.get("args", {}),
                    "output": tool_outputs.get(call_id, ""),
                }
            )
    return trace


async def handle_index(_request: web.Request) -> web.Response:
    return web.FileResponse(STATIC_INDEX)


async def handle_health(_request: web.Request) -> web.Response:
    env_vals = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
    api_key = env_vals.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    base_url = env_vals.get("OPENAI_BASE_URL") or os.getenv("OPENAI_BASE_URL", "")
    model_name = env_vals.get("OPENAI_MODEL") or os.getenv("OPENAI_MODEL", "auto")
    return web.json_response(
        {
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
                    "expected_tools": [
                        {"name": t.name, "args": t.input_parameters}
                        for t in (g.expected_tools or [])
                    ],
                }
                for g in eval_dataset.goldens
            ],
        }
    )


async def handle_chat(request: web.Request) -> web.Response:
    try:
        body = await request.json()
    except Exception:
        return web.json_response({"error": "Invalid JSON body."}, status=400)

    message = str(body.get("message") or "").strip()
    thread_id = str(body.get("thread_id") or "").strip() or str(uuid4())
    if not message:
        return web.json_response({"error": "Message cannot be empty."}, status=400)

    def _invoke() -> dict[str, Any]:
        config = {"configurable": {"thread_id": thread_id}}
        resp = agent_module.agent.invoke(
            {"messages": HumanMessage(content=message)},
            config=config,
        )
        structured = resp.get("structured_response")
        messages = resp.get("messages", [])
        return {
            "thread_id": thread_id,
            "answer": structured.answer if structured else str(messages[-1].content),
            "conversation": bool(structured.conversation) if structured else True,
            "tool_calls": _serialize_turn_tool_trace(messages),
        }

    try:
        async with AGENT_LOCK:
            result = await asyncio.to_thread(_invoke)
        return web.json_response(result)
    except Exception as exc:
        return web.json_response(
            {"error": str(exc), "thread_id": thread_id},
            status=500,
        )


async def handle_eval_stream(request: web.Request) -> web.StreamResponse:
    script_rel = request.query.get("script", "evaluations/eval_all.py")
    script_path = ALLOWED_SCRIPTS.get(script_rel)
    if not script_path:
        return web.json_response(
            {"error": f"Unknown script '{script_rel}'."},
            status=400,
        )

    response = web.StreamResponse(
        status=200,
        headers={
            "Content-Type": "text/event-stream; charset=utf-8",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
    await response.prepare(request)

    env = os.environ.copy()
    if ENV_PATH.exists():
        for k, v in dotenv_values(ENV_PATH).items():
            if v is not None:
                env[k] = v
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONPATH"] = f"{AGENT_DIR}:{EVAL_DIR}:{env.get('PYTHONPATH', '')}"

    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-u",
        str(script_path),
        cwd=str(REPO_ROOT),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    async def send_event(event_name: str, data: dict[str, Any]) -> None:
        payload = f"event: {event_name}\ndata: {json.dumps(data)}\n\n"
        await response.write(payload.encode("utf-8"))

    try:
        await send_event("start", {"script": script_rel})
        assert proc.stdout is not None
        while True:
            line = await proc.stdout.readline()
            if not line:
                break
            await send_event("log", {"line": line.decode("utf-8", errors="replace")})
        code = await proc.wait()
        await send_event("done", {"exit_code": code})
    except (asyncio.CancelledError, ConnectionResetError):
        if proc.returncode is None:
            proc.terminate()
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
        try:
            await response.write_eof()
        except Exception:
            pass

    return response


async def handle_update_env(request: web.Request) -> web.Response:
    try:
        body = await request.json()
    except Exception:
        return web.json_response({"error": "Invalid JSON body."}, status=400)

    current = dotenv_values(ENV_PATH) if ENV_PATH.exists() else {}
    if "openai_api_key" in body and str(body["openai_api_key"]).strip():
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

    lines = [f'{k}="{v}"\n' for k, v in current.items() if v is not None]
    ENV_PATH.write_text("".join(lines), encoding="utf-8")
    os.chmod(ENV_PATH, 0o600)
    load_dotenv(ENV_PATH, override=True)

    async with AGENT_LOCK:
        importlib.reload(models_module)
        importlib.reload(agent_module)
        importlib.reload(eval_model_module)

    return web.json_response(
        {
            "saved": True,
            "api_key_masked": _mask_secret(current.get("OPENAI_API_KEY", "")),
            "openai_base_url": current.get("OPENAI_BASE_URL", ""),
            "openai_model": current.get("OPENAI_MODEL", "auto"),
        }
    )


def create_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/", handle_index)
    app.router.add_get("/api/health", handle_health)
    app.router.add_post("/api/chat", handle_chat)
    app.router.add_get("/api/eval/stream", handle_eval_stream)
    app.router.add_post("/api/env", handle_update_env)
    return app


if __name__ == "__main__":
    host = os.getenv("WEB_HOST", "0.0.0.0")
    port = int(os.getenv("WEB_PORT", "3000"))
    print(f"Starting LangChain Agent Evaluation Web UI on http://{host}:{port}")
    web.run_app(create_app(), host=host, port=port)
