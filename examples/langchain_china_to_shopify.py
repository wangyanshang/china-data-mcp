#!/usr/bin/env python3
"""End-to-end Python / LangChain recipe: China Data MCP -> Shopify Product Import CSV.

Demonstrates pulling three complementary China datasets via `china-data-mcp`:
  1. Meituan / Dianping POIs (`meituan_dianping_scrape`) — offline category demand & average spend
  2. Xiaohongshu / RedNote notes (`xiaohongshu_rednote_scrape`) — social seeding velocity
  3. 1688 / Taobao wholesale offers (`china_shopify_import`) — SKU & pricing source

Run immediately with ZERO configuration or API key using the bundled desensitized samples:
    python3 examples/langchain_china_to_shopify.py --demo --output shopify_china_demo.csv

Run live against the verified Apify Actors (requires APIFY_TOKEN):
    export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"
    python3 examples/langchain_china_to_shopify.py --live --city "上海" --poi-keyword "咖啡" \
        --rednote-keyword "手冲咖啡" --product-url "https://detail.1688.com/offer/700000000001.html" \
        --output shopify_china_live.csv
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from china_data_mcp.apify_client import ApifyActorClient  # noqa: E402
from china_data_mcp.tools import TOOLS_BY_NAME  # noqa: E402

SAMPLES_DIR = REPO_ROOT / "samples"

STARTER_ISSUE_URL = (
    "https://github.com/wangyanshang/china-data-mcp/issues/new"
    "?template=custom-dataset-request.yml"
    "&title=%5BStarter%20%2449%5D%20Custom%20China%20Dataset%20%28%E2%89%A45k%20rows%29"
    "&labels=custom-dataset,commercial-request"
)
GROWTH_ISSUE_URL = (
    "https://github.com/wangyanshang/china-data-mcp/issues/new"
    "?template=custom-dataset-request.yml"
    "&title=%5BGrowth%20%2499%5D%20Multi-City%20China%20Dataset%20%28%E2%89%A425k%20rows%29"
    "&labels=custom-dataset,commercial-request"
)
PRO_ISSUE_URL = (
    "https://github.com/wangyanshang/china-data-mcp/issues/new"
    "?template=custom-dataset-request.yml"
    "&title=%5BPro%20%24199%5D%20Enterprise%20%2F%20Shopify%20China%20Dataset%20%28%E2%89%A4100k%20rows%29"
    "&labels=custom-dataset,commercial-request"
)

SHOPIFY_COLUMNS: tuple[str, ...] = (
    "Handle",
    "Title",
    "Body (HTML)",
    "Vendor",
    "Product Category",
    "Type",
    "Tags",
    "Published",
    "Option1 Name",
    "Option1 Value",
    "Variant SKU",
    "Variant Inventory Tracker",
    "Variant Inventory Policy",
    "Variant Fulfillment Service",
    "Variant Price",
    "Variant Compare At Price",
    "Variant Requires Shipping",
    "Variant Taxable",
    "Image Src",
    "Image Position",
    "Image Alt Text",
    "Status",
)


def _slugify(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (raw or "").lower()).strip("-")
    return slug or "china-sourced-item"


def load_offline_samples(samples_dir: Path = SAMPLES_DIR) -> dict[str, list[dict[str, Any]]]:
    """Load the bundled, 100% desensitized schema-aligned sample JSON datasets."""
    return {
        "dianping_pois": json.loads(
            (samples_dir / "meituan_dianping_poi_sample.json").read_text(encoding="utf-8")
        ),
        "rednote_notes": json.loads(
            (samples_dir / "xiaohongshu_rednote_notes_sample.json").read_text(encoding="utf-8")
        ),
        "source_products": json.loads(
            (samples_dir / "china_shopify_1688_products_sample.json").read_text(encoding="utf-8")
        ),
    }


def fetch_live_datasets(
    *,
    city: str,
    poi_keyword: str,
    rednote_keyword: str,
    product_urls: list[str],
    max_items: int = 5,
    client: ApifyActorClient | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Fetch live data via the three backing Identity-Verified Apify Actors."""
    apify = client or ApifyActorClient()

    dianping_pois = apify.run_actor_sync(
        TOOLS_BY_NAME["meituan_dianping_scrape"].actor_slug,
        {"city": city, "searchKeywords": [poi_keyword], "maxItems": max_items},
        max_items=max_items,
    )
    rednote_notes = apify.run_actor_sync(
        TOOLS_BY_NAME["xiaohongshu_rednote_scrape"].actor_slug,
        {"searchKeywords": [rednote_keyword], "sort": "most_liked", "maxItems": max_items},
        max_items=max_items,
    )
    source_products = apify.run_actor_sync(
        TOOLS_BY_NAME["china_shopify_import"].actor_slug,
        {
            "productUrls": product_urls,
            "targetLanguage": "en",
            "targetCurrency": "USD",
            "markupMultiplier": 2.5,
            "maxItems": max_items,
        },
        max_items=max_items,
    )
    return {
        "dianping_pois": dianping_pois,
        "rednote_notes": rednote_notes,
        "source_products": source_products,
    }


def build_market_signals(
    dianping_pois: list[dict[str, Any]],
    rednote_notes: list[dict[str, Any]],
) -> dict[str, Any]:
    """Summarize Dianping offline POI demand and RedNote social seeding velocity."""
    scores = [float(p["avgScore"]) for p in dianping_pois if isinstance(p.get("avgScore"), (int, float))]
    prices = [float(p["avgPrice"]) for p in dianping_pois if isinstance(p.get("avgPrice"), (int, float))]
    cities = sorted({str(p.get("cityName")) for p in dianping_pois if p.get("cityName")})

    top_note = max(
        rednote_notes,
        key=lambda n: int(n.get("likedCount") or 0) + int(n.get("collectedCount") or 0),
        default={},
    )
    total_likes = sum(int(n.get("likedCount") or 0) for n in rednote_notes)
    total_collects = sum(int(n.get("collectedCount") or 0) for n in rednote_notes)

    return {
        "poi_count": len(dianping_pois),
        "avg_poi_score": round(sum(scores) / len(scores), 2) if scores else 0.0,
        "avg_poi_spend_rmb": round(sum(prices) / len(prices), 1) if prices else 0.0,
        "poi_cities": cities,
        "rednote_count": len(rednote_notes),
        "rednote_total_likes": total_likes,
        "rednote_total_collects": total_collects,
        "top_rednote_title": str(top_note.get("title") or "China Consumer Trend"),
    }


def map_to_shopify_rows(
    source_products: list[dict[str, Any]],
    signals: dict[str, Any],
    *,
    markup_override: float | None = None,
) -> list[dict[str, str]]:
    """Map 1688/Taobao product records + Dianping/RedNote signals to Shopify CSV rows."""
    rows: list[dict[str, str]] = []
    poi_summary = (
        f"Benchmarked against {signals['poi_count']} Dianping POIs "
        f"(avg rating {signals['avg_poi_score']}/5.0, avg spend {signals['avg_poi_spend_rmb']} RMB)"
    )
    rednote_summary = (
        f"Backed by {signals['rednote_count']} RedNote seeding notes "
        f"({signals['rednote_total_likes']:,} likes / {signals['rednote_total_collects']:,} saves; "
        f"top trend: {signals['top_rednote_title']})"
    )

    for idx, prod in enumerate(source_products, start=1):
        title = str(prod.get("titleEn") or prod.get("title") or f"China Sourced Product {idx}").strip()
        handle = _slugify(str(prod.get("handle") or title))
        vendor = str(prod.get("vendor") or "CN-VERIFIED-FACTORY").strip()
        base_price = float(prod.get("minShopifyPrice") or prod.get("price") or 19.9)
        price = round(base_price * markup_override, 2) if markup_override else round(base_price, 2)
        compare_at = round(price * 1.25, 2)
        moq = int(prod.get("moq") or 1)
        variants_cnt = int(prod.get("variantsCount") or 1)
        source_url = str(prod.get("sourceUrl") or "").strip()
        image_src = str(
            prod.get("imageSrc") or f"https://cdn.example.com/china-data-mcp/{handle}.jpg"
        )

        body_html = (
            f"<p><strong>{html.escape(title)}</strong></p>"
            f"<ul>"
            f"<li>Factory Vendor Code: {html.escape(vendor)} (MOQ: {moq}, {variants_cnt} variants available)</li>"
            f"<li>Offline Demand Signal: {html.escape(poi_summary)}</li>"
            f"<li>Social Seeding Signal: {html.escape(rednote_summary)}</li>"
            f"</ul>"
        )
        if source_url:
            body_html += (
                f'<p>Source reference: <a href="{html.escape(source_url)}" rel="noopener">'
                f"{html.escape(source_url)}</a></p>"
            )

        tags = ", ".join(
            [
                "china-data-mcp",
                "1688-sourced",
                "rednote-trending",
                f"moq-{moq}",
            ]
        )

        rows.append(
            {
                "Handle": handle,
                "Title": title,
                "Body (HTML)": body_html,
                "Vendor": vendor,
                "Product Category": "Home & Garden > Kitchen & Dining",
                "Type": "Cross-Border Sourced",
                "Tags": tags,
                "Published": "TRUE",
                "Option1 Name": "Edition",
                "Option1 Value": f"Standard ({variants_cnt} Factory SKUs)",
                "Variant SKU": f"CDM-{idx:03d}-{handle[:16].upper()}",
                "Variant Inventory Tracker": "shopify",
                "Variant Inventory Policy": "deny",
                "Variant Fulfillment Service": "manual",
                "Variant Price": f"{price:.2f}",
                "Variant Compare At Price": f"{compare_at:.2f}",
                "Variant Requires Shipping": "TRUE",
                "Variant Taxable": "TRUE",
                "Image Src": image_src,
                "Image Position": "1",
                "Image Alt Text": title,
                "Status": "draft",
            }
        )
    return rows


def export_shopify_csv(rows: list[dict[str, str]], output_path: Path) -> Path:
    """Write mapped rows to a UTF-8 Shopify Product Import CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(SHOPIFY_COLUMNS))
        writer.writeheader()
        for row in rows:
            writer.writerow({col: row.get(col, "") for col in SHOPIFY_COLUMNS})
    return output_path


def build_langchain_tools(client: ApifyActorClient | None = None) -> list[Any]:
    """Optional LangChain tool factory wrapping China Data MCP tools.

    Requires `langchain-core` only when you call this helper in a LangChain/LangGraph agent.
    """
    try:
        from langchain_core.tools import StructuredTool
    except ImportError as exc:
        raise RuntimeError(
            "langchain-core is not installed. Run `pip install langchain-core` to use LangChain tools, "
            "or run this script directly with `--demo` (zero third-party dependencies)."
        ) from exc

    apify = client or ApifyActorClient()

    def _run_dianping(city: str = "上海", keyword: str = "咖啡", max_items: int = 10) -> str:
        items = apify.run_actor_sync(
            "meituan-dianping-scraper",
            {"city": city, "searchKeywords": [keyword], "maxItems": max_items},
            max_items=max_items,
        )
        return json.dumps(items, ensure_ascii=False)

    def _run_rednote(keyword: str = "露营装备", max_items: int = 10) -> str:
        items = apify.run_actor_sync(
            "xiaohongshu-rednote-scraper",
            {"searchKeywords": [keyword], "sort": "most_liked", "maxItems": max_items},
            max_items=max_items,
        )
        return json.dumps(items, ensure_ascii=False)

    def _run_shopify_import(product_urls: list[str], max_items: int = 10) -> str:
        items = apify.run_actor_sync(
            "china-shopify-importer",
            {"productUrls": product_urls, "targetLanguage": "en", "targetCurrency": "USD", "maxItems": max_items},
            max_items=max_items,
        )
        return json.dumps(items, ensure_ascii=False)

    return [
        StructuredTool.from_function(
            func=_run_dianping,
            name="meituan_dianping_scrape",
            description=TOOLS_BY_NAME["meituan_dianping_scrape"].description,
        ),
        StructuredTool.from_function(
            func=_run_rednote,
            name="xiaohongshu_rednote_scrape",
            description=TOOLS_BY_NAME["xiaohongshu_rednote_scrape"].description,
        ),
        StructuredTool.from_function(
            func=_run_shopify_import,
            name="china_shopify_import",
            description=TOOLS_BY_NAME["china_shopify_import"].description,
        ),
    ]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pull Dianping POI + RedNote buzz + 1688/Taobao products and export a Shopify import CSV."
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--demo",
        "--offline-sample",
        dest="demo",
        action="store_true",
        help="Run zero-config offline demo using bundled desensitized samples/ JSON files.",
    )
    mode_group.add_argument(
        "--live",
        action="store_true",
        help="Run live against verified Apify Actors (requires APIFY_TOKEN environment variable).",
    )
    parser.add_argument("--city", default="上海", help="Target city for Dianping POI lookup in live mode.")
    parser.add_argument("--poi-keyword", default="咖啡", help="Keyword for Dianping POI lookup in live mode.")
    parser.add_argument("--rednote-keyword", default="手冲咖啡装备", help="Keyword for RedNote trend lookup in live mode.")
    parser.add_argument(
        "--product-url",
        action="append",
        dest="product_urls",
        default=[],
        help="1688/Taobao product URL(s) for live mode (repeatable).",
    )
    parser.add_argument("--max-items", type=int, default=5, help="Max items per Actor in live mode.")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("shopify_china_import.csv"),
        help="Output path for the generated Shopify Product Import CSV.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    use_demo = args.demo or (not args.live and not os.environ.get("APIFY_TOKEN", "").strip())

    if use_demo:
        datasets = load_offline_samples()
        mode_label = "offline-sample (--demo)"
    else:
        urls = args.product_urls or ["https://detail.1688.com/offer/700000000001.html"]
        datasets = fetch_live_datasets(
            city=args.city,
            poi_keyword=args.poi_keyword,
            rednote_keyword=args.rednote_keyword,
            product_urls=urls,
            max_items=args.max_items,
        )
        mode_label = "live (Apify verified actors)"

    signals = build_market_signals(datasets["dianping_pois"], datasets["rednote_notes"])
    shopify_rows = map_to_shopify_rows(datasets["source_products"], signals)
    out_file = export_shopify_csv(shopify_rows, args.output)

    print(f"[china-data-mcp] Mode: {mode_label}")
    print(
        f"[china-data-mcp] Signals: {signals['poi_count']} Dianping POIs "
        f"(avg score {signals['avg_poi_score']}), {signals['rednote_count']} RedNote notes "
        f"({signals['rednote_total_likes']:,} likes / {signals['rednote_total_collects']:,} saves)"
    )
    print(f"[china-data-mcp] Exported {len(shopify_rows)} Shopify product rows -> {out_file}")
    print()
    print("Need bulk multi-city China datasets or a turnkey 28-column Shopify catalog in 24h?")
    print(f"  - Starter ($49, <=5k rows):   {STARTER_ISSUE_URL}")
    print(f"  - Growth  ($99, <=25k rows):  {GROWTH_ISSUE_URL}")
    print(f"  - Pro     ($199, <=100k rows): {PRO_ISSUE_URL}")
    print("  - NDA / custom brief: support@mailezhi.cn")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
