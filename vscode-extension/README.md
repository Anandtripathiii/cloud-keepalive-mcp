# CloudKeepAlive MCP (VS Code Extension)

**Built by [Anand Tripathi (@Anandtripathiii)](https://github.com/Anandtripathiii/cloud-keepalive-mcp)**

Keep your **Render, Fly.io, Glitch, Koyeb, Railway, and Vercel** deployments awake directly from VS Code Copilot & AI agents — with automatic platform detection, free-tier quota timers (`duration_hours`), and host PC idle-sleep prevention.

## Included MCP Tools

- `keepalive_watch` — Guard any deployment URL against idle sleep and cold starts.
- `keepalive_status` — Inspect live HTTP status, latency (ms), and next ping timers.
- `keepalive_warmup` — Immediately wake up one or all deployments before a demo.
- `keepalive_unwatch` — Stop watching a deployment.
- `detect_platform` — Detect hosting platform sleep thresholds and safe ping intervals.
- `keepalive_cloud_config` — Export 24/7 PC-off config (GitHub Actions `sites.txt` & Cloudflare Worker).

## Usage

Once installed, open Copilot Chat in Agent mode and ask:

> *"Keep my Render backend `https://my-api.onrender.com` awake for the next 3 hours."*
