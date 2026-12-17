"""Module 10 (Advanced): NubeEra API Gateway, Cloud Deployment & Security Operations."""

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
from diagrams import gateway_topology_diagram
from styles import BLUE_600, EMERALD_600, INDIGO_600, PURPLE_700, TEAL_600


def build_chapter(styles: dict, assets_dir: Path) -> list:
    story = []

    story.extend(
        chapter_opener(
            chapter_num=10,
            kicker="GATEWAY & CLOUD OPS",
            audience="DevOps, AI Architects & Trainers (Advanced)",
            title="NubeEra API Gateway, Cloud Deployment & Security Operations",
            subtitle=(
                "Route LangChain and DeepEval traffic through https://apigw.nubeera.com/v1 with model='auto', "
                "manage the Ubuntu GCP systemd service, configure firewalls/SSH tunnels, and maintain clean Git operations."
            ),
            intro_text=(
                "Moving an evaluation lab from a laptop to a shared training server requires solving real infrastructure challenges: "
                "API gateway routing, rate-limit diagnostics, tight cloud disk budgets, process supervision via <b>systemd</b>, "
                "two-layer firewall rules (Ubuntu UFW + Google Cloud VPC Firewall), and credential-safe Git pushes. "
                "This module documents the exact production setup verified on <b>34.42.242.53</b>."
            ),
            outcomes=[
                "Configure NubeEra API Gateway (OPENAI_BASE_URL &amp; OPENAI_MODEL='auto') for LangChain and DeepEval.",
                "Diagnose HTTP 401, 429 credit_balance_exhausted, and 503 no_providers_configured gateway responses.",
                "Deploy cleanly on resource-constrained Linux VMs using UV_CACHE_DIR=/tmp/uv-cache --no-cache.",
                "Manage and inspect langchain-eval-web.service with systemctl and journalctl.",
                "Configure SSH port tunneling and GCP VPC firewall rules safely without exposing secrets in Git.",
            ],
            styles=styles,
            theme_name="emerald",
        )
    )

    # 10.1
    story.extend(section_header("10.1", "API GATEWAY ROUTING", "Configuring https://apigw.nubeera.com/v1 & model='auto'", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Instead of locking the training platform to a single vendor endpoint, the system routes both LangChain agent "
            "calls and DeepEval judge evaluations through the <b>NubeEra OpenAI-Compatible API Gateway</b> "
            "(<code>https://apigw.nubeera.com/v1</code>). Using <code>model='auto'</code> lets the gateway dynamically dispatch "
            "requests to active free/configured backend providers (verified live routing via <code>nvidia/nemotron-3.5-lightning:free</code> "
            "with full tool-calling and structured output support).",
            styles["body"],
        )
    )
    story.extend(gateway_topology_diagram(styles))

    story.append(
        code_block(
            "Quick Gateway Verification via cURL",
            '''curl -X POST https://apigw.nubeera.com/v1/chat/completions \\
  -H "Authorization: Bearer gw-u_f957274ddcd94115d1a1b26cd1395abed66fb668a0c4dcdc" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"auto","messages":[{"role":"user","content":"Say hello and confirm which model answered."}]}' ''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 10.1 — Real API Gateway & Auth Error Codes Observed During Setup",
            ["HTTP Code & Error", "Root Cause", "Exact Resolution"],
            [
                [
                    "401 invalid_api_key",
                    "gw-u_... key sent to api.openai.com because OPENAI_BASE_URL was missing.",
                    "Set OPENAI_BASE_URL='https://apigw.nubeera.com/v1' in .env or API Settings UI.",
                ],
                [
                    "429 credit_balance_exhausted",
                    "Standard OpenAI sk-proj-... key had zero billing balance remaining.",
                    "Use NubeEra Gateway key + URL or top up OpenAI organization billing.",
                ],
                [
                    "503 no_providers_configured",
                    "Hardcoded model like 'gpt-4o-mini' sent to NubeEra Gateway with no provider key mapped.",
                    "Use OPENAI_MODEL='auto' across agent/models.py, evaluations/model.py &amp; understanding_metrics/.",
                ],
                [
                    "200 OK (routed via kilo)",
                    "gw-u_... + https://apigw.nubeera.com/v1 + model='auto' active.",
                    "Verified healthy for LangChain tool calling, Answer schema, and DeepEval judges.",
                ],
            ],
            [0.24, 0.36, 0.40],
            styles,
            header_color=INDIGO_600,
        )
    )

    # 10.2
    story.extend(section_header("10.2", "CLOUD VM & SYSTEMD", "Production Deployment on Ubuntu GCP VM (34.42.242.53)", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "On small cloud instances (such as our <code>8.6 GB</code> root disk where <code>/var/lib/containerd</code> occupies "
            "<code>3.7 GB</code>), standard package managers can fail with <code>No space left on device (os error 28)</code>. "
            "Using <code>tmpfs</code> (RAM-backed <code>/tmp</code>) for <code>UV_CACHE_DIR</code> along with <code>--no-cache</code> "
            "keeps disk footprint minimal (~<code>608 MB</code> free after install).",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "/etc/systemd/system/langchain-eval-web.service",
            '''[Unit]
Description=LangChain Agent Evaluation System Web UI
After=network.target

[Service]
Type=simple
User=mujahed
Group=mujahed
WorkingDirectory=/home/mujahed/LangChain_Agent_Evaluation_System
Environment="WEB_HOST=0.0.0.0"
Environment="WEB_PORT=3000"
Environment="PYTHONUNBUFFERED=1"
ExecStart=/home/mujahed/LangChain_Agent_Evaluation_System/.venv/bin/python /home/mujahed/LangChain_Agent_Evaluation_System/web/server.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target''',
            styles,
        )
    )

    story.extend(
        styled_table(
            "Table 10.2 — Essential Linux & systemd Management Commands",
            ["Task", "Exact Command on 34.42.242.53", "What to Check"],
            [
                ["Check service status", "sudo systemctl status langchain-eval-web.service --no-pager", "Verify Active: active (running) and PID."],
                ["Restart after edits", "sudo systemctl restart langchain-eval-web.service", "Wait 3–4s for LangChain/DeepEval import."],
                ["Stream live logs", "sudo journalctl -u langchain-eval-web.service -f", "Watch HTTP requests, tool logs &amp; exceptions."],
                ["Check port binding", "ss -tlnp | grep 3000", "Confirm 0.0.0.0:3000 LISTEN state."],
                ["Audit disk usage", "df -h / &amp;&amp; sudo du -xhd 1 /var", "Ensure root partition retains &gt;300 MB free."],
            ],
            [0.22, 0.44, 0.34],
            styles,
            header_color=TEAL_600,
        )
    )

    story.extend(
        framed_image(
            assets_dir / "cloud_gateway.jpg",
            "Figure 10.2 — Cloud deployment visual connecting the web dashboard, Linux server, and routed LLM gateway.",
            styles,
            max_height=2.35 * inch,
        )
    )

    # 10.3
    story.extend(section_header("10.3", "FIREWALL & ACCESS", "Two-Layer Firewall: Ubuntu UFW vs. GCP VPC + SSH Tunneling", styles, tag_color=BLUE_600))
    story.append(
        Paragraph(
            "A frequent stumbling block for trainees deploying on Google Cloud is assuming that opening a port inside Ubuntu's "
            "<code>ufw</code> makes it reachable on the public IP. In cloud environments, <b>two independent firewalls</b> must permit "
            "the port: the cloud VPC firewall outside the VM and UFW/iptables inside the VM.",
            styles["body"],
        )
    )
    story.append(
        step_card(
            "ACCESS OPTION A",
            "Instant Browser Access via SSH Local Port Tunnel (Recommended in Class)",
            "Zero GCP Changes",
            "Forward local port 3000 securely over SSH port 22 without exposing the Web UI to the open internet:",
            [
                "Run on Windows/macOS/Linux: <b>ssh -i C:\\Users\\VeriTon\\.ssh\\mujahed.pem -N -L 3000:127.0.0.1:3000 mujahed@34.42.242.53</b>",
                "Leave that terminal running and browse to <b>http://127.0.0.1:3000/</b>.",
                "Traffic travels encrypted inside SSH—no extra firewall ports required!",
            ],
            "SSH tunneling is ideal for training workshops because learners cannot accidentally expose your API gateway to public scanners.",
            styles,
            accent=BLUE_600,
        )
    )
    story.append(
        step_card(
            "ACCESS OPTION B",
            "Direct Public IP Access via GCP VPC Firewall Rule (tcp:3000)",
            "GCP Console Admin",
            "If learners need direct http://34.42.242.53:3000/ access without SSH keys:",
            [
                "Open Google Cloud Console -> VPC network -> Firewall -> Create firewall rule.",
                "Set Direction = Ingress, Action = Allow, Targets = All instances in network (or VM tag), Source = 0.0.0.0/0 (or classroom IP/32), TCP = 3000.",
                "Ubuntu UFW already permits 3000/tcp ALLOW IN Anywhere, so access works immediately once GCP saves the rule.",
            ],
            None,
            styles,
            accent=EMERALD_600,
        )
    )

    # 10.4 Git Operations
    story.extend(section_header("10.4", "GIT WORKFLOW", "Credential-Safe GitHub Synchronization & Upstream Attribution", styles, tag_color=PURPLE_700))
    story.append(
        code_block(
            "Credential-Safe Git Push Pattern (Never Saves PAT to .git/config)",
            '''# Preserve upstream attribution while pointing origin to your repo:
git remote rename origin upstream
git remote add origin https://github.com/NubeEra-ImranAli/LangChain_Agent_Evaluation_System.git

# Push using ephemeral Basic auth header in memory:
BASIC_AUTH=$(python3 -c 'import base64; print(base64.b64encode(b"x-access-token:<PAT>").decode())')
git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic $BASIC_AUTH" push -u origin main''',
            styles,
        )
    )

    story.append(
        do_avoid_pair(
            "Cloud Ops & Git Push Best Practices",
            [
                "Use <code>sudo journalctl -u langchain-eval-web.service -f</code> to inspect live HTTP requests and errors.",
                "Push updates with ephemeral <code>http.https://github.com/.extraheader</code> so PAT tokens never stay in <code>.git/config</code>.",
                "Preserve an <code>upstream</code> remote pointing to the original author while pushing your changes to <code>origin</code>.",
            ],
            [
                "Never put <code>https://&lt;PAT&gt;@github.com/...</code> into <code>git remote set-url</code>—it writes credentials in plaintext on disk.",
                "Do not run <code>chmod 777</code> on <code>.env</code> or SSH <code>.pem</code> keys; keep <code>.env</code> at <code>600</code>.",
                "Avoid leaving port 3000 open to <code>0.0.0.0/0</code> permanently on a shared key without source IP filtering.",
            ],
            styles,
        )
    )

    # 10.5 Server Maintenance Runbook
    story.extend(section_header("10.5", "SERVER MAINTENANCE", "Disk Hygiene, Log Rotation & Safe Package Upgrades", styles, tag_color=TEAL_600))
    story.append(
        Paragraph(
            "On small training VMs (e.g., 8.6 GB root disks), periodic maintenance prevents unexpected disk exhaustion during "
            "live workshops. Run the commands below before each new training cohort.",
            styles["body"],
        )
    )
    story.append(
        code_block(
            "Pre-Cohort Server Maintenance & Disk Audit Script",
            '''# 1. Check available disk & systemd journal footprint
df -h /
sudo journalctl --disk-usage

# 2. Trim systemd logs older than 7 days or above 100 MB
sudo journalctl --vacuum-time=7d --vacuum-size=100M

# 3. Clean apt and uv caches safely
sudo apt-get clean
rm -rf ~/.cache/uv ~/.cache/pip

# 4. Verify web service & local API health
sudo systemctl is-active langchain-eval-web.service
curl -sSf http://127.0.0.1:3000/api/health | python3 -m json.tool | head -n 15''',
            styles,
        )
    )

    # 10.6 Multi-Provider Switching
    story.extend(section_header("10.6", "MULTI-PROVIDER", "Switching .env Between NubeEra, OpenAI & Local Ollama", styles, tag_color=INDIGO_600))
    story.append(
        Paragraph(
            "Because both LangChain and DeepEval read standard OpenAI environment variables from <code>.env</code>, trainers can "
            "switch providers in 5 seconds via the Web UI <b>API Settings</b> tab without modifying any Python source code:",
            styles["body"],
        )
    )
    story.extend(
        styled_table(
            "Table 10.3 — Ready-to-Use .env Profiles Across Supported LLM Providers",
            ["Provider Profile", "OPENAI_BASE_URL", "OPENAI_MODEL", "OPENAI_API_KEY"],
            [
                ["NubeEra Gateway (Default)", "https://apigw.nubeera.com/v1", "auto", "gw-u_... (NubeEra token)"],
                ["Direct OpenAI API", "https://api.openai.com/v1 (or blank)", "gpt-4o-mini / gpt-4o", "sk-proj-... (funded account)"],
                ["Local Ollama Server", "http://127.0.0.1:11434/v1", "llama3.2 / qwen2.5:7b", "ollama (placeholder string)"],
                ["LM Studio / vLLM", "http://127.0.0.1:1234/v1 (or :8000/v1)", "Loaded local model ID", "lm-studio / none"],
            ],
            [0.24, 0.30, 0.24, 0.22],
            styles,
            header_color=INDIGO_600,
        )
    )

    story.extend(
        module_checklist(
            10,
            [
                ("[ ] 1", "Verify curl to https://apigw.nubeera.com/v1 with model='auto' returns HTTP 200.", "Trainer / Admin"),
                ("[ ] 2", "Verify systemd unit langchain-eval-web.service is active and restarts cleanly.", "Admin / DevOps"),
                ("[ ] 3", "Connect via SSH local port tunnel and open http://127.0.0.1:3000/ in a browser.", "All Learners"),
                ("[ ] 4", "Confirm git remote -v contains zero embedded PAT tokens and .env stays untracked.", "Trainer / Admin"),
            ],
            styles,
        )
    )
    story.append(PageBreak())
    return story
