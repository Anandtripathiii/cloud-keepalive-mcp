# 🛡️ CloudKeepAlive

> **Universal Anti-Cold-Start & Inbound Traffic Guard** for Render, Fly.io, Glitch, Koyeb, Railway, Vercel, and custom cloud deployments.
> Never let your site sleep or take 60 seconds to cold-boot in front of judges, clients, or evaluators again.

Works **both as an AI Agent MCP Server** (for Cursor, Claude, Antigravity) **AND as a 100% standalone tool for developers without any AI!**

---

## ⚡ The Problem: 15-Minute Cold-Start Delay

Free cloud providers automatically sleep your web services after inactivity:

| Platform | Idle Sleep Threshold | Cold-Start Delay | CloudKeepAlive Safe Ping |
| :--- | :--- | :--- | :--- |
| **Render** | **15 minutes** | **30s – 75s** | **Every 10 mins** |
| **Glitch** | **5 minutes** | **10s – 25s** | **Every 4 mins** |
| **Fly.io** | **10 minutes** (Auto-stop) | **5s – 15s** | **Every 8 mins** |
| **Koyeb** | **15 minutes** (Pause) | **20s – 40s** | **Every 10 mins** |
| **Vercel** | Serverless Cold-Start | **1s – 5s** | **Every 5 mins** |

When someone visits a sleeping site, they face embarrassing 45+ second loading spinners.

---

## 🚀 Choose How You Want To Use It

CloudKeepAlive works for **everyone**, regardless of whether you have an AI assistant or not:

### 🌟 Method 1: If You DON'T Have AI (Standalone Runner)

No AI, no subscriptions, and zero installation required (runs with built-in Python standard library).

#### Option A: On Windows (Double-Click)
1. Clone this repo:
   ```bash
   git clone https://github.com/Anandtripathiii/cloud-keepalive-mcp.git
   cd cloud-keepalive-mcp
   ```
2. Double-click **`run.bat`**.
3. Type your website URL (e.g. `https://my-backend.onrender.com`) and duration. It will automatically protect your site!

#### Option B: Terminal Command (Mac, Linux, Windows)
```bash
python server.py https://my-backend.onrender.com --duration 4
```
* **Auto-Platform Detection**: Automatically recognizes Render (pings every 10m) or Glitch (pings every 4m).
* **Quota Protection (`--duration`)**: Automatically stops after your session (e.g. 4 hours) so you don't waste Render's 750 free monthly hours!

---

### 🤖 Method 2: If You HAVE an AI Assistant (MCP Mode)

Connects to **Google Antigravity, Cursor, Claude Desktop, and Windsurf**.

Add 3 lines to your AI's MCP configuration (`mcp_config.json`):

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

Once added, just tell your AI naturally in chat:
> *"Keep my Render backend `https://my-api.onrender.com` awake for the next 3 hours."*

---

### ☁️ Method 3: 100% Free 24/7 Cloud (Your PC Stays OFF)

Don't want to keep your laptop on?
1. Fork this repository on GitHub.
2. Go to **Settings** $\rightarrow$ **Secrets and variables** $\rightarrow$ **Actions** $\rightarrow$ Add `CLOUDKEEPALIVE_URLS` with your website link.
3. GitHub Actions will automatically ping your site every 10 minutes from GitHub's servers for free 24/7!

---

## 🧰 Architecture & Features

- **Zero Dependencies**: 100% pure Python standard library. No `pip install` required.
- **Language Agnostic**: Works for Node.js, Python, Go, Rust, React, PHP, or static sites without changing your code.
- **Platform Compliant**: Respects free-tier rules by using polite ping intervals and auto-off session timers.
