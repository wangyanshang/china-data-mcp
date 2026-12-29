"""Catalog of 7 Identity-Verified Apify Actors exposed as MCP tools."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ActorToolSpec:
    name: str
    actor_slug: str
    title: str
    description: str
    apify_url: str
    input_schema: dict[str, Any]
    default_timeout_secs: int = 120

    def to_mcp_tool(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


TOOLS: tuple[ActorToolSpec, ...] = (
    ActorToolSpec(
        name="meituan_dianping_scrape",
        actor_slug="meituan-dianping-scraper",
        title="Meituan & Dianping Scraper (#1 Ranked)",
        apify_url="https://apify.com/edgy_dock/meituan-dianping-scraper",
        description=(
            "Scrape structured China restaurant, retail & local POI profiles, ratings, recommended dishes, "
            "deals, and city/district/business-area geography from Meituan & Dianping (#1 ranked on Apify Store, "
            "zero-config hosted gateway mode)."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "mode": {
                    "type": "string",
                    "enum": ["auto", "shops", "geo"],
                    "default": "auto",
                    "description": "auto = shops mode when shopUrls/searchKeywords are given, else geo.",
                },
                "city": {
                    "type": "string",
                    "default": "北京",
                    "description": "City in Chinese, pinyin, or Meituan ID (e.g., 北京, 上海, shanghai).",
                },
                "searchKeywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords to search on Dianping/Meituan (Chinese returns best recall, e.g. ['火锅', '咖啡']).",
                },
                "shopUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Direct Dianping shop URLs to export structured POI profiles.",
                },
                "category": {
                    "type": "string",
                    "enum": ["all", "food", "beauty", "hotel", "leisure", "shopping", "kids", "fitness"],
                    "default": "all",
                    "description": "Narrow shop search to one channel.",
                },
                "sort": {
                    "type": "string",
                    "enum": ["default", "distance", "rating", "most_sold", "lowest_price"],
                    "default": "default",
                },
                "venueJson": {
                    "type": "boolean",
                    "default": True,
                    "description": "Keep nested dishes, deals and coverImages per shop.",
                },
                "maxDealsPerShop": {
                    "type": "integer",
                    "minimum": 0,
                    "default": 0,
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "default": 20,
                    "description": "Maximum dataset rows returned.",
                },
                "geoCities": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Target cities for geo mode.",
                },
                "geoOutput": {
                    "type": "string",
                    "enum": ["mixed", "cities", "districts", "areas"],
                    "default": "mixed",
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="xiaohongshu_rednote_scrape",
        actor_slug="xiaohongshu-rednote-scraper",
        title="Xiaohongshu (RedNote) Scraper",
        apify_url="https://apify.com/edgy_dock/xiaohongshu-rednote-scraper",
        description=(
            "Extract Xiaohongshu (RedNote / 小红书) notes, creator profiles, engagement counts, tags and comments "
            "via zero-config hosted gateway mode (no local cookies or residential proxy setup required)."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "searchKeywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords to search on Xiaohongshu (Chinese keywords return highest recall).",
                },
                "noteUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Direct Xiaohongshu note URLs (keep xsec_token query parameter if present).",
                },
                "creatorUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Creator profile URLs.",
                },
                "sort": {
                    "type": "string",
                    "enum": ["general", "latest", "most_liked", "most_commented"],
                    "default": "general",
                },
                "noteType": {
                    "type": "string",
                    "enum": ["all", "video", "image"],
                    "default": "all",
                },
                "fetchNoteDetails": {
                    "type": "boolean",
                    "default": False,
                    "description": "Open every search hit to collect full body text, tags and publish time.",
                },
                "maxCommentsPerNote": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 0,
                },
                "maxNotesPerCreator": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 20,
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "default": 25,
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="douyin_tiktok_cn_scrape",
        actor_slug="douyin-tiktok-cn-scraper",
        title="Douyin (TikTok China) Scraper",
        apify_url="https://apify.com/edgy_dock/douyin-tiktok-cn-scraper",
        description=(
            "Scrape Douyin (TikTok China / 抖音) trending videos, keyword search results, creator profiles, "
            "engagement metrics, and comments via zero-config hosted gateway mode."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "searchKeywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords to search on Douyin.",
                },
                "videoUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Direct Douyin video URLs.",
                },
                "creatorUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Creator profile URLs.",
                },
                "sort": {
                    "type": "string",
                    "enum": ["general", "latest", "most_liked"],
                    "default": "general",
                },
                "searchType": {
                    "type": "string",
                    "enum": ["all", "video", "user"],
                    "default": "all",
                },
                "fetchVideoDetails": {
                    "type": "boolean",
                    "default": False,
                },
                "maxCommentsPerVideo": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 0,
                },
                "maxPostsPerCreator": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 20,
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "default": 25,
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="weibo_scrape",
        actor_slug="weibo-scraper",
        title="Weibo (微博) Scraper",
        apify_url="https://apify.com/edgy_dock/weibo-scraper",
        description=(
            "Extract Weibo (微博) posts, public opinion & hot-search discussions, user profiles, and comments "
            "with zero-config hosted gateway fallback."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "searchKeywords": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Keywords to search on Weibo.",
                },
                "postUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Direct Weibo post URLs.",
                },
                "userUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Weibo user profile URLs.",
                },
                "sort": {
                    "type": "string",
                    "enum": ["general", "latest", "hot", "most_reposted"],
                    "default": "general",
                },
                "postType": {
                    "type": "string",
                    "enum": ["all", "original", "video", "image"],
                    "default": "all",
                },
                "fetchPostDetails": {
                    "type": "boolean",
                    "default": False,
                },
                "maxCommentsPerPost": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 0,
                },
                "maxPostsPerUser": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 200,
                    "default": 20,
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 1000,
                    "default": 25,
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="china_shopify_import",
        actor_slug="china-shopify-importer",
        title="1688, Taobao & AliExpress to Shopify CSV Importer",
        apify_url="https://apify.com/edgy_dock/china-shopify-importer",
        description=(
            "Fetch 1688/Taobao product URLs or normalize an upstream Apify dataset/raw JSON into clean, "
            "PII-scrubbed, multi-variant, FX-priced Shopify & WooCommerce catalog rows (EN/ES/DE/FR)."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "productUrls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Direct 1688.com or taobao.com product URLs.",
                },
                "sourceDatasetId": {
                    "type": "string",
                    "description": "Optional upstream Apify Dataset ID to normalize into Shopify format.",
                },
                "rawProducts": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "Optional raw Chinese/bilingual product JSON items.",
                },
                "targetLanguage": {
                    "type": "string",
                    "enum": ["en", "es", "de", "fr"],
                    "default": "en",
                },
                "targetCurrency": {
                    "type": "string",
                    "enum": ["USD", "EUR", "GBP", "AUD", "CAD"],
                    "default": "USD",
                },
                "cnyExchangeRate": {
                    "type": "number",
                    "default": 0.14,
                },
                "markupMultiplier": {
                    "type": "number",
                    "default": 2.5,
                },
                "shippingBuffer": {
                    "type": "number",
                    "default": 3.0,
                },
                "vendorName": {
                    "type": "string",
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 200,
                    "default": 20,
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="us_federal_register_monitor",
        actor_slug="federal-register-rule-monitor",
        title="US Federal Register Rule Monitor",
        apify_url="https://apify.com/edgy_dock/federal-register-rule-monitor",
        description=(
            "Monitor US Federal Register final rules, proposed rules, and agency regulatory filings "
            "(useful for tariff, trade, export-control & compliance tracking)."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "fromDate": {
                    "type": "string",
                    "description": "Inclusive start date (YYYY-MM-DD).",
                },
                "toDate": {
                    "type": "string",
                    "description": "Inclusive end date (YYYY-MM-DD).",
                },
                "keyword": {
                    "type": "string",
                    "description": "Full-text query (e.g., tariff, semiconductor, customs).",
                },
                "agencySlugs": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional Federal Register agency slugs.",
                },
                "documentTypes": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": ["RULE", "PRORULE"],
                },
                "maxItems": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 500,
                    "default": 50,
                },
            },
            "additionalProperties": True,
        },
    ),
    ActorToolSpec(
        name="pypi_release_intelligence",
        actor_slug="pypi-release-intelligence",
        title="PyPI Release Intelligence",
        apify_url="https://apify.com/edgy_dock/pypi-release-intelligence",
        description=(
            "Fetch structured release history, wheel availability, upload timestamps, and yanked status "
            "for 1-20 Python packages on PyPI."
        ),
        input_schema={
            "type": "object",
            "properties": {
                "packages": {
                    "type": "array",
                    "items": {"type": "string"},
                    "default": ["fastapi", "httpx", "pydantic"],
                    "description": "List of 1-20 PyPI project names.",
                },
                "maxPerPackage": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100,
                    "default": 10,
                },
                "includePrereleases": {
                    "type": "boolean",
                    "default": False,
                },
            },
            "additionalProperties": True,
        },
    ),
)

TOOLS_BY_NAME: dict[str, ActorToolSpec] = {t.name: t for t in TOOLS}
