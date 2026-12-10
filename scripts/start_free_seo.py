"""Start the repository's pinned free-seo MCP server over stdio."""

from pathlib import Path
from seo_runtime import bootstrap

bootstrap(Path(__file__).resolve())

from free_seo_mcp.server import main

if __name__ == "__main__":
    main()
