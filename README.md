# 🛡️ CloudKeepAlive

> **Universal Anti-Cold-Start & Inbound Traffic Guard** for Render, Fly.io, Glitch, Koyeb, Railway, Vercel, and custom cloud deployments.
> Never let your site sleep or take 60 seconds to cold-boot in front of judges, clients, or evaluators again.

Works **as a 24/7 Cloud Pinger (even when your PC is OFF)**, **as an AI Agent MCP Server** (Cursor, Claude, Antigravity), **AND as a standalone CLI tool**!

---

## ⚡ Why Did Pings Stop When My PC Turned Off?

Any script or terminal running on your laptop/PC only runs while your PC is powered on and awake.
To keep your site awake **24/7 even when your PC is shut down**, run the pinger in the **cloud** (for free) using Option A or Option B below!

---

## ☁️ Method 1: 100% Free 24/7 Cloud Mode (Runs When Your PC Is OFF)

### Option A: GitHub Actions (1-Minute Setup, Zero New Accounts)

This repository already includes [`.github/workflows/keep_alive.yml`](.github/workflows/keep_alive.yml), which pings your site every **5 minutes** directly from GitHub's servers (protecting against GitHub cron delays so 15-minute sleep limits like Render never trigger).

1. **Fork or push** this repo to your GitHub account.
2. Add your URL(s) in **either** way:
   - **Easiest (`sites.txt`):** Open [`sites.txt`](sites.txt) on GitHub, paste your public site URL on a new line, and commit.
   - **Private/Secret URLs:** Go to **Repo Settings $\rightarrow$ Secrets and variables $\rightarrow$ Actions $\rightarrow$ New repository secret**, name it `CLOUDKEEPALIVE_URLS`, and paste your URL(s) separated by spaces.
3. Go to the **Actions** tab on GitHub $\rightarrow$ select **CloudKeepAlive 24/7 Pinger** $\rightarrow$ click **Enable workflow** (if prompted) and **Run workflow** once to test!

> **Quota Note:** Public GitHub repositories get **unlimited** free GitHub Actions minutes. Private repositories get **2,000 free minutes/month** (if your repo is private, use Option B below so you never hit Actions limits).

### Option B: Cloudflare Worker (Zero Cron Jitter, 100% Free)

1. Create a free worker in the [Cloudflare Dashboard](https://dash.cloudflare.com/) and paste [`cloudflare-worker.js`](cloudflare-worker.js).
2. Add your URL(s) in `DEFAULT_URLS` (or as an environment variable `TARGET_URLS`).
3. Under **Settings $\rightarrow$ Triggers $\rightarrow$ Cron Triggers**, add `*/10 * * * *`.
4. Runs 24/7 on Cloudflare's edge (100,000 free requests/day) even when your PC is off!

### Option C: Cron-job.org / UptimeRobot (No Code Needed)

1. Create a free account on [cron-job.org](https://cron-job.org) or [UptimeRobot](https://uptimerobot.com).
2. Paste your Render/Fly/Glitch URL and set the interval to **10 minutes** (or **5 minutes** for Glitch).

---

## 💻 Method 2: Local Runner (While Your PC Is On — No AI Needed)

Great for active coding sessions or live demos from your laptop with **automatic PC idle-sleep prevention** and quota shutoff:

- **Auto Wake-Lock (Built-in):** While CloudKeepAlive is running, it automatically stops your computer (Windows, macOS, or Linux) from going to **idle sleep** so pings never pause if you step away — while still allowing your screen to dim or turn off! Once your session ends or you press `Ctrl+C`, normal sleep settings are restored automatically. (Pass `--allow-sleep` if you want to disable this.)

#### Windows (Double-Click)
1. Clone this repo:
   ```bash
   git clone https://github.com/Anandtripathiii/cloud-keepalive-mcp.git
   cd cloud-keepalive-mcp
   ```
2. Double-click **`run.bat`**, enter your URL (or comma-separated URLs) and hours (e.g. `4`), and it protects your site for that session.

#### Terminal Command (Mac, Linux, Windows)
```bash
python server.py https://my-backend.onrender.com --duration 4
```

---

## 🤖 Method 3: AI Assistant MCP Mode (Cursor, Claude, Antigravity)

Connects to **Google Antigravity, Cursor, Claude Desktop, and Windsurf** (works with GPT, Gemini, Claude, DeepSeek).

Add this to your AI's MCP configuration (`mcp_config.json`):

```json
{
  "mcpServers": {
    "cloud-keepalive": {
      "command": "python",
      "args": ["path/to/cloud-keepalive-mcp/server.py"]
    }
  }
}
```

Then ask your AI in chat:
- *"Keep my Render backend `https://my-api.onrender.com` awake for the next 3 hours."*
- *"Generate my 24/7 cloud config so it stays awake when my PC is off."*

---

## 📊 Supported Platforms & Sleep Limits

| Platform | Idle Sleep Threshold | Cold-Start Delay | CloudKeepAlive Safe Ping |
| :--- | :--- | :--- | :--- |
| **Render** | **15 minutes** | **30s – 75s** | **Every 5–10 mins** |
| **Glitch** | **5 minutes** | **10s – 25s** | **Every 4 mins** |
| **Fly.io** | **10 minutes** (Auto-stop) | **5s – 15s** | **Every 8 mins** |
| **Koyeb** | **15 minutes** (Pause) | **20s – 40s** | **Every 10 mins** |
| **Vercel** | Serverless Cold-Start | **1s – 5s** | **Every 5 mins** |
