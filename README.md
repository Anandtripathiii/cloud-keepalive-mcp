<p align="center">
  <img src="https://raw.githubusercontent.com/Anandtripathiii/cloud-keepalive-mcp/main/assets/icon.png?v=1.0.3" alt="CloudKeepAlive MCP Logo" width="84" height="84" />
</p>

<h1 align="center">CloudKeepAlive MCP</h1>

<p align="center">
  <strong>Universal Anti-Cold-Start &amp; Keep-Alive Guard</strong> for Render, Fly.io, Glitch, Koyeb, Railway &amp; Vercel.<br/>
  Built by <a href="https://github.com/Anandtripathiii"><strong>Anand Tripathi (@Anandtripathiii)</strong></a> · <a href="https://anandtripathiii.github.io/cloud-keepalive-mcp/"><strong>Official Website</strong></a>
</p>

<p align="center">
  <a href="https://pypi.org/project/cloud-keepalive-mcp/"><img src="https://img.shields.io/pypi/v/cloud-keepalive-mcp?color=blue&cacheSeconds=300" alt="PyPI version" /></a>
  <a href="https://pepy.tech/project/cloud-keepalive-mcp"><img src="https://static.pepy.tech/badge/cloud-keepalive-mcp" alt="Total PyPI downloads" /></a>
  <a href="https://pypi.org/project/cloud-keepalive-mcp/"><img src="https://img.shields.io/pypi/pyversions/cloud-keepalive-mcp?cacheSeconds=300" alt="Python" /></a>
  <a href="https://glama.ai/mcp/servers/Anandtripathiii/cloud-keepalive-mcp"><img src="https://img.shields.io/badge/Glama_MCP-A_Quality-10b981" alt="Glama MCP" /></a>
  <a href="https://mcprush.com/to/cloudkeepalive-mcp-by-anand-tripathi?ref=badge"><img src="https://img.shields.io/badge/MCPRush-A_Security-84cc16" alt="MCPRush Security" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Anandtripathiii/cloud-keepalive-mcp" alt="License" /></a>
  <a href="https://github.com/Anandtripathiii/cloud-keepalive-mcp"><img src="https://img.shields.io/github/stars/Anandtripathiii/cloud-keepalive-mcp?style=social" alt="GitHub stars" /></a>
</p>

<!-- mcp-name: io.github.Anandtripathiii/cloud-keepalive-mcp -->

<p align="center">
  <a href="https://marketplace.visualstudio.com/items?itemName=Anandtripathiii.cloud-keepalive-mcp"><img src="https://img.shields.io/badge/VS_Code_Marketplace-View_Listing-C23B2E?style=for-the-badge&logo=visualstudiocode&logoColor=white" height="28" alt="VS Code Marketplace" /></a>
  <a href="https://vscode.dev/redirect?url=vscode%3Aextension%2FAnandtripathiii.cloud-keepalive-mcp"><img src="https://img.shields.io/badge/VS_Code-Install_Extension-0098FF?style=for-the-badge&logo=visualstudiocode&logoColor=white" height="28" alt="Install in VS Code" /></a>
  <a href="https://insiders.vscode.dev/redirect?url=vscode-insiders%3Aextension%2FAnandtripathiii.cloud-keepalive-mcp"><img src="https://img.shields.io/badge/VS_Code_Insiders-Install_Extension-24bfa5?style=for-the-badge&logo=visualstudiocode&logoColor=white" height="28" alt="Install in VS Code Insiders" /></a>
  <a href="https://cursor.com/install-mcp?name=cloud-keepalive&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJjbG91ZC1rZWVwYWxpdmUtbWNwIl19"><img src="https://cursor.com/deeplink/mcp-install-dark.svg" height="28" alt="Add to Cursor" /></a>
</p>

<p align="center">
  <em>One-click buttons open VS Code, VS Code Insiders, or Cursor if installed. See <a href="vscode-extension/"><code>vscode-extension/</code></a> and <a href="antigravity-plugin/"><code>antigravity-plugin/</code></a> for packaged extensions.</em>
</p>

<p align="center">
  <a href="https://glama.ai/mcp/servers/Anandtripathiii/cloud-keepalive-mcp">
    <img src="https://glama.ai/mcp/servers/Anandtripathiii/cloud-keepalive-mcp/badge" width="340" alt="CloudKeepAlive MCP server on Glama" />
  </a>
  <a href="https://mcprush.com/to/cloudkeepalive-mcp-by-anand-tripathi?ref=badge">
    <img src="https://mcprush.com/badge/cloudkeepalive-mcp-by-anand-tripathi/card.svg" width="340" alt="CloudKeepAlive MCP by Anand Tripathi MCP server" />
  </a>
</p>

---

## 🧭 Which way should I use?

| I want to... | Use |
| :--- | :--- |
| Just try it on my PC right now (no AI needed) | [Standalone CLI / Launcher](#-standalone-mode-no-ai-needed) |
| Ask my AI (VS Code, Cursor, Claude, Antigravity) to do it | [One-Line MCP Install](#-one-line-install-no-repo-clone-needed) |
| Keep my site awake even when my PC is OFF | [24/7 Cloud Mode](#-247-cloud-mode-runs-even-when-your-pc-is-off) |

**Fastest start (30 seconds):**

```bash
python server.py https://my-backend.onrender.com --duration 4
```

---

## ⚡ One-Line Install (No Repo Clone Needed)

Prerequisite: [`uv`](https://docs.astral.sh/uv/) installed (`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` on Windows, or `curl -LsSf https://astral.sh/uv/install.sh | sh` on macOS/Linux).

* **Claude Code:**
  ```bash
  claude mcp add cloud-keepalive -- uvx cloud-keepalive-mcp
  ```
* **VS Code CLI:**
  ```bash
  code --add-mcp '{"name":"cloud-keepalive","command":"uvx","args":["cloud-keepalive-mcp"]}'
  ```
* **Run MCP Server directly via `uvx`:**
  ```bash
  uvx cloud-keepalive-mcp
  ```
* **Normal Python (`pip`):**
  ```bash
  pip install cloud-keepalive-mcp
  ```

---

## ⚙️ How it works

1. Install it (`pip`, or your AI editor).
2. Run it with your site link and hours.
3. Watch the status lines. `[ OK ]` means your site is awake.
4. It stops by itself when the time ends. Optional: get a Discord message if your site goes down.

---

## ✨ Features & Tools

- **`keepalive_watch`**: Keep any URL awake with automatic platform detection (10m for Render, 4m for Glitch, 8m for Fly.io), optional `duration_hours` quota protection, and automatic PC idle-sleep prevention (`prevent_pc_sleep`).
- **`keepalive_status`**: Live status, HTTP codes, latency (ms), cold-start detections, and countdown timers.
- **`keepalive_warmup`**: Immediately pre-warm one or all watched deployments before demos or testing.
- **`keepalive_unwatch`**: Stop monitoring a deployment URL.
- **`detect_platform`**: Inspect any URL to detect its hosting provider, sleep threshold, and recommended interval.
- **`keepalive_cloud_config`**: Export ready-to-paste `sites.txt`, GitHub Secrets, and Cloudflare Worker configuration for 24/7 PC-off pinging.

---

## 🔧 Configuration (Per AI Client)

### VS Code (Copilot Agent Mode)
`.vscode/mcp.json` (workspace) or Command Palette → **MCP: Add Server**:
```json
{
  "servers": {
    "cloud-keepalive": {
      "type": "stdio",
      "command": "uvx",
      "args": ["cloud-keepalive-mcp"]
    }
  }
}
```

### Cursor
`~/.cursor/mcp.json` (global) or `.cursor/mcp.json` (project):
```json
{
  "mcpServers": {
    "cloud-keepalive": {
      "command": "uvx",
      "args": ["cloud-keepalive-mcp"]
    }
  }
}
```

### Claude Desktop
`claude_desktop_config.json` (Settings → Developer → Edit Config):
```json
{
  "mcpServers": {
    "cloud-keepalive": {
      "command": "uvx",
      "args": ["cloud-keepalive-mcp"]
    }
  }
}
```

### Google Antigravity / Windsurf
`~/.gemini/config/mcp_config.json` (Antigravity) or `~/.codeium/windsurf/mcp_config.json` (Windsurf):
```json
{
  "mcpServers": {
    "cloud-keepalive": {
      "command": "uvx",
      "args": ["cloud-keepalive-mcp"]
    }
  }
}
```

### Google Antigravity Plugin (`antigravity-plugin/`)
Copy [`antigravity-plugin/`](antigravity-plugin/) into `~/.gemini/config/plugins/cloud-keepalive/` to bundle the MCP server, skill, logo, and starter prompts as a single toggleable plugin.

### VS Code Marketplace Extension (`vscode-extension/`)
Install directly from the **[Visual Studio Marketplace](https://marketplace.visualstudio.com/items?itemName=Anandtripathiii.cloud-keepalive-mcp)** (search `CloudKeepAlive MCP` in VS Code Extensions `Ctrl+Shift+X`), or run:
```bash
code --install-extension Anandtripathiii.cloud-keepalive-mcp
```
*(Or build locally from [`vscode-extension/`](vscode-extension/) using `npx @vscode/vsce package`.)*

### Continue
`.continue/mcpServers/cloudkeepalive.yaml`:
```yaml
name: CloudKeepAlive
version: 1.0.0
schema: v1

mcpServers:
  - name: CloudKeepAlive
    command: uvx
    args:
      - cloud-keepalive-mcp
```

Then ask your AI in chat:
- *"Keep my Render backend `https://my-api.onrender.com` awake for the next 3 hours."*
- *"Pre-warm my deployment before I demo it."*
- *"Generate my 24/7 cloud config so it stays awake when my PC is off."*

<details>
<summary>Manual local fallback (without <code>uvx</code>)</summary>

If you cloned the repo and don't want to use `uvx`, point your MCP client to your Python executable and full path to `server.py`:

```json
{
  "mcpServers": {
    "cloud-keepalive": {
      "command": "python",
      "args": ["/full/path/to/cloud-keepalive-mcp/server.py", "--mcp"]
    }
  }
}
```

</details>

---

## 💻 Standalone Mode (No AI Needed)

Don't use an AI assistant? Run CloudKeepAlive directly from your terminal or double-click `run.bat`:

```bash
pip install cloud-keepalive-mcp
cloud-keepalive https://my-backend.onrender.com --duration 4
cloud-keepalive https://api.onrender.com https://web.fly.dev --duration 4   # Keep multiple URLs awake
cloud-keepalive https://my-backend.onrender.com --once   # Quick one-time awake check
```
*(Or clone the repo and double-click `run.bat` on Windows, run `bash run.sh` on Mac/Linux, or run `python server.py https://my-backend.onrender.com --duration 0.5`.)*

- **Auto PC Idle-Sleep Lock:** While running locally, CloudKeepAlive automatically prevents Windows, macOS, and Linux from entering **idle sleep** so pings never stop when you step away (your display can still dim/turn off). Pass `--allow-sleep` to disable.
- **Optional Discord Alerts (`CLOUDKEEPALIVE_DISCORD`):** Set the `CLOUDKEEPALIVE_DISCORD` environment variable to a Discord webhook URL to receive a single alert after 3 consecutive failed pings (and a recovery notice when the deployment comes back up). Run `cloud-keepalive --test-alert` to send one test message. Keep your webhook URL private — never save it inside repo files or commit it to Git.

---

## ☁️ 24/7 Cloud Mode (Runs Even When Your PC Is OFF)

Local stdio/CLI mode stops if your PC shuts down or closes your editor. For **24/7 PC-off pinging**:

### Option A: GitHub Actions (Included)
1. Fork this repo.
2. Add your URL(s) to [`sites.txt`](sites.txt) (or set GitHub Repo Secret/Variable `CLOUDKEEPALIVE_URLS`).
3. Enable [`.github/workflows/keep_alive.yml`](.github/workflows/keep_alive.yml) in the **Actions** tab (runs on a `*/5 * * * *` schedule).

Add a Secret named `CLOUDKEEPALIVE_DISCORD` to get alerts. Cloud mode sends an alert only when 3 tries in a row fail, and has no recovery message.

> **Good to know**
> - GitHub may run the schedule a few minutes late under queue load. This is normal.
> - If the repo has no activity for 60 days, GitHub pauses scheduled workflows. Open the **Actions** tab and click **Enable** again.
> - Render's free plan has about 750 hours per month. Keeping one site awake 24/7 uses about 720 of them.
> - Your site URL is usually not secret. You can store it as a GitHub **Variable** (`vars.CLOUDKEEPALIVE_URLS`) instead of a Secret if you prefer.

### Option B: Cloudflare Worker (Zero Cron Jitter, Free)
1. Paste [`cloudflare-worker.js`](cloudflare-worker.js) into a free Cloudflare Worker.
2. Set `TARGET_URLS` (or `DEFAULT_URLS`) and add a Cron Trigger `*/10 * * * *`.

---

## 📊 Supported Platforms & Sleep Limits

| Platform | Idle Sleep Threshold | Cold-Start Delay | CloudKeepAlive Safe Ping |
| :--- | :--- | :--- | :--- |
| **Render** | approx. **15 minutes** | approx. **30s – 60s** | **Every 10 mins** |
| **Fly.io** | approx. **Auto-stop on idle** (when configured) | approx. **5s – 15s** | **Every 8 mins** |
| **Koyeb** | approx. **15 – 60 minutes** (Scale-to-zero) | approx. **5s – 30s** | **Every 10 mins** |

> Numbers are approximate and may change. Check your platform's docs.
> **Vercel & Glitch note:** Vercel is serverless, so it does not sleep like a server and keep-alive pinging is usually not needed. Glitch discontinued web app hosting in July 2025.

---

## 🛠️ Troubleshooting

| Problem | Fix |
| :--- | :--- |
| `python` is not recognized | Install Python from [python.org](https://python.org) and check **"Add Python to PATH"**, or try `py` (Windows) / `python3` (Mac/Linux). |
| Site still slow on first visit | Pings must start **before** the site sleeps; run an instant warmup right after deploying (or start `cloud-keepalive` before demos). |
| MCP tool does not show in AI app | Verify `uv`/`uvx` is on PATH (or use the full path to `server.py`), then fully restart your IDE or Claude Desktop. |
| GitHub Actions stopped running | GitHub pauses scheduled workflows after 60 days with no repo activity. Open **Actions** → click **Enable workflow**. |
| URL is rejected or unreachable | Ensure the URL starts with `https://` (or `http://`) and opens normally in your browser. |

---

## ⚠️ Limitations & Responsible Use

- **Local stdio / CLI mode:** Pings only run while your computer and editor/terminal are powered on (auto wake-lock prevents *idle* sleep, not manual shutdown or lid-close). Use **Cloud Mode** (GitHub Actions / Cloudflare Worker) for 24/7 uptime when your PC is off.
- **Responsible use:** Only monitor your own or authorized deployments, and respect your hosting provider's monthly free-tier compute limits (e.g., Render's 750 free hours/month) using `--duration` / `duration_hours`.

---

## 📄 License

[MIT](LICENSE)
