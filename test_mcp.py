"""
Automated tester for CloudKeepAlive MCP Server.
Simulates an MCP client communicating via stdio JSON-RPC.
"""

import sys
import subprocess
import json
import time

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

def main():
    print("=== Testing CloudKeepAlive MCP Server ===")
    proc = subprocess.Popen(
        [sys.executable, "C:/Users/Asus/.gemini/antigravity/scratch/cloud-keepalive-mcp/server.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )

    def send_recv(req: dict) -> dict:
        line = json.dumps(req) + "\n"
        proc.stdin.write(line)
        proc.stdin.flush()
        res_line = proc.stdout.readline()
        return json.loads(res_line)

    try:
        # 1. Test initialize
        init_res = send_recv({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05"}
        })
        assert init_res["result"]["serverInfo"]["name"] == "cloud-keepalive-mcp"
        print("  ✓ MCP initialize handshake successful.")

        # 2. Test tools/list
        tools_res = send_recv({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        })
        tools = tools_res["result"]["tools"]
        tool_names = [t["name"] for t in tools]
        assert "keepalive_watch" in tool_names
        assert "detect_platform" in tool_names
        assert "keepalive_status" in tool_names
        assert "keepalive_warmup" in tool_names
        assert "keepalive_unwatch" in tool_names
        assert "keepalive_cloud_config" in tool_names
        print(f"  ✓ tools/list registered all {len(tools)} universal MCP tools.")

        # 3. Test detect_platform tool call
        detect_res = send_recv({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "detect_platform",
                "arguments": {"url": "https://personal-portfolio.onrender.com"}
            }
        })
        text = detect_res["result"]["content"][0]["text"]
        data = json.loads(text)
        assert data["platform"] == "Render"
        assert "15 minutes" in data["idle_sleep_threshold"]
        print("  ✓ detect_platform tool correctly identified Render platform.")

        # 4. Test keepalive_status
        status_res = send_recv({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "keepalive_status",
                "arguments": {}
            }
        })
        text = status_res["result"]["content"][0]["text"]
        print("  ✓ keepalive_status executed cleanly.")

        # 5. Test keepalive_cloud_config
        cloud_res = send_recv({
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "keepalive_cloud_config",
                "arguments": {"urls": ["https://my-app.onrender.com"]}
            }
        })
        cloud_data = json.loads(cloud_res["result"]["content"][0]["text"])
        assert "https://my-app.onrender.com" in cloud_data["github_actions_sites_txt"]
        assert "https://my-app.onrender.com" in cloud_data["cloudflare_worker_DEFAULT_URLS"]
        print("  ✓ keepalive_cloud_config generated 24/7 cloud config.")

        # 6. Verify SleepInhibitor acquire/release lifecycle
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "cloud_keepalive_server",
            "C:/Users/Asus/.gemini/antigravity/scratch/cloud-keepalive-mcp/server.py",
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        inhibitor = mod.SleepInhibitor()
        acquired = inhibitor.acquire()
        if sys.platform == "win32":
            assert acquired is True
            assert inhibitor.active is True
        inhibitor.release()
        assert inhibitor.active is False
        print("  ✓ SleepInhibitor acquire/release lifecycle passed.")

    finally:
        proc.terminate()
        proc.wait(timeout=3)

    print("=== All MCP Tests Succeeded! ===")

if __name__ == "__main__":
    main()
