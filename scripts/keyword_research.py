"""Small Indonesian-first CLI backed by the same server registered in Codex."""

import argparse
import asyncio
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

from seo_runtime import ROOT, bootstrap

bootstrap(Path(__file__).resolve())

from mcp import Client
from free_seo_mcp.locales import question_prefixes
from free_seo_mcp.server import build_server


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Riset ide keyword gratis; volume dan KD yang tidak tersedia ditulis Unknown.")
    p.add_argument("keyword", nargs="?")
    p.add_argument("--mode", choices=["suggest", "questions", "alphabet"], default="suggest")
    p.add_argument("--hl", default="id", help="Bahasa, default id")
    p.add_argument("--gl", default="id", help="Negara, default id; bukan lokasi kota")
    p.add_argument("--source", choices=["google", "youtube", "bing", "duckduckgo"], default="google")
    p.add_argument("--output", type=Path, default=ROOT / ".local" / "research")
    p.add_argument("--check", action="store_true", help="Periksa startup server dan daftar alat tanpa request data live")
    return p


async def run(args):
    async with Client(build_server(), raise_exceptions=True) as client:
        if args.check:
            tools = (await client.list_tools()).tools
            return {"status": "ready", "tools": sorted(t.name for t in tools), "indonesian_question_prefixes": question_prefixes("id")}
        tool = {"suggest": "suggest", "questions": "expand_questions", "alphabet": "expand_alphabet"}[args.mode]
        params = {"keyword": args.keyword, "hl": args.hl, "gl": args.gl}
        params["source" if args.mode == "suggest" else "sources"] = args.source if args.mode == "suggest" else [args.source]
        result = await client.call_tool(tool, params)
        if result.is_error:
            message = "; ".join(getattr(c, "text", "") for c in result.content)
            raise RuntimeError(message or "Sumber tidak tersedia; jangan menafsirkan ini sebagai nol pencarian.")
        data = result.structured_content
        if not isinstance(data, dict):
            raise RuntimeError("Output alat tidak memiliki data terstruktur.")
        return {"tool": tool, "data": data}


def export(args, result):
    data = result["data"]
    observed = datetime.now(timezone.utc).isoformat()
    items = data.get("suggestions", data.get("phrases", []))
    rows = [{
        "keyword": item["phrase"], "seed": args.keyword, "source": args.source,
        "observed_at_utc": observed, "language": args.hl, "country": args.gl,
        "evidence": "Measured autocomplete suggestion", "suggestion_position": item.get("position", item.get("best_position", "")),
        "suggestion_score": item.get("score", ""), "search_volume": "Unknown",
        "keyword_difficulty": "Unknown", "intent": "Unknown", "cluster": "Unknown",
        "metric_gap_reason": "Autocomplete tidak menyediakan volume, KD, intent, atau cluster.",
    } for item in items]
    status = "partial" if data.get("errors") else "ok" if rows else "empty_suggestions"
    record = {"status": status, "seed": args.keyword, "tool": result["tool"], "observed_at_utc": observed,
        "language": args.hl, "country": args.gl, "count": len(rows), "rows": rows,
        "errors": data.get("errors", []),
        "limits": ["Saran autocomplete bukan volume pencarian.", "Negara bukan lokasi pencari tepat di Medan.", "Daftar kosong tidak membuktikan tidak ada demand."]}
    args.output.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-zA-Z0-9-]+", "-", args.keyword).strip("-")[:70] or "keyword"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    stem = args.output / f"{slug}-{stamp}"
    json_path, csv_path = stem.with_suffix(".json"), stem.with_suffix(".csv")
    json_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    columns = ["keyword", "seed", "source", "observed_at_utc", "language", "country", "evidence", "suggestion_position", "suggestion_score", "search_volume", "keyword_difficulty", "intent", "cluster", "metric_gap_reason"]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    return {"status": status, "count": len(rows), "json": str(json_path), "csv": str(csv_path), "examples": [r["keyword"] for r in rows[:5]], "errors": record["errors"]}


def main() -> int:
    args = parser().parse_args()
    if not args.check and (not args.keyword or not args.keyword.strip()):
        parser().error("Masukkan keyword, atau gunakan --check.")
    if args.keyword:
        args.keyword = args.keyword.strip()
    try:
        result = asyncio.run(run(args))
        print(json.dumps(result if args.check else export(args, result), ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc), "note": "Kegagalan sumber bukan bukti volume pencarian nol."}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
