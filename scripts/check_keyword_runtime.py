"""Verify the actual stdio MCP startup, not just an in-process import."""

import asyncio
import json
from pathlib import Path
import sys

from seo_runtime import ROOT, bootstrap, mcp_network_environment

bootstrap(Path(__file__).resolve())

from mcp import Client, StdioServerParameters


async def check():
    parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(ROOT / "scripts" / "start_free_seo.py")],
        cwd=str(ROOT),
        env=mcp_network_environment(),
    )
    async with Client(parameters, raise_exceptions=True, read_timeout_seconds=30) as client:
        names = sorted(t.name for t in (await client.list_tools()).tools)
        required = {"suggest", "expand_questions", "trends_compare", "keywords_save"}
        if not required.issubset(names):
            raise RuntimeError("Server belum mendaftarkan alat yang diperlukan.")
        return {"status": "ready", "transport": "stdio", "tool_count": len(names), "tools": names}


if __name__ == "__main__":
    print(json.dumps(asyncio.run(check()), indent=2))
