"""Project-local runtime bootstrap; no global installs or home-directory writes."""

from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "vendor" / "free-seo-mcp"
VENV = PROJECT / ".venv"

# Forward existing network settings to MCP subprocesses, never all environment
# variables and never a hardcoded proxy or credential value.
MCP_NETWORK_ENV = (
    "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
    "http_proxy", "https_proxy", "all_proxy", "no_proxy",
    "SSL_CERT_FILE", "SSL_CERT_DIR", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE",
)


def mcp_network_environment() -> dict[str, str]:
    return {name: os.environ[name] for name in MCP_NETWORK_ENV if os.environ.get(name)}


def bootstrap(script: Path) -> None:
    os.environ.setdefault("UV_CACHE_DIR", str(ROOT / ".local" / "uv-cache"))
    os.environ.setdefault("FREE_SEO_DATA_DIR", str(ROOT / ".local" / "seo-data"))
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    if Path(sys.prefix).resolve() != VENV.resolve():
        executable = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if not executable.exists():
            uv = shutil.which("uv")
            if not uv:
                raise SystemExit("uv belum tersedia. Instal uv, lalu jalankan perintah ini kembali; panduan ada di docs/keyword-research/README.md.")
            subprocess.run(
                [uv, "sync", "--project", str(PROJECT), "--frozen", "--no-dev"],
                check=True, stdout=sys.stderr,
            )
        os.execve(str(executable), [str(executable), str(script), *sys.argv[1:]], os.environ)


def sync_dependencies() -> None:
    uv = shutil.which("uv")
    if not uv:
        raise SystemExit("uv belum tersedia. Lihat docs/keyword-research/README.md.")
    os.environ.setdefault("UV_CACHE_DIR", str(ROOT / ".local" / "uv-cache"))
    subprocess.run([uv, "sync", "--project", str(PROJECT), "--frozen", "--no-dev"], check=True)
