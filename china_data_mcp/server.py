"""MCP JSON-RPC 2.0 stdio server exposing 7 Identity-Verified Apify Actors."""

from __future__ import annotations

import json
import sys
from typing import Any, BinaryIO, TextIO

from . import __version__
from .apify_client import ApifyActorClient, ApifyClientError
from .tools import TOOLS, TOOLS_BY_NAME

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {
    "name": "china-data-mcp",
    "version": __version__,
}


class ChinaDataMCPServer:
    """Stateless JSON-RPC 2.0 request handler implementing Model Context Protocol."""

    def __init__(self, client: ApifyActorClient | None = None) -> None:
        self.client = client or ApifyActorClient()

    def handle_request(self, message: dict[str, Any]) -> dict[str, Any] | None:
        if not isinstance(message, dict):
            return self._error(None, -32600, "Invalid Request: expected JSON object")

        req_id = message.get("id")
        method = message.get("method")
        params = message.get("params") or {}

        if not isinstance(method, str):
            return self._error(req_id, -32600, "Invalid Request: missing method")

        # Notifications have no id and expect no response.
        if method == "notifications/initialized" or (method.startswith("notifications/") and req_id is None):
            return None

        if method == "initialize":
            client_version = params.get("protocolVersion") if isinstance(params, dict) else None
            return self._result(
                req_id,
                {
                    "protocolVersion": client_version or PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            )

        if method == "ping":
            return self._result(req_id, {})

        if method == "tools/list":
            return self._result(req_id, {"tools": [spec.to_mcp_tool() for spec in TOOLS]})

        if method == "tools/call":
            return self._handle_tool_call(req_id, params)

        return self._error(req_id, -32601, f"Method not found: {method}")

    def _handle_tool_call(self, req_id: Any, params: Any) -> dict[str, Any]:
        if not isinstance(params, dict):
            return self._error(req_id, -32602, "Invalid params: expected object")

        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(tool_name, str) or tool_name not in TOOLS_BY_NAME:
            return self._error(req_id, -32602, f"Unknown tool: {tool_name!r}")
        if not isinstance(arguments, dict):
            return self._error(req_id, -32602, "Invalid tool arguments: expected JSON object")

        spec = TOOLS_BY_NAME[tool_name]
        # Allow optional control overrides without polluting Actor input.
        actor_input = dict(arguments)
        timeout_secs = int(actor_input.pop("_timeoutSecs", spec.default_timeout_secs))
        memory_mbytes = actor_input.pop("_memoryMbytes", None)
        max_items_override = actor_input.get("maxItems")

        try:
            items = self.client.run_actor_sync(
                spec.actor_slug,
                actor_input,
                timeout_secs=timeout_secs,
                memory_mbytes=int(memory_mbytes) if memory_mbytes is not None else None,
                max_items=int(max_items_override) if isinstance(max_items_override, int) else None,
            )
        except ApifyClientError as exc:
            return self._result(
                req_id,
                {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(
                                {
                                    "ok": False,
                                    "tool": spec.name,
                                    "actor": f"{self.client.namespace}/{spec.actor_slug}",
                                    "error": str(exc),
                                    "statusCode": exc.status_code,
                                },
                                ensure_ascii=False,
                                indent=2,
                            ),
                        }
                    ],
                    "isError": True,
                },
            )

        payload = {
            "ok": True,
            "tool": spec.name,
            "actor": f"{self.client.namespace}/{spec.actor_slug}",
            "actorUrl": spec.apify_url,
            "count": len(items),
            "items": items,
        }
        return self._result(
            req_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, ensure_ascii=False, indent=2),
                    }
                ],
                "isError": False,
            },
        )

    @staticmethod
    def _result(req_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    @staticmethod
    def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _read_message(stream: BinaryIO) -> tuple[dict[str, Any] | None, str]:
    """Read either newline-delimited JSON or Content-Length framed JSON-RPC message."""
    while True:
        line = stream.readline()
        if not line:
            return None, "jsonl"
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(b"{"):
            return json.loads(stripped.decode("utf-8")), "jsonl"
        # Content-Length framing (LSP / legacy MCP stdio)
        headers: dict[str, str] = {}
        cur = line
        while cur and cur.strip():
            decoded = cur.decode("ascii", errors="ignore")
            if ":" in decoded:
                k, v = decoded.split(":", 1)
                headers[k.strip().lower()] = v.strip()
            cur = stream.readline()
        length = int(headers.get("content-length", "0"))
        if length <= 0:
            continue
        body = stream.read(length)
        if not body:
            return None, "lsp"
        return json.loads(body.decode("utf-8")), "lsp"


def _write_message(stream: BinaryIO, response: dict[str, Any], framing: str = "jsonl") -> None:
    encoded = json.dumps(response, ensure_ascii=False).encode("utf-8")
    if framing == "lsp":
        header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
        stream.write(header + encoded)
    else:
        stream.write(encoded + b"\n")
    stream.flush()


def serve_stdio(
    server: ChinaDataMCPServer | None = None,
    *,
    stdin: BinaryIO | None = None,
    stdout: BinaryIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Run the MCP JSON-RPC loop over stdio until EOF."""
    srv = server or ChinaDataMCPServer()
    in_stream = stdin or sys.stdin.buffer
    out_stream = stdout or sys.stdout.buffer
    err_stream = stderr or sys.stderr

    while True:
        try:
            msg, framing = _read_message(in_stream)
        except json.JSONDecodeError as exc:
            _write_message(out_stream, ChinaDataMCPServer._error(None, -32700, f"Parse error: {exc}"), "jsonl")
            continue
        except Exception as exc:
            err_stream.write(f"[china-data-mcp] fatal read error: {exc}\n")
            err_stream.flush()
            return 1

        if msg is None:
            return 0

        resp = srv.handle_request(msg)
        if resp is not None:
            _write_message(out_stream, resp, framing)
