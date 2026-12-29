"""CLI entry point for china-data-mcp (stdio MCP server + direct tool runner)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from . import __version__
from .apify_client import ApifyActorClient, ApifyClientError
from .server import ChinaDataMCPServer, serve_stdio
from .tools import TOOLS, TOOLS_BY_NAME


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="china-data-mcp",
        description=(
            "MCP server & CLI for China commerce, social & POI data "
            "(Meituan/Dianping, RedNote/Xiaohongshu, Douyin, Weibo, 1688/Taobao to Shopify) "
            "via Identity-Verified Apify Actors."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command")

    sub.add_parser("serve", help="Start the MCP stdio JSON-RPC server (default when no subcommand is given).")

    sub.add_parser("list-tools", help="Print all 7 available MCP tools and their Apify Store URLs as JSON.")

    call_p = sub.add_parser("call", help="Invoke a single tool directly from the terminal.")
    call_p.add_argument("tool", choices=sorted(TOOLS_BY_NAME.keys()), help="MCP tool name to execute.")
    call_p.add_argument(
        "--args",
        default="{}",
        help="JSON object string of tool arguments (e.g. '{\"city\":\"上海\",\"searchKeywords\":[\"咖啡\"],\"maxItems\":5}').",
    )
    call_p.add_argument("--token", default=None, help="Apify API token (defaults to APIFY_TOKEN env var).")
    call_p.add_argument("--timeout", type=int, default=120, help="Actor sync timeout in seconds (default: 120).")

    return parser


def main(argv: Sequence[str] | None = None, *, client: ApifyActorClient | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    cmd = args.command or "serve"
    if cmd == "serve":
        srv = ChinaDataMCPServer(client=client)
        return serve_stdio(srv)

    if cmd == "list-tools":
        payload = [
            {
                "name": t.name,
                "actor": f"edgy_dock/{t.actor_slug}",
                "title": t.title,
                "apifyUrl": t.apify_url,
                "description": t.description,
            }
            for t in TOOLS
        ]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    if cmd == "call":
        try:
            parsed_args = json.loads(args.args)
            if not isinstance(parsed_args, dict):
                raise ValueError("--args must decode to a JSON object")
        except Exception as exc:
            sys.stderr.write(f"Invalid --args JSON: {exc}\n")
            return 2

        spec = TOOLS_BY_NAME[args.tool]
        api_client = client or ApifyActorClient(token=args.token)
        try:
            items = api_client.run_actor_sync(
                spec.actor_slug,
                parsed_args,
                timeout_secs=args.timeout,
                max_items=parsed_args.get("maxItems") if isinstance(parsed_args.get("maxItems"), int) else None,
            )
        except ApifyClientError as exc:
            sys.stderr.write(f"Error: {exc}\n")
            return 1

        print(
            json.dumps(
                {
                    "ok": True,
                    "tool": spec.name,
                    "actor": f"{api_client.namespace}/{spec.actor_slug}",
                    "count": len(items),
                    "items": items,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
