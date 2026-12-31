"""Unit tests for china-data-mcp JSON-RPC server, Apify HTTP client, and CLI."""

from __future__ import annotations

import io
import json
import os
import unittest
from contextlib import redirect_stdout
from unittest import mock

from china_data_mcp.apify_client import ApifyActorClient, HttpResponse
from china_data_mcp.cli import main as cli_main
from china_data_mcp.server import ChinaDataMCPServer, serve_stdio
from china_data_mcp.tools import TOOLS


class TestChinaDataMCP(unittest.TestCase):
    def setUp(self) -> None:
        self.recorded_requests: list[dict] = []

        def mock_transport(url: str, headers: dict[str, str], payload: bytes, timeout: float) -> HttpResponse:
            self.recorded_requests.append(
                {
                    "url": url,
                    "headers": headers,
                    "payload": json.loads(payload.decode("utf-8")),
                    "timeout": timeout,
                }
            )
            sample = [
                {
                    "shopName": "Test Hotpot Bistro",
                    "city": "北京",
                    "rating": 4.8,
                    "source": "meituan-dianping-scraper",
                }
            ]
            return HttpResponse(status=200, body=json.dumps(sample, ensure_ascii=False))

        self.client = ApifyActorClient(token="apify_api_test_mock_token", transport=mock_transport)
        self.server = ChinaDataMCPServer(client=self.client)

    def test_initialize_handshake(self) -> None:
        resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05", "clientInfo": {"name": "pytest", "version": "1.0"}},
            }
        )
        assert resp is not None
        self.assertEqual(resp["id"], 1)
        self.assertEqual(resp["result"]["protocolVersion"], "2024-11-05")
        self.assertEqual(resp["result"]["serverInfo"]["name"], "china-data-mcp")
        self.assertIn("tools", resp["result"]["capabilities"])

    def test_notifications_return_none(self) -> None:
        resp = self.server.handle_request({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertIsNone(resp)

    def test_tools_list_exposes_all_seven_verified_actors(self) -> None:
        resp = self.server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert resp is not None
        tools = resp["result"]["tools"]
        self.assertEqual(len(tools), 7)
        names = {t["name"] for t in tools}
        expected = {
            "meituan_dianping_scrape",
            "xiaohongshu_rednote_scrape",
            "douyin_tiktok_cn_scrape",
            "weibo_scrape",
            "china_shopify_import",
            "us_federal_register_monitor",
            "pypi_release_intelligence",
        }
        self.assertEqual(names, expected)
        for t in tools:
            self.assertIn("description", t)
            self.assertEqual(t["inputSchema"]["type"], "object")

    def test_tools_call_meituan_invokes_official_apify_endpoint(self) -> None:
        resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "meituan_dianping_scrape",
                    "arguments": {
                        "city": "北京",
                        "searchKeywords": ["火锅"],
                        "maxItems": 5,
                    },
                },
            }
        )
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        self.assertEqual(len(self.recorded_requests), 1)
        req = self.recorded_requests[0]
        self.assertTrue(
            req["url"].startswith(
                "https://api.apify.com/v2/acts/edgy_dock~meituan-dianping-scraper/run-sync-get-dataset-items?"
            )
        )
        self.assertIn("limit=5", req["url"])
        self.assertEqual(req["headers"]["Authorization"], "Bearer apify_api_test_mock_token")
        self.assertEqual(req["payload"], {"city": "北京", "searchKeywords": ["火锅"], "maxItems": 5})

        body = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(body["ok"])
        self.assertEqual(body["actor"], "edgy_dock/meituan-dianping-scraper")
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["items"][0]["shopName"], "Test Hotpot Bistro")

    def test_tools_call_all_seven_actors_route_to_valid_slugs(self) -> None:
        for idx, spec in enumerate(TOOLS, start=10):
            resp = self.server.handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": idx,
                    "method": "tools/call",
                    "params": {"name": spec.name, "arguments": {}},
                }
            )
            assert resp is not None
            self.assertFalse(resp["result"]["isError"])
        urls = [r["url"] for r in self.recorded_requests]
        for spec in TOOLS:
            self.assertTrue(any(f"edgy_dock~{spec.actor_slug}/run-sync-get-dataset-items" in u for u in urls))

    def test_missing_apify_token_returns_tool_error(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            srv = ChinaDataMCPServer(client=ApifyActorClient(token=""))
            resp = srv.handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 99,
                    "method": "tools/call",
                    "params": {"name": "weibo_scrape", "arguments": {"searchKeywords": ["AI"]}},
                }
            )
        assert resp is not None
        self.assertTrue(resp["result"]["isError"])
        body = json.loads(resp["result"]["content"][0]["text"])
        self.assertFalse(body["ok"])
        self.assertIn("APIFY_TOKEN", body["error"])
        self.assertIn("https://console.apify.com/settings/integrations", body["error"])
        self.assertIn("https://apify.com/edgy_dock/meituan-dianping-scraper", body["error"])
        self.assertIn("https://apify.com/edgy_dock/weibo-scraper", body["error"])
        self.assertIn("template=custom-dataset-request.yml", body["error"])
        self.assertIn("support@mailezhi.cn", body["error"])

    def test_http_error_returns_structured_tool_error(self) -> None:
        def failing_transport(_url: str, _headers: dict[str, str], _payload: bytes, _timeout: float) -> HttpResponse:
            return HttpResponse(status=401, body='{"error":{"message":"Invalid token"}}')

        srv = ChinaDataMCPServer(client=ApifyActorClient(token="bad_tok", transport=failing_transport))
        resp = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 100,
                "method": "tools/call",
                "params": {"name": "xiaohongshu_rednote_scrape", "arguments": {"searchKeywords": ["咖啡"]}},
            }
        )
        assert resp is not None
        self.assertTrue(resp["result"]["isError"])
        body = json.loads(resp["result"]["content"][0]["text"])
        self.assertEqual(body["statusCode"], 401)

    def test_unknown_tool_returns_jsonrpc_error(self) -> None:
        resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 101,
                "method": "tools/call",
                "params": {"name": "nonexistent_tool", "arguments": {}},
            }
        )
        assert resp is not None
        self.assertIn("error", resp)
        self.assertEqual(resp["error"]["code"], -32602)

    def test_stdio_loop_jsonl_and_lsp_framing(self) -> None:
        # 1) Newline-delimited JSON-RPC
        req_lines = (
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            + "\n"
        ).encode("utf-8")
        out_buf = io.BytesIO()
        rc = serve_stdio(self.server, stdin=io.BytesIO(req_lines), stdout=out_buf)
        self.assertEqual(rc, 0)
        out_lines = [json.loads(line) for line in out_buf.getvalue().decode("utf-8").splitlines() if line.strip()]
        self.assertEqual([m["id"] for m in out_lines], [1, 2])
        self.assertEqual(len(out_lines[1]["result"]["tools"]), 7)

        # 2) Content-Length framed JSON-RPC
        msg_bytes = json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}).encode("utf-8")
        framed_in = f"Content-Length: {len(msg_bytes)}\r\n\r\n".encode("ascii") + msg_bytes
        framed_out = io.BytesIO()
        rc2 = serve_stdio(self.server, stdin=io.BytesIO(framed_in), stdout=framed_out)
        self.assertEqual(rc2, 0)
        raw_out = framed_out.getvalue().decode("utf-8")
        self.assertTrue(raw_out.startswith("Content-Length:"))
        self.assertIn('"id": 7', raw_out)

    def test_cli_list_tools_and_call(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(["list-tools"])
        self.assertEqual(rc, 0)
        listed = json.loads(buf.getvalue())
        self.assertEqual(len(listed), 7)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = cli_main(
                ["call", "meituan_dianping_scrape", "--args", '{"city":"上海","searchKeywords":["咖啡"],"maxItems":3}'],
                client=self.client,
            )
        self.assertEqual(rc2, 0)
        res = json.loads(buf2.getvalue())
        self.assertTrue(res["ok"])
        self.assertEqual(res["count"], 1)


if __name__ == "__main__":
    unittest.main()
