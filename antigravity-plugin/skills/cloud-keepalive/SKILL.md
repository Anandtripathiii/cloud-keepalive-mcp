---
name: cloud-keepalive
description: >-
  Keep Render, Fly.io, Glitch, Koyeb, Railway, and Vercel deployments awake
  and free of cold starts using CloudKeepAlive MCP tools while respecting
  free-tier quotas and preventing host PC idle sleep.
---

# CloudKeepAlive Skill

Use the bundled `cloud-keepalive` MCP tools whenever the user wants to prevent
inactivity sleep or cold-start delays on cloud-hosted websites and APIs.

## Recommended Workflow

1. **Inspect / Auto-Detect (`detect_platform`)**:
   - Check the URL's hosting provider and idle sleep threshold (e.g., 15 min on Render, 5 min on Glitch).
2. **Watch with Quota Protection (`keepalive_watch`)**:
   - Always ask or infer an appropriate `duration_hours` (such as `2`–`4` hours for coding/demo sessions) unless the user asks for continuous monitoring, so free-tier monthly hours (like Render's 750h limit) are protected.
   - `prevent_pc_sleep` defaults to `true` so the user's computer does not pause pings due to idle sleep.
3. **Instant Pre-Warm (`keepalive_warmup`)**:
   - Trigger an immediate warmup ping right before live demos, testing, or judge evaluations.
4. **24/7 PC-Off Setup (`keepalive_cloud_config`)**:
   - When the user needs pinging even while their computer is powered off, generate the ready-to-use GitHub Actions `sites.txt` or Cloudflare Worker configuration.
