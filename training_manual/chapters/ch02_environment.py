"""Module 02 (Basic): Environment Setup, Python 3.12, uv, GitHub & API Keys."""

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
            chapter_num=2,
            kicker="ENVIRONMENT & SETUP",
            audience="All Learners & Lab Admins (Basic)",
            title="Environment Setup, Python 3.12, uv, GitHub & API Keys",
            subtitle=(
                "Set up an isolated, reproducible Python 3.12 workspace using uv and locked dependencies, "
                "configure environment secrets securely, and verify runtime imports before running labs."
            ),
            intro_text=(
                "A clean, deterministic environment eliminates 80% of classroom troubleshooting. This project requires "
                "<b>Python 3.12+</b> (specified in .python-version and pyproject.toml) and uses <b>uv</b> with a locked "
                "manifest (uv.lock) containing 96 pinned packages so every learner workstation and cloud server runs the exact "
                "same versions of LangChain, LangGraph, DeepEval, and OpenAI SDKs."
            ),
            outcomes=[
                "Install uv cleanly on Linux/macOS/Windows and understand why uv.lock guarantees identical environments.",
                "Clone the repository and synchronize all 96 dependencies using uv sync --locked.",
                "Inspect pyproject.toml and uv.lock to understand core and transitive dependencies.",
                "Create a secure .env file containing OPENAI_API_KEY, OPENAI_BASE_URL, and OPENAI_MODEL.",
                "Execute cross-platform setup steps cleanly on Ubuntu, Windows PowerShell, and constrained cloud VMs.",
            ],
            styles=styles,
            theme_name="cobalt",
        )
    )

    # 2.1
    story.extend(section_header("2.1", "PREREQUISITES", "System Requirements & Toolchain Overview", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "Before starting hands-on labs, check each student's laptop or cloud VM against the minimum requirements below. "
            "Notice that even if the host OS ships a newer system Python (for example Ubuntu with Python 3.14 or Windows with 3.10), "
            "<b>uv automatically downloads and manages an isolated CPython 3.12.16 interpreter</b> matching .python-version without "
            "altering system packages.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 2.1 — Workstation & Server Requirements",
            ["Requirement", "Minimum / Expected", "Why It Matters"],
            [
                ["Operating System", "Ubuntu 22.04/24.04, macOS, or Windows 10/11", "All scripts and aiohttp Web UI run cross-platform."],
                ["Python Version", "Python &gt;= 3.12 (.python-version = 3.12)", "Enforced by pyproject.toml; auto-fetched by uv if absent."],
                ["Package Manager", "uv (0.12+ / 0.13+)", "Creates .venv and installs 96 packages from uv.lock in seconds."],
                ["Disk Space", "&gt;= 1.5 GB free on working partition", "CPython 3.12 (~95 MB) + .venv (~220 MB) + cache."],
                ["Network Access", "HTTPS to github.com, pypi.org &amp; API Gateway", "Required to clone repo, install wheels, and invoke LLMs."],
                ["API Credentials", "NubeEra Gateway key or OpenAI API key", "Stored locally in .env (chmod 600), never committed to Git."],
            ],
            [0.22, 0.34, 0.44],
            styles,
            header_color=BLUE_600,
        )
    )

    # 2.2
    story.extend(section_header("2.2", "STEP-BY-STEP SETUP", "Cloning & Syncing with uv", styles, tag_color=INDIGO_600))
    story.append(
        step_card(
            "STEP 1",
            "Install uv Package Manager",
            "All Learners",
            "Install Astral's uv tool cleanly into your user directory without requiring root/sudo privileges.",
            [
                "Linux / macOS: run <b>curl -LsSf https://astral.sh/uv/install.sh | sh</b> and add $HOME/.local/bin to PATH.",
                "Windows PowerShell: run <b>powershell -ExecutionPolicy ByPass -c \"irm https://astral.sh/uv/install.ps1 | iex\"</b>.",
                "Verify installation by running <b>uv --version</b> in a fresh terminal.",
            ],
            "If you are setting up a shared Linux VM, install uv as the regular non-root user (e.g., mujahed) rather than root so .venv permissions remain user-owned.",
            styles,
            accent=INDIGO_600,
        )
    )
    story.append(
        step_card(
            "STEP 2",
            "Clone Repository & Lock-Sync Dependencies",
            "All Learners",
            "Clone your repository and create the exact virtual environment defined in uv.lock.",
            [
                "Run <b>git clone https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System.git</b>.",
                "Enter the directory: <b>cd LangChain_Agent_Evaluation_System</b>.",
                "Run <b>uv sync --locked</b> (or <b>UV_CACHE_DIR=/tmp/uv-cache uv sync --locked --no-cache</b> on small cloud disks).",
            ],
            "Using --locked guarantees uv does not silently upgrade major versions of LangChain or DeepEval mid-cohort.",
            styles,
            accent=BLUE_600,
        )
    )
    story.append(
        step_card(
            "STEP 3",
            "Create & Secure the .env Configuration File",
            "All Learners",
            "Copy .env.example to .env and populate your API gateway credentials.",
            [
                "Run <b>cp .env.example .env</b> (on Windows: <b>Copy-Item .env.example .env</b>).",
                "Set OPENAI_API_KEY, OPENAI_BASE_URL, and OPENAI_MODEL inside .env.",
                "On Linux/macOS, lock file permissions with <b>chmod 600 .env</b> so only your user can read the key.",
            ],
            "Never paste your real API key into .env.example or Python source files—always keep secrets strictly inside .env.",
            styles,
            accent=EMERALD_600,
        )
    )

    story.append(
        code_block(
            ".env (Configured for NubeEra API Gateway)",
            '''OPENAI_API_KEY="gw-u_f957274ddcd94115d1a1b26cd1395abed66fb668a0c4dcdc"
OPENAI_BASE_URL="https://apigw.nubeera.com/v1"
OPENAI_MODEL="auto"''',
            styles,
        )
    )

    # 2.3
    story.extend(section_header("2.3", "DEPENDENCY ANATOMY", "Understanding pyproject.toml & Key Packages", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Understanding why each library is included helps trainees debug import errors and appreciate the separation of concerns "
            "between orchestration (LangChain + LangGraph), LLM SDK transport (openai + langchain-openai), and evaluation (deepeval).",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "pyproject.toml",
            '''[project]
name = "langchain-agent-evaluation-system"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "Mohamad-Hachem", email = "mohamad27hachem@outlook.com" }
]
requires-python = ">=3.12"
dependencies = [
    "asyncio>=4.0.0",
    "deepeval[inspect]>=4.2.8",
    "langchain>=1.4.4",
    "langchain-openai>=1.7.0",
    "portalocker[win32]>=4.4.0",
]

[project.scripts]
langchain-agent-evaluation-system = "langchain_agent_evaluation_system:main"

[build-system]
requires = ["uv_build>=0.12.22,<0.13.0"]
build-backend = "uv_build"''',
            styles,
        )
    )
    story.extend(
        styled_table(
            "Table 2.2 — Core Locked Libraries Installed in .venv (96 Total Packages)",
            ["Package & Locked Version", "Role in System", "Where It Is Used"],
            [
                ["langchain == 1.4.4", "Agent factory (create_agent), @tool decorator, init_chat_model", "agent/agent.py, tools.py, models.py"],
                ["langchain-openai == 1.7.0", "ChatOpenAI adapter supporting OPENAI_BASE_URL &amp; structured output", "agent/models.py (resolved automatically)"],
                ["langgraph == 1.2.14", "Stateful agent graph runtime &amp; InMemorySaver checkpointing", "agent/agent.py"],
                ["deepeval == 4.2.8", "Golden datasets, CallbackHandler traces &amp; 7 LLM evaluation metrics", "evaluations/*.py, understanding_metrics/*.py"],
                ["openai == 3.26.1", "Underlying HTTP client reading OPENAI_API_KEY &amp; OPENAI_BASE_URL", "Shared by LangChain &amp; DeepEval"],
                ["aiohttp == 3.14.4", "Async web server powering HTTP routes &amp; SSE streaming", "web/server.py (reuses transitive dep)"],
                ["python-dotenv == 1.2.4", "Loads .env variables into os.environ during script startup", "agent/, evaluations/, web/server.py"],
                ["pydantic == 2.14.0", "Defines Answer and PurchaseItem validation schemas", "agent/objects.py"],
                ["httpx == 0.28.1", "Async/sync HTTP transport used by OpenAI &amp; DeepEval clients", "Transitive dependency inside .venv"],
                ["tiktoken == 0.14.0", "Fast BPE tokenizer for token counting &amp; prompt budgeting", "Used internally by LangChain &amp; OpenAI"],
                ["rich == 14.3.4", "Renders colored DeepEval CLI tables and progress bars", "Terminal evaluation output"],
            ],
            [0.26, 0.44, 0.30],
            styles,
            header_color=TEAL_600,
        )
    )

    # 2.4 Cross-Platform Playbook
    story.extend(section_header("2.4", "CROSS-PLATFORM PLAYBOOK", "OS-Specific Nuances (Ubuntu, Windows & Low-Disk Cloud VMs)", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "In real workshops, students arrive with Windows laptops, macOS MacBooks, and cloud Linux VMs. Knowing the exact "
            "platform quirks prevents 20-minute classroom bottlenecks.",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 2.3 — Cross-Platform Setup Notes & Solutions",
            ["Platform", "Common Setup Pitfall", "Exact Recommended Solution"],
            [
                ["Ubuntu Linux VM (8 GB Disk)", "No space left on device (os error 28) during wheel unpack.", "Clean caches, set UV_CACHE_DIR=/tmp/uv-cache (2 GB tmpfs), run uv sync --locked --no-cache."],
                ["Ubuntu Linux (Root vs. User)", "Running uv or git with sudo creates root-owned .venv &amp; dubious ownership.", "Always clone and run uv as non-root user (mujahed). Never run uv sync with sudo."],
                ["Windows PowerShell 5.1", "ExecutionPolicy blocks .ps1 scripts; && chaining fails.", "Use semicolon ; instead of &&, or activate .venv\\Scripts\\Activate.ps1 via Set-ExecutionPolicy."],
                ["Windows / SSH Quoting", "PowerShell strips escaped quotes inside ssh 'bash -c ...'.", "Pipe multiline scripts via stdin: @' ... '@ | ssh user@ip \"tr -d '\\r' | bash -s\"."],
                ["Corporate Proxy / SSL", "Zscaler or corporate proxy breaks TLS verification.", "Note truststore==0.10.4 is included; or pass --native-tls to uv commands."],
            ],
            [0.23, 0.34, 0.43],
            styles,
            header_color=BLUE_600,
        )
    )

    # 2.5
    story.extend(section_header("2.5", "VERIFICATION & HYGIENE", "Smoke-Testing Your Environment & Secret Protection", styles, tag_color=PURPLE_700))
    story.append(
        Paragraph(
            "Before running any paid or rate-limited LLM request, run a zero-cost Python verification snippet. "
            "This confirms Python 3.12, package imports, and .env loading without spending tokens.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Terminal — Zero-Cost Environment Verification Command",
            '''uv run --no-sync python -c "
import sys, os
from dotenv import load_dotenv
import langchain, langchain_openai, deepeval
load_dotenv('.env')
print('Python:', sys.version.split()[0])
print('langchain:', langchain.__version__)
print('deepeval:', deepeval.__version__)
print('Base URL:', os.getenv('OPENAI_BASE_URL'))
print('Model:', os.getenv('OPENAI_MODEL'))
print('API Key set:', bool(os.getenv('OPENAI_API_KEY')))
"''',
            styles,
        )
    )
    story.append(
        callout_box(
            "NOTE ON pyproject.toml SCRIPT ENTRYPOINT & DIRECTORIES",
            (
                "As noted in the repository README, the declared package script entry point "
                "<b>langchain-agent-evaluation-system = langchain_agent_evaluation_system:main</b> points to an empty placeholder "
                "module (src/langchain_agent_evaluation_system/__init__.py). Always launch scripts directly from the repository root "
                "using <b>uv run --env-file .env python evaluations/eval_all.py</b> or <b>python web/server.py</b>."
            ),
            styles,
            kind="warn",
        )
    )
    story.append(
        do_avoid_pair(
            "Environment & Git Security Hygiene",
            [
                "Verify <b>git check-ignore -v .env .venv .deepeval</b> before running git add or git commit.",
                "Use <b>uv sync --locked --no-cache</b> with <b>UV_CACHE_DIR=/tmp/uv-cache</b> on tight cloud disks (like an 8.6 GB GCP VM).",
                "Pass GitHub Personal Access Tokens via ephemeral HTTP extraheader during git push rather than saving them in .git/config.",
            ],
            [
                "Never commit .env or paste sk-/gw-/ghp_ tokens into Markdown files, READMEs, or Python code.",
                "Do not run uv sync under sudo as root—doing so creates root-owned .venv directories that block regular user edits.",
                "Avoid editing files inside .venv/lib/; all customization belongs in agent/, evaluations/, web/, or .env.",
            ],
            styles,
        )
    )

    # 2.6 Lockfile & .gitignore Deep Dive
    story.extend(section_header("2.6", "LOCKFILE & GITIGNORE", "Auditing .gitignore, .python-version & uv.lock", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "Trainers running Git workshops should inspect the repository's <code>.gitignore</code> and <code>.python-version</code> "
            "files explicitly with learners. Understanding why generated artifacts stay excluded prevents accidental credential "
            "leaks and massive binary commits.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            ".gitignore & .python-version (Repository Root)",
            '''# .python-version
3.12

# .gitignore
.env
.venv
__pycache__
.deepeval''',
            styles,
        )
    )
    story.extend(
        styled_table(
            "Table 2.4 — Ignored Artifacts & Why Each Must Stay Out of Git",
            ["Ignored Path", "Generated By", "Consequence if Accidentally Committed"],
            [
                [".env", "Developer / web/server.py", "Exposes OPENAI_API_KEY &amp; gateway tokens publicly in Git history!"],
                [".venv", "uv sync --locked", "Adds ~220 MB of OS-specific Python binaries that break on other machines."],
                ["__pycache__", "CPython interpreter", "Clutters pull requests with non-portable .pyc bytecode files."],
                [".deepeval", "deepeval CLI / evaluate()", "Stores temporary local cache &amp; run telemetry databases."],
            ],
            [0.18, 0.28, 0.54],
            styles,
            header_color=TEAL_600,
        )
    )

    # 2.7 Classroom Setup Automation
    story.extend(section_header("2.7", "CLASSROOM SCRIPTING", "Automated Multi-Student Bootstrap & Health Script", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "When provisioning 15–30 student laptops or cloud sandboxes before Day 1, distribute this single bootstrap script. "
            "It verifies <code>uv</code>, syncs locked dependencies, checks <code>.env</code> presence, and runs the zero-cost import probe.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Classroom Bootstrap & Diagnostic Script (Linux / macOS / Git Bash)",
            '''#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"

command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh; }
uv sync --locked
if [ ! -f .env ]; then
  cp .env.example .env
  echo "ACTION REQUIRED: Populate OPENAI_API_KEY inside .env"
fi
chmod 600 .env
uv run --no-sync python -c "import langchain, deepeval, aiohttp; print('READY:', langchain.__version__, deepeval.__version__)"''',
            styles,
        )
    )

    story.extend(
        module_checklist(
            2,
            [
                ("[ ] 1", "Confirm uv --version runs cleanly and CPython 3.12.16 is active inside .venv.", "All Learners"),
                ("[ ] 2", "Verify uv sync --locked completed with all 96 packages installed.", "All Learners"),
                ("[ ] 3", "Verify .env contains OPENAI_API_KEY, OPENAI_BASE_URL, and OPENAI_MODEL with chmod 600.", "All Learners"),
                ("[ ] 4", "Run the zero-cost Python import check and verify Base URL + API Key Loaded = True.", "Trainer / All"),
                ("[ ] 5", "Run git check-ignore -v .env to prove secrets are ignored by Git.", "All Learners"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
