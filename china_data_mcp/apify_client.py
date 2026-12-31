"""Zero-dependency HTTP client for official Apify synchronous dataset runs."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Callable

from . import __version__

APIFY_API_BASE = "https://api.apify.com/v2"
APIFY_NAMESPACE = "edgy_dock"
APIFY_TOKEN_DOCS_URL = "https://console.apify.com/settings/integrations"
APIFY_PROFILE_URL = "https://apify.com/edgy_dock"
VERIFIED_ACTOR_URLS = (
    "https://apify.com/edgy_dock/meituan-dianping-scraper",
    "https://apify.com/edgy_dock/xiaohongshu-rednote-scraper",
    "https://apify.com/edgy_dock/china-shopify-importer",
    "https://apify.com/edgy_dock/douyin-tiktok-cn-scraper",
    "https://apify.com/edgy_dock/weibo-scraper",
    "https://apify.com/edgy_dock/federal-register-rule-monitor",
    "https://apify.com/edgy_dock/pypi-release-intelligence",
)
CUSTOM_DATASET_ISSUE_URL = (
    "https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml"
)
SAMPLES_DIR_URL = "https://github.com/wangyanshang/china-data-mcp/tree/main/samples"

MISSING_TOKEN_MESSAGE = (
    "Missing APIFY_TOKEN environment variable. "
    f"1) Get a free Apify API token ($5/mo included platform credit) at {APIFY_TOKEN_DOCS_URL} "
    "and export APIFY_TOKEN='apify_api_...'. "
    f"2) Browse or run all 7 Identity-Verified Actors directly at {APIFY_PROFILE_URL} "
    f"({', '.join(VERIFIED_ACTOR_URLS)}). "
    "3) Need a turnkey bulk China dataset ($49/$99/$199, 24h CSV/JSON/Parquet delivery, no token required)? "
    f"Inspect 5 schema-aligned sample files at {SAMPLES_DIR_URL}, "
    f"open a 1-click dataset order at {CUSTOM_DATASET_ISSUE_URL}, or email support@mailezhi.cn."
)


class ApifyClientError(RuntimeError):
    """Raised when an Apify API call fails or cannot be authenticated."""

    def __init__(self, message: str, status_code: int | None = None, body: str = "") -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body


@dataclass(frozen=True)
class HttpResponse:
    status: int
    body: str


TransportFn = Callable[[str, dict[str, str], bytes, float], HttpResponse]


def _default_transport(url: str, headers: dict[str, str], payload: bytes, timeout: float) -> HttpResponse:
    req = urllib.request.Request(url=url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return HttpResponse(status=int(getattr(resp, "status", 200)), body=raw)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
        return HttpResponse(status=int(exc.code), body=err_body)
    except urllib.error.URLError as exc:
        raise ApifyClientError(f"Network error contacting Apify API: {exc.reason}") from exc


class ApifyActorClient:
    """Thin client wrapping Apify's run-sync-get-dataset-items endpoint."""

    def __init__(
        self,
        token: str | None = None,
        *,
        base_url: str = APIFY_API_BASE,
        namespace: str = APIFY_NAMESPACE,
        default_timeout: float = 120.0,
        transport: TransportFn | None = None,
    ) -> None:
        self.token = token if token is not None else os.environ.get("APIFY_TOKEN", "").strip()
        self.base_url = base_url.rstrip("/")
        self.namespace = namespace
        self.default_timeout = default_timeout
        self._transport = transport or _default_transport

    def build_actor_run_url(
        self,
        actor_slug: str,
        *,
        timeout_secs: int | None = None,
        memory_mbytes: int | None = None,
        max_items: int | None = None,
    ) -> str:
        safe_slug = urllib.parse.quote(actor_slug.strip(), safe="-_")
        actor_id = f"{self.namespace}~{safe_slug}"
        params: dict[str, str] = {"format": "json", "clean": "true"}
        if timeout_secs is not None:
            params["timeout"] = str(int(timeout_secs))
        if memory_mbytes is not None:
            params["memory"] = str(int(memory_mbytes))
        if max_items is not None:
            params["limit"] = str(int(max_items))
        query = urllib.parse.urlencode(params)
        return f"{self.base_url}/acts/{actor_id}/run-sync-get-dataset-items?{query}"

    def run_actor_sync(
        self,
        actor_slug: str,
        actor_input: dict[str, Any],
        *,
        timeout_secs: int = 120,
        memory_mbytes: int | None = None,
        max_items: int | None = None,
    ) -> list[dict[str, Any]]:
        token = self.token or os.environ.get("APIFY_TOKEN", "").strip()
        if not token:
            raise ApifyClientError(MISSING_TOKEN_MESSAGE)

        url = self.build_actor_run_url(
            actor_slug,
            timeout_secs=timeout_secs,
            memory_mbytes=memory_mbytes,
            max_items=max_items,
        )
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"china-data-mcp/{__version__}",
        }
        payload = json.dumps(actor_input, ensure_ascii=False).encode("utf-8")
        resp = self._transport(url, headers, payload, float(timeout_secs) + 15.0)

        if resp.status < 200 or resp.status >= 300:
            snippet = resp.body[:400].strip()
            raise ApifyClientError(
                f"Apify API returned HTTP {resp.status} for {self.namespace}/{actor_slug}: {snippet}",
                status_code=resp.status,
                body=resp.body,
            )

        if not resp.body.strip():
            return []

        try:
            parsed = json.loads(resp.body)
        except json.JSONDecodeError as exc:
            raise ApifyClientError(
                f"Failed to parse JSON response from Apify API: {exc}",
                status_code=resp.status,
                body=resp.body[:400],
            ) from exc

        if isinstance(parsed, list):
            return [item if isinstance(item, dict) else {"value": item} for item in parsed]
        if isinstance(parsed, dict):
            return [parsed]
        return [{"value": parsed}]
