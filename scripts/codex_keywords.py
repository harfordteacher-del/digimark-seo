"""Launch Codex with this MCP for one session, without editing global config."""

import json
from pathlib import Path
import shutil
import subprocess
import sys

from seo_runtime import ROOT, PROJECT, VENV, MCP_NETWORK_ENV, sync_dependencies


if __name__ == "__main__":
    codex = shutil.which("codex")
    if not codex:
        raise SystemExit("Codex CLI belum tersedia. Skill dan CLI keyword tetap dapat dipakai; lihat docs/keyword-research/README.md.")
    executable = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    if not executable.exists():
        sync_dependencies()
    args = [
        codex, "-C", str(ROOT),
        "-c", "mcp_servers.free_seo.command=" + json.dumps(str(executable)),
        "-c", "mcp_servers.free_seo.args=" + json.dumps([str(ROOT / "scripts" / "start_free_seo.py")]),
        "-c", "mcp_servers.free_seo.env_vars=" + json.dumps(list(MCP_NETWORK_ENV)),
        "-c", "mcp_servers.free_seo.startup_timeout_sec=90",
        "-c", "mcp_servers.free_seo.tool_timeout_sec=240",
        *sys.argv[1:],
    ]
    raise SystemExit(subprocess.call(args, cwd=ROOT))
