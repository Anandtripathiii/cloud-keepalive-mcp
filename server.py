"""
CloudKeepAlive MCP Server
=========================
A universal Model Context Protocol (MCP) server that keeps ANY web service awake
and prevents cold-start latency across Render, Fly.io, Glitch, Koyeb, Railway, Vercel,
and custom cloud deployments.

Works for ANY language, ANY framework, and ANY platform.
Compatible with Antigravity, Claude Desktop, Cursor, and all MCP-compliant agents.
Requires ZERO external pip packages (uses Python Standard Library only).
"""

import os
import re
import sys
import json
import time
import uuid
import atexit
import ctypes
import shutil
import subprocess
import threading
import urllib.request
import urllib.error
from urllib.parse import urlparse
from datetime import datetime

# Configure UTF-8 for IO
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_FILE = os.path.join(BASE_DIR, "watched_sites.json")
OK, FAIL, WARN, INFO = "[ OK ]", "[FAIL]", "[ !! ]", "[ .. ]"
FAILURE_ALERT_THRESHOLD = 3


def log_debug(msg: str):
    """Logs exclusively to stderr so stdout is never corrupted for JSON-RPC."""
    sys.stderr.write(f"[{datetime.now().strftime('%H:%M:%S')}] [CloudKeepAlive MCP] {msg}\n")
    sys.stderr.flush()


# Known platform inactivity thresholds
PLATFORM_PRESETS = {
    "render": {
        "name": "Render",
        "domain": "onrender.com",
        "idle_sleep_min": 15,
        "recommended_interval_min": 10,
        "note": "Render free tier sleeps after 15 minutes of zero inbound HTTP traffic.",
    },
    "glitch": {
        "name": "Glitch",
        "domain": "glitch.me",
        "idle_sleep_min": 5,
        "recommended_interval_min": 4,
        "note": "Glitch instances sleep after 5 minutes of inactivity.",
    },
    "flyio": {
        "name": "Fly.io",
        "domain": "fly.dev",
        "idle_sleep_min": 10,
        "recommended_interval_min": 8,
        "note": "Fly.io auto-stops machines when idle.",
    },
    "koyeb": {
        "name": "Koyeb",
        "domain": "koyeb.app",
        "idle_sleep_min": 15,
        "recommended_interval_min": 10,
        "note": "Koyeb free instances pause on inactivity.",
    },
    "railway": {
        "name": "Railway",
        "domain": "railway.app",
        "idle_sleep_min": 15,
        "recommended_interval_min": 10,
        "note": "Railway services subject to sleep or execution limits.",
    },
    "vercel": {
        "name": "Vercel",
        "domain": "vercel.app",
        "idle_sleep_min": 10,
        "recommended_interval_min": 5,
        "note": "Serverless edge cold-start prevention.",
    },
    "custom": {
        "name": "Custom Cloud / Self-Hosted",
        "domain": "",
        "idle_sleep_min": 15,
        "recommended_interval_min": 10,
        "note": "Generic HTTP endpoint keep-alive.",
    },
}


def detect_platform_info(url: str) -> dict:
    url_lower = url.lower()
    for key, preset in PLATFORM_PRESETS.items():
        if preset["domain"] and preset["domain"] in url_lower:
            return {"platform_key": key, **preset}
    return {"platform_key": "custom", **PLATFORM_PRESETS["custom"]}


def execute_http_ping(url: str, timeout: int = 90) -> dict:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    start = time.time()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) CloudKeepAlive-MCP/1.0 (Inbound-Traffic-Keeper)",
            "Accept": "*/*",
        },
    )

    result = {
        "url": url,
        "status": None,
        "latency_ms": 0.0,
        "success": False,
        "cold_start_detected": False,
        "error": None,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            latency = (time.time() - start) * 1000
            result["latency_ms"] = round(latency, 1)
            result["status"] = res.status
            result["success"] = True
            if latency >= 12000:
                result["cold_start_detected"] = True
    except urllib.error.HTTPError as e:
        latency = (time.time() - start) * 1000
        result["latency_ms"] = round(latency, 1)
        result["status"] = e.code
        # HTTP errors still hit the server through Render/Fly's edge router, resetting the idle sleep timer!
        result["success"] = True
        result["error"] = f"HTTP {e.code}"
        if latency >= 12000:
            result["cold_start_detected"] = True
    except urllib.error.URLError as e:
        latency = (time.time() - start) * 1000
        result["latency_ms"] = round(latency, 1)
        result["success"] = False
        result["error"] = str(e.reason)
    except Exception as e:
        latency = (time.time() - start) * 1000
        result["latency_ms"] = round(latency, 1)
        result["success"] = False
        result["error"] = str(e)

    return result


def send_discord_alert(webhook_url: str, text: str) -> bool:
    """Send an optional alert to a Discord webhook using Python standard library only."""
    if not webhook_url or not webhook_url.startswith(("http://", "https://")):
        return False

    payload = json.dumps({"content": text}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "CloudKeepAlive-MCP/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            return 200 <= res.status < 300
    except urllib.error.HTTPError as e:
        log_debug(f"Failed to send Discord alert: HTTP {e.code}")
        return False
    except Exception as e:
        log_debug(f"Failed to send Discord alert: {type(e).__name__}")
        return False


class FailureAlertTracker:
    """Tracks consecutive ping failures per URL and triggers once at threshold until recovery."""

    def __init__(self, threshold: int = FAILURE_ALERT_THRESHOLD):
        self.threshold = threshold
        self.consecutive_failures = {}
        self.alerted = set()

    def record(self, url: str, res: dict, webhook_url: str = "") -> str:
        if res.get("success"):
            was_alerted = url in self.alerted
            self.consecutive_failures[url] = 0
            if was_alerted:
                self.alerted.discard(url)
                if webhook_url:
                    send_discord_alert(
                        webhook_url,
                        f"{OK} CloudKeepAlive Recovery: {url} is back online (HTTP {res.get('status')}).",
                    )
                return "recovered"
            return ""

        count = self.consecutive_failures.get(url, 0) + 1
        self.consecutive_failures[url] = count
        if count >= self.threshold and url not in self.alerted:
            self.alerted.add(url)
            if webhook_url:
                send_discord_alert(
                    webhook_url,
                    f"{WARN} CloudKeepAlive Alert: {url} failed {count} consecutive pings "
                    f"(last error: {res.get('error')}).",
                )
            return "alerted"
        return ""


class SleepInhibitor:
    """Prevents the host PC from entering idle sleep while keep-alive watches are active.

    Allows the display/monitor to turn off normally; only blocks system idle sleep
    so background keep-alive pings continue uninterrupted.
    """

    ES_CONTINUOUS = 0x80000000
    ES_SYSTEM_REQUIRED = 0x00000001

    def __init__(self):
        self.active = False
        self._proc = None

    def acquire(self) -> bool:
        if self.active:
            return True
        try:
            if sys.platform == "win32":
                res = ctypes.windll.kernel32.SetThreadExecutionState(
                    self.ES_CONTINUOUS | self.ES_SYSTEM_REQUIRED
                )
                if res != 0:
                    self.active = True
                    return True
            elif sys.platform == "darwin":
                if shutil.which("caffeinate"):
                    self._proc = subprocess.Popen(
                        ["caffeinate", "-i", "-w", str(os.getpid())],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    self.active = True
                    return True
            elif sys.platform.startswith("linux"):
                if shutil.which("systemd-inhibit"):
                    self._proc = subprocess.Popen(
                        [
                            "systemd-inhibit",
                            "--what=idle",
                            "--who=CloudKeepAlive",
                            "--why=Keeping cloud deployments awake",
                            "--mode=block",
                            "cat",
                        ],
                        stdin=subprocess.PIPE,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                    self.active = True
                    return True
        except Exception as e:
            log_debug(f"Could not acquire PC idle-sleep lock: {e}")
        return False

    def release(self):
        if not self.active:
            return
        try:
            if sys.platform == "win32":
                ctypes.windll.kernel32.SetThreadExecutionState(self.ES_CONTINUOUS)
            elif self._proc is not None:
                if self._proc.stdin:
                    try:
                        self._proc.stdin.close()
                    except Exception:
                        pass
                self._proc.terminate()
                try:
                    self._proc.wait(timeout=2)
                except Exception:
                    self._proc.kill()
                self._proc = None
        except Exception as e:
            log_debug(f"Error releasing PC idle-sleep lock: {e}")
        finally:
            self.active = False

    def sync(self, should_be_active: bool):
        if should_be_active and not self.active:
            if self.acquire():
                log_debug("PC idle-sleep prevention ENABLED while watches are active.")
        elif not should_be_active and self.active:
            self.release()
            log_debug("PC idle-sleep prevention RELEASED (no active watches).")


class KeepAliveManager:
    """Manages active watches and periodic ping worker thread."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.lock = threading.Lock()
        self.sites = self._load()
        self.inhibitor = SleepInhibitor()
        atexit.register(self.inhibitor.release)
        self.running = True
        self.worker_thread = threading.Thread(target=self._run_loop, daemon=True)
        self.worker_thread.start()

    def _load(self) -> dict:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                log_debug(f"Failed to load storage: {e}")
        return {}

    def _save(self):
        with self.lock:
            try:
                with open(self.filepath, "w", encoding="utf-8") as f:
                    json.dump(self.sites, f, indent=2)
            except Exception as e:
                log_debug(f"Failed to save storage: {e}")

    def add_watch(
        self,
        url: str,
        interval_min: int = None,
        label: str = None,
        duration_hours: float = None,
        prevent_pc_sleep: bool = True,
    ) -> dict:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        plat = detect_platform_info(url)
        interval = interval_min or plat["recommended_interval_min"]
        label = label or urlparse(url).netloc
        expires_at = (time.time() + (duration_hours * 3600)) if duration_hours else None

        with self.lock:
            self.sites[url] = {
                "url": url,
                "label": label,
                "platform": plat["name"],
                "interval_min": interval,
                "duration_hours": duration_hours,
                "expires_at": expires_at,
                "prevent_pc_sleep": bool(prevent_pc_sleep),
                "next_ping": time.time(),
                "last_ping": None,
                "last_status": None,
                "last_latency_ms": None,
                "state": "pending",
                "cold_starts_prevented": 0,
            }
        self._save()

        # Trigger immediate warmup
        initial_res = execute_http_ping(url)
        with self.lock:
            if url in self.sites:
                s = self.sites[url]
                s["last_ping"] = initial_res["timestamp"]
                s["last_status"] = initial_res["status"]
                s["last_latency_ms"] = initial_res["latency_ms"]
                s["state"] = "awake" if initial_res["success"] else "down"
                s["next_ping"] = time.time() + (interval * 60)
                if initial_res["cold_start_detected"]:
                    s["cold_starts_prevented"] += 1
        self._save()

        duration_desc = f"for {duration_hours} hour(s) (Quota Protection Active)" if duration_hours else "continuously"
        return {
            "url": url,
            "label": label,
            "platform": plat["name"],
            "interval_min": interval,
            "duration": duration_desc,
            "initial_ping": initial_res,
        }

    def remove_watch(self, url: str) -> bool:
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        removed = False
        with self.lock:
            if url in self.sites:
                del self.sites[url]
                removed = True
        if removed:
            self._save()
        return removed

    def get_all_status(self) -> list:
        now = time.time()
        with self.lock:
            res = []
            for url, data in self.sites.items():
                copy_data = dict(data)
                remaining_sec = max(0, int(copy_data.get("next_ping", now) - now))
                copy_data["next_ping_in_minutes"] = round(remaining_sec / 60, 1)
                res.append(copy_data)
            return res

    def warmup(self, url: str = None) -> list:
        targets = []
        if url:
            if not url.startswith(("http://", "https://")):
                url = "https://" + url
            targets.append(url)
        else:
            with self.lock:
                targets = list(self.sites.keys())

        results = []
        for target in targets:
            res = execute_http_ping(target)
            with self.lock:
                if target in self.sites:
                    s = self.sites[target]
                    s["last_ping"] = res["timestamp"]
                    s["last_status"] = res["status"]
                    s["last_latency_ms"] = res["latency_ms"]
                    s["state"] = "awake" if res["success"] else "down"
                    s["next_ping"] = time.time() + (s["interval_min"] * 60)
                    if res["cold_start_detected"]:
                        s["cold_starts_prevented"] += 1
            results.append(res)
        self._save()
        return results

    def _run_loop(self):
        try:
            while self.running:
                try:
                    now = time.time()
                    to_ping = []
                    expired = []
                    should_prevent_sleep = False
                    with self.lock:
                        for url, site in self.sites.items():
                            # Check quota duration expiration
                            exp = site.get("expires_at")
                            if exp and now >= exp:
                                expired.append(url)
                                continue

                            if site.get("prevent_pc_sleep", True):
                                should_prevent_sleep = True

                            if now >= site.get("next_ping", 0):
                                to_ping.append((url, site["interval_min"]))

                    # Sync OS idle-sleep prevention on this worker thread
                    self.inhibitor.sync(should_prevent_sleep)

                    # Auto-remove expired watches to save quota
                    for exp_url in expired:
                        log_debug(f"Quota protection: Watch expired for {exp_url}. Stopping keep-alive.")
                        self.remove_watch(exp_url)

                    for url, interval_min in to_ping:
                        # Update next ping immediately
                        with self.lock:
                            if url in self.sites:
                                self.sites[url]["next_ping"] = time.time() + (interval_min * 60)

                        # Execute ping in background thread
                        def _do_ping(target_url, int_min):
                            res = execute_http_ping(target_url)
                            log_debug(f"Keep-Alive ping to {target_url} -> Status: {res['status']}, Latency: {res['latency_ms']}ms")
                            with self.lock:
                                if target_url in self.sites:
                                    s = self.sites[target_url]
                                    s["last_ping"] = res["timestamp"]
                                    s["last_status"] = res["status"]
                                    s["last_latency_ms"] = res["latency_ms"]
                                    s["state"] = "awake" if res["success"] else "down"
                                    s["next_ping"] = time.time() + (int_min * 60)
                                    if res["cold_start_detected"]:
                                        s["cold_starts_prevented"] += 1
                            self._save()

                        threading.Thread(target=_do_ping, args=(url, interval_min), daemon=True).start()

                except Exception as e:
                    log_debug(f"Loop error: {e}")

                time.sleep(1)
        finally:
            self.inhibitor.release()


manager = KeepAliveManager(STORAGE_FILE)

# Available MCP Tools Definition
MCP_TOOLS = [
    {
        "name": "keepalive_watch",
        "description": "Start background keep-alive monitoring for any deployment URL (Render, Fly.io, Glitch, Koyeb, Railway, Vercel, or custom API). Prevents the 15-minute inactivity spin-down while respecting free-tier compute quota rules.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The full HTTP/HTTPS URL of the deployment to keep awake.",
                },
                "duration_hours": {
                    "type": "number",
                    "description": "Optional number of hours to keep awake (e.g. 2 for a 2-hour coding session, 4 for a hackathon demo, or omit for continuous). Protects free-tier monthly hours from being exhausted.",
                },
                "interval_minutes": {
                    "type": "integer",
                    "description": "Optional ping interval in minutes. If omitted, the optimal platform interval is auto-detected (e.g. 10m for Render, 4m for Glitch).",
                },
                "label": {
                    "type": "string",
                    "description": "Optional friendly name for this deployment (e.g. 'Backend API', 'Personal Portfolio').",
                },
                "prevent_pc_sleep": {
                    "type": "boolean",
                    "description": "Prevent the host computer from going into idle sleep while watching this site (default: true). Screen/display can still turn off normally.",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "keepalive_status",
        "description": "Check real-time health, quota expiration timers, and keep-alive status of all watched deployments, including response times, cold-start metrics, and next scheduled ping.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "keepalive_warmup",
        "description": "Immediately send an instant warmup ping to one or all watched deployments before user presentations, testing, or visits to eliminate cold-start delay.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Optional specific URL to warm up. If omitted, all watched deployments are warmed up concurrently.",
                },
            },
        },
    },
    {
        "name": "keepalive_unwatch",
        "description": "Stop keep-alive monitoring for a specific deployment URL.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The deployment URL to remove from monitoring.",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "detect_platform",
        "description": "Inspect any URL to detect its hosting platform (Render, Fly.io, Glitch, etc.), determine its idle sleep threshold, and recommend the safest keep-alive settings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to inspect.",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "keepalive_cloud_config",
        "description": "Generate ready-to-use 24/7 cloud configuration (GitHub Actions sites.txt, Repo Secret, and Cloudflare Worker snippet) so deployments stay awake even when the user's PC is turned off.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of URLs to include. Defaults to all currently watched URLs.",
                },
            },
        },
    },
]


def handle_tool_call(tool_name: str, arguments: dict) -> dict:
    if tool_name == "detect_platform":
        url = arguments.get("url", "")
        info = detect_platform_info(url)
        return {
            "platform": info["name"],
            "idle_sleep_threshold": f"{info['idle_sleep_min']} minutes",
            "recommended_ping_interval": f"Every {info['recommended_interval_min']} minutes",
            "note": info["note"],
        }

    elif tool_name == "keepalive_watch":
        url = arguments.get("url", "")
        interval = arguments.get("interval_minutes")
        duration = arguments.get("duration_hours")
        label = arguments.get("label")
        prevent_pc_sleep = arguments.get("prevent_pc_sleep", True)
        watch_info = manager.add_watch(
            url,
            interval_min=interval,
            label=label,
            duration_hours=duration,
            prevent_pc_sleep=prevent_pc_sleep,
        )
        init = watch_info["initial_ping"]
        status_msg = f"HTTP {init['status']}" if init["status"] else "Failed"
        cold_msg = " [Cold start detected on first ping - now warm!]" if init["cold_start_detected"] else ""
        return {
            "message": f"Successfully activated keep-alive watch for {watch_info['label']} ({watch_info['url']}) {watch_info['duration']}.",
            "platform": watch_info["platform"],
            "ping_interval": f"Every {watch_info['interval_min']} minutes",
            "pc_idle_sleep_prevented": bool(prevent_pc_sleep),
            "initial_warmup": f"{status_msg} (Latency: {init['latency_ms']}ms){cold_msg}",
            "status": "AWAKE & GUARDED",
        }

    elif tool_name == "keepalive_status":
        statuses = manager.get_all_status()
        if not statuses:
            return {
                "watched_deployments_count": 0,
                "pc_idle_sleep_prevented": manager.inhibitor.active,
                "message": "No deployments are currently being watched. Use keepalive_watch to add one.",
            }
        return {
            "watched_deployments_count": len(statuses),
            "pc_idle_sleep_prevented": manager.inhibitor.active,
            "deployments": statuses,
        }

    elif tool_name == "keepalive_warmup":
        url = arguments.get("url")
        results = manager.warmup(url)
        return {
            "message": f"Warmup completed for {len(results)} deployment(s).",
            "results": results,
        }

    elif tool_name == "keepalive_unwatch":
        url = arguments.get("url", "")
        removed = manager.remove_watch(url)
        if removed:
            return {"message": f"Removed keep-alive watch for {url}."}
        return {"error": f"URL {url} was not found in the watched list."}

    elif tool_name == "keepalive_cloud_config":
        urls = arguments.get("urls") or [s["url"] for s in manager.get_all_status()]
        normalized = [u if u.startswith(("http://", "https://")) else f"https://{u}" for u in urls if u]
        if not normalized:
            normalized = ["https://your-app.onrender.com"]
        return {
            "note": "Local terminal/MCP processes stop when your PC turns off. Use any of these cloud options for 24/7 PC-off pinging.",
            "github_actions_sites_txt": "\n".join(normalized),
            "github_secret_CLOUDKEEPALIVE_URLS": " ".join(normalized),
            "cloudflare_worker_DEFAULT_URLS": normalized,
            "cron_schedule_recommended": "*/5 * * * * (GitHub Actions) or */10 * * * * (Cloudflare Worker / cron-job.org)",
        }

    else:
        raise ValueError(f"Unknown tool: {tool_name}")


def send_json_rpc_response(res: dict):
    body = json.dumps(res)
    # Output newline-delimited JSON
    sys.stdout.write(body + "\n")
    sys.stdout.flush()


def run_mcp_server():
    log_debug("CloudKeepAlive MCP Server starting on stdio transport...")

    try:
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break

                line = line.strip()
                if not line:
                    continue

                # Support Content-Length header framing if present
                if line.startswith("Content-Length:"):
                    length = int(line.split(":")[1].strip())
                    # Read empty line separator
                    sys.stdin.readline()
                    raw_body = sys.stdin.read(length)
                    req = json.loads(raw_body)
                else:
                    req = json.loads(line)

                req_id = req.get("id")
                method = req.get("method")
                params = req.get("params", {})

                # MCP Protocol Handshake
                if method == "initialize":
                    send_json_rpc_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {
                                "tools": {}
                            },
                            "serverInfo": {
                                "name": "cloud-keepalive-mcp",
                                "version": "1.0.4",
                            },
                        },
                    })
                elif method == "notifications/initialized":
                    log_debug("MCP client initialized notification received.")

                elif method == "tools/list":
                    send_json_rpc_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "tools": MCP_TOOLS
                        },
                    })

                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    try:
                        output = handle_tool_call(tool_name, arguments)
                        send_json_rpc_response({
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "result": {
                                "content": [
                                    {
                                        "type": "text",
                                        "text": json.dumps(output, indent=2),
                                    }
                                ]
                            },
                        })
                    except Exception as e:
                        send_json_rpc_response({
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {
                                "code": -32000,
                                "message": str(e),
                            },
                        })

                elif method == "ping":
                    send_json_rpc_response({"jsonrpc": "2.0", "id": req_id, "result": {}})

                else:
                    if req_id is not None:
                        send_json_rpc_response({
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {"code": -32601, "message": f"Method {method} not found"},
                        })

            except (KeyboardInterrupt, SystemExit):
                break
            except Exception as e:
                log_debug(f"Unhandled error in stdio listener: {e}")
    finally:
        manager.inhibitor.release()


def parse_duration(text) -> int:
    """Parse '90s', '30m', '4h', '2d' into seconds. Plain numbers mean hours."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([smhd]?)", str(text).strip().lower())
    if not m:
        raise ValueError("Invalid duration. Use a number with s, m, h or d. Examples: 90s, 30m, 4h, 2d")
    value, unit = float(m.group(1)), m.group(2) or "h"
    secs = value * {"s": 1, "m": 60, "h": 3600, "d": 86400}[unit]
    return int(round(secs)) if secs >= 1 or secs == 0 else 1


def fmt(seconds: float) -> str:
    """Format seconds adaptively: 'MMm SSs', 'Hh MMm SSs', or 'Dd HHh MMm SSs'."""
    total = max(0, int(seconds))
    d, rem = divmod(total, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    if d:
        return f"{d}d {h:02d}h {m:02d}m {s:02d}s"
    if h:
        return f"{h}h {m:02d}m {s:02d}s"
    return f"{m:02d}m {s:02d}s"


def wait_with_timer(interval_sec: float, started_at: float, expires_at: float = None):
    """Sleep in 1-second steps and redraw one live countdown line when attached to a TTY."""
    live = sys.stdout.isatty()
    next_at = time.time() + interval_sec
    try:
        while True:
            now = time.time()
            target_end = min(next_at, expires_at) if expires_at is not None else next_at
            rem = target_end - now
            if rem <= 0:
                break

            if live:
                next_str = fmt(next_at - now)
                run_str = fmt(now - started_at)
                stops_str = fmt(expires_at - now) if expires_at is not None else "continuous"
                line = f"{INFO} next ping in {next_str} | running {run_str} | stops in {stops_str}"
                sys.stdout.write("\r" + line[:79].ljust(79))
                sys.stdout.flush()

            time.sleep(min(1.0, rem))
    finally:
        if live:
            sys.stdout.write("\r" + " " * 79 + "\r")
            sys.stdout.flush()


def format_cli_status_line(
    url: str,
    res: dict,
    interval_min: int,
    expires_at: float = None,
    show_url: bool = False,
) -> str:
    """Format a single concise live status line for CLI output."""
    secs = res["latency_ms"] / 1000.0
    now_str = datetime.now().strftime("%H:%M:%S")
    parsed = urlparse(url)
    target_tag = parsed.netloc + (parsed.path if parsed.path not in ("", "/") else "")
    prefix = f"[{target_tag or url}] " if show_url else ""

    if res["success"]:
        icon = OK
        cold = " [COLD BOOT WOKE UP!]" if res["cold_start_detected"] else ""
        result_part = f"ping OK ({res['status']}, {secs:.1f}s){cold}"
    else:
        icon = FAIL
        result_part = (
            f"ping FAILED ({res['error']}, {secs:.1f}s)"
            " - Check URL (must start with https://) or verify site is up"
        )

    if expires_at is not None:
        stops_part = f"stops in {fmt(expires_at - time.time())}"
    else:
        stops_part = "continuous (Ctrl+C to stop)"

    return f"{icon} {now_str}  {prefix}{result_part} | next in {fmt(interval_min * 60)} | {stops_part}"


def run_once_check(urls: list = None) -> int:
    """Ping URL(s) once, report whether awake or waking from sleep, and exit."""
    if not urls:
        try:
            raw_url = input("Enter deployment URL to check (e.g. https://my-app.onrender.com): ").strip()
            if not raw_url:
                print("Error: URL cannot be empty.")
                return 1
            urls = [u.strip() for u in raw_url.split(",") if u.strip()]
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            return 1

    all_ok = True
    for url in urls:
        res = execute_http_ping(url)
        secs = res["latency_ms"] / 1000.0
        if res["success"] and (res["cold_start_detected"] or secs >= 10.0):
            print(
                f"{WARN} {res['url']} answered (HTTP {res['status']}, {secs:.1f}s)"
                " - slow reply suggests it was sleeping (now warm).",
                flush=True,
            )
        elif res["success"]:
            print(f"{OK} {res['url']} is awake (HTTP {res['status']}, {secs:.1f}s).", flush=True)
        else:
            all_ok = False
            print(
                f"{FAIL} {res['url']} failed ({res['error']}, {secs:.1f}s)"
                " - check the URL (must start with https://) or verify the site is running.",
                flush=True,
            )
    return 0 if all_ok else 1


def run_test_alert() -> int:
    """Send one test Discord webhook alert using CLOUDKEEPALIVE_DISCORD and exit."""
    discord_webhook = os.environ.get("CLOUDKEEPALIVE_DISCORD", "").strip()
    if not discord_webhook:
        print(
            f"{FAIL} CLOUDKEEPALIVE_DISCORD environment variable is not set."
            " Set it and run again with --test-alert.",
            flush=True,
        )
        return 1

    sent = send_discord_alert(
        discord_webhook,
        f"{OK} CloudKeepAlive Test Alert: Discord webhook notification is configured and working.",
    )
    if sent:
        print(f"{OK} Test Discord alert sent successfully.", flush=True)
        return 0

    print(f"{FAIL} Could not send test Discord alert (check CLOUDKEEPALIVE_DISCORD and network).", flush=True)
    return 1


def run_workflow_mode(
    urls: list,
    retry_delay_sec: int = 20,
    threshold: int = FAILURE_ALERT_THRESHOLD,
) -> int:
    """Single-run GitHub Actions workflow check: retry failed pings and alert only if all fail."""
    if not urls:
        print("No URLs provided for workflow mode.", flush=True)
        return 0

    discord_webhook = os.environ.get("CLOUDKEEPALIVE_DISCORD", "").strip()
    if discord_webhook:
        print(f"{INFO} Discord alerts enabled via CLOUDKEEPALIVE_DISCORD (threshold: {threshold} failed tries).", flush=True)

    for url in urls:
        print("-" * 40, flush=True)
        print(f"Sending keep-alive ping to: {url}", flush=True)
        last_res = None
        succeeded = False

        for attempt in range(1, threshold + 1):
            last_res = execute_http_ping(url)
            secs = last_res["latency_ms"] / 1000.0
            if last_res["success"]:
                print(
                    f"{OK} {url} responded (HTTP {last_res['status']}, {secs:.1f}s) on attempt {attempt}/{threshold}.",
                    flush=True,
                )
                succeeded = True
                break

            print(
                f"{FAIL} {url} failed attempt {attempt}/{threshold} ({last_res['error']}, {secs:.1f}s).",
                flush=True,
            )
            if attempt < threshold and retry_delay_sec > 0:
                print(f"{INFO} Retrying in {retry_delay_sec}s...", flush=True)
                time.sleep(retry_delay_sec)

        if not succeeded and discord_webhook and last_res is not None:
            sent = send_discord_alert(
                discord_webhook,
                f"{WARN} CloudKeepAlive Cloud Alert: {url} failed {threshold} attempts in a row "
                f"(last error: {last_res.get('error')}).",
            )
            if sent:
                print(f"  [Alert] Sent Discord failure alert for {url}.", flush=True)

    return 0


def run_cli_mode(
    urls: list = None,
    duration_hours: float = None,
    interval_min: int = None,
    allow_sleep: bool = False,
    duration_sec: int = None,
):
    """Standalone CLI runner for humans using free tools or without AI."""
    print("\n" + "=" * 65)
    print(" CLOUDKEEPALIVE - Standalone Keep-Alive & Anti-Cold-Start Guard")
    print(" (Zero-setup keep-alive for Render, Fly.io, Glitch, Koyeb, etc.)")
    print("=" * 65 + "\n")

    if not urls:
        try:
            raw_url = input("Enter your deployment URL (e.g. https://my-app.onrender.com): ").strip()
            if not raw_url:
                print("Error: URL cannot be empty.")
                return
            urls = [u.strip() for u in raw_url.split(",") if u.strip()]
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            return

    if duration_sec is None and duration_hours is not None:
        duration_sec = parse_duration(duration_hours)

    if duration_sec is None:
        try:
            raw_dur = input("Keep awake duration (e.g. 90s, 30m, 4h, 2d, or 'all') [default: 4h]: ").strip()
            if raw_dur.lower() in ("all", "unlimited", "0"):
                duration_sec = 0
            elif raw_dur:
                duration_sec = parse_duration(raw_dur)
            else:
                duration_sec = 4 * 3600
        except (ValueError, KeyboardInterrupt, EOFError):
            duration_sec = 4 * 3600

    inhibitor = SleepInhibitor()
    wake_locked = False if allow_sleep else inhibitor.acquire()
    discord_webhook = os.environ.get("CLOUDKEEPALIVE_DISCORD", "").strip()
    alert_tracker = FailureAlertTracker(threshold=FAILURE_ALERT_THRESHOLD)

    print("\n" + "-" * 65)
    for url in urls:
        plat = detect_platform_info(url)
        int_m = interval_min or plat["recommended_interval_min"]
        dur_str = fmt(duration_sec) if duration_sec else "Continuous (24/7)"
        print(f" Target   : {url}")
        print(f" Platform : {plat['name']} (Idle sleep threshold: {plat['idle_sleep_min']}m)")
        print(f" Interval : Every {int_m} minutes")
        print(f" Duration : {dur_str} (Quota Protection Active)")
    if wake_locked:
        print(" PC Sleep : Prevented while running (display can still dim/turn off)")
    elif allow_sleep:
        print(" PC Sleep : Allowed (--allow-sleep enabled)")
    else:
        print(" PC Sleep : OS wake-lock unavailable on this platform")
    if discord_webhook:
        print(" Alerts   : Discord enabled via CLOUDKEEPALIVE_DISCORD (after 3 failed pings)")
    print("-" * 65 + "\n")

    start_time = time.time()
    expires_at = (start_time + duration_sec) if duration_sec else None
    ping_count = 0

    try:
        while True:
            now = time.time()
            if expires_at and now >= expires_at:
                print("\n" + "=" * 65)
                print(f" [Quota Guard] Completed {fmt(duration_sec)} session!")
                print(" Your site was kept awake without wasting monthly free-tier hours.")
                print("=" * 65 + "\n")
                break

            ping_count += 1
            sleep_min = interval_min or min(detect_platform_info(u)["recommended_interval_min"] for u in urls)
            for url in urls:
                res = execute_http_ping(url)
                print(
                    format_cli_status_line(
                        url,
                        res,
                        interval_min=sleep_min,
                        expires_at=expires_at,
                        show_url=(len(urls) > 1),
                    ),
                    flush=True,
                )
                alert_event = alert_tracker.record(url, res, discord_webhook)
                if alert_event == "alerted" and discord_webhook:
                    print(f"  [Alert] Sent Discord failure alert for {url}.", flush=True)
                elif alert_event == "recovered" and discord_webhook:
                    print(f"  [Alert] Sent Discord recovery notice for {url}.", flush=True)

            # Calculate wait duration and show live 1-second countdown if interactive TTY
            sleep_sec = sleep_min * 60
            if expires_at is not None and expires_at <= time.time():
                continue
            wait_with_timer(sleep_sec, start_time, expires_at)

    except KeyboardInterrupt:
        print("\n\n[CloudKeepAlive] Stopped by user. Your deployment was kept awake. Goodbye!")
    finally:
        inhibitor.release()
        if wake_locked:
            print("[CloudKeepAlive] PC idle-sleep prevention released. Normal power settings restored.")


def _parse_url_inputs(raw_items: list) -> list:
    """Split space- or comma-separated deployment URL inputs cleanly."""
    urls = []
    for item in raw_items or []:
        for part in str(item).replace(",", " ").split():
            cleaned = part.strip()
            if cleaned and cleaned not in urls:
                urls.append(cleaned)
    return urls


def main_cli():
    """Entry point for CLI and console script invocations."""
    import argparse
    parser = argparse.ArgumentParser(description="CloudKeepAlive - Universal Keep-Alive & Anti-Cold-Start Guard")
    parser.add_argument("target_urls", nargs="*", metavar="URL", help="One or more deployment URLs to keep awake (optional)")
    parser.add_argument("--mcp", action="store_true", help="Force MCP JSON-RPC stdio mode")
    parser.add_argument("--duration", "-d", type=str, help="Duration to keep awake (e.g. 90s, 30m, 4h, 2d; plain number = hours)")
    parser.add_argument("--interval", "-i", type=int, help="Ping interval in minutes")
    parser.add_argument("--once", action="store_true", help="Ping once to check if the site is awake, then exit")
    parser.add_argument("--workflow", action="store_true", help="Run single GitHub Actions workflow check with 3 retries (20s pause) and alert only if all fail")
    parser.add_argument("--test-alert", action="store_true", help="Send one test Discord alert via CLOUDKEEPALIVE_DISCORD and exit")
    parser.add_argument("--allow-sleep", action="store_true", help="Do not prevent the PC from sleeping when idle")
    args = parser.parse_args()

    if args.test_alert:
        raise SystemExit(run_test_alert())

    duration_sec = None
    if args.duration is not None:
        if args.duration.strip().lower() in ("all", "unlimited", "0"):
            duration_sec = 0
        else:
            try:
                duration_sec = parse_duration(args.duration)
            except ValueError as e:
                parser.error(str(e))

    urls = _parse_url_inputs(args.target_urls) or None
    invoked_as_mcp = os.path.basename(sys.argv[0]).lower().startswith("cloud-keepalive-mcp")

    # Determine mode:
    # Run MCP server if --mcp was passed, invoked as cloud-keepalive-mcp with no URL/once/workflow flags,
    # or stdin is piped with no CLI target flags.
    if args.mcp or (not urls and not args.once and not args.workflow and (invoked_as_mcp or not sys.stdin.isatty())):
        run_mcp_server()
    else:
        if args.workflow:
            raise SystemExit(run_workflow_mode(urls))
        if args.once:
            raise SystemExit(run_once_check(urls))
        run_cli_mode(
            urls=urls,
            interval_min=args.interval,
            allow_sleep=args.allow_sleep,
            duration_sec=duration_sec,
        )


def main():
    """Standard package entry point for console scripts and uvx."""
    main_cli()


if __name__ == "__main__":
    main()

