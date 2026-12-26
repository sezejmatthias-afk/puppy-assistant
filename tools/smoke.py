"""Exercise file handling, office exports and MCP discovery in a temporary profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python tools/smoke.py [path-to-exe]")
    app = [str(Path(sys.argv[1]).resolve())] if len(sys.argv) == 2 else [
        sys.executable, "-B", str(ROOT / "src" / "dog.py")]
    with tempfile.TemporaryDirectory() as temp:
        env = os.environ.copy()
        env.update({k: temp for k in ("LOCALAPPDATA", "APPDATA", "USERPROFILE", "HOME", "TMP", "TEMP")})
        env.update(PYTHONUTF8="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        env.pop("PYTHONOPTIMIZE", None)
        env.pop("PYTHONPATH", None)

        def run(*args, payload=b""):
            result = subprocess.run([*app, *args], cwd=temp, env=env, input=payload,
                                    capture_output=True, timeout=120)
            if result.returncode:
                raise RuntimeError((result.stdout + result.stderr).decode("utf8", "replace")[-2000:])
            return result.stdout.decode("utf8")

        result = run("--check")
        if "OK FILES OFFICE UI" not in result:
            raise RuntimeError(result[-500:])
        print(result.strip(), flush=True)
        init = {"protocolVersion": "2025-06-18", "clientInfo": {"name": "test", "version": "1"},
                "capabilities": {}}
        frames = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": init},
                  {"jsonrpc": "2.0", "method": "notifications/initialized"},
                  {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}]
        payload = "".join(json.dumps(row) + "\n" for row in frames).encode()
        for client in ("cn", "qoder", "codex"):
            lines = run("--mcp", client, payload=payload).splitlines()
            replies = {row["id"]: row["result"] for row in map(json.loads, lines)}
            tools = replies[2]["tools"]
            if not replies[1]["serverInfo"] or not tools or len({t["name"] for t in tools}) != len(tools):
                raise RuntimeError(f"MCP check failed for {client}")
            print(f"{client}: MCP OK ({len(tools)} tools)", flush=True)


if __name__ == "__main__":
    main()
