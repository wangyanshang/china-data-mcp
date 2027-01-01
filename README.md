# China Data MCP Server (`china-data-mcp`)

[![CI](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml)
[![Storefront](https://img.shields.io/badge/Storefront-Live%20Dataset%20Packs-10B981.svg)](https://wangyanshang.github.io/china-data-mcp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Apify Identity Verified](https://img.shields.io/badge/Apify-Identity%20Verified%20(7%2F7)-00B388.svg)](https://apify.com/edgy_dock)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-wangyanshang-china-data-mcp-c8848786/badge.svg)](https://www.tensorblock.co/mcp/servers/github-wangyanshang-china-data-mcp-c8848786)
[![china-data-mcp MCP server](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp/badges/score.svg)](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp)

> **Live Storefront & Confidential B2B Orders:** Browse all 4 ready-to-ship 2027 China dataset packs (**$49 / $79 / $99 / $199**) and interactive schema previews at **[wangyanshang.github.io/china-data-mcp](https://wangyanshang.github.io/china-data-mcp/)** — or use [**Confidential Mode (leave sensitive keywords blank for private intake)**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BConfidential+Dataset+Order%5D+Private+Intake+%26+Invoice+Request) for a 4h private transfer & PayPal/Invoice link.

A zero-dependency **Model Context Protocol (MCP) server & CLI** that lets **Claude Desktop, Claude Code, Cursor, Windsurf**, and any MCP-compatible AI agent query structured **China commerce, social media, and local POI data** in one tool call — powered by **7 Identity-Verified Apify Actors** (including the **#1 ranked Actor for Meituan & Dianping** on Apify Store).

No local cookies, no headless browser maintenance, and no third-party Python dependencies — just run via `uvx` with your free or paid `APIFY_TOKEN`, test locally with [`examples/`](examples/) and [`samples/`](samples/), or order a turnkey cleaned dataset delivered in 24 hours.

**Quick Navigation:** [Live Storefront](https://wangyanshang.github.io/china-data-mcp/) · [Confidential B2B Order](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BConfidential+Dataset+Order%5D+Private+Intake+%26+Invoice+Request) · [Done-For-You Datasets ($49/$79/$99/$199)](#done-for-you-bulk-china-datasets-49--79--99--199-flat-fee--24h-delivery) · [Schema Samples (`samples/`)](samples/) · [Integration Recipes (`examples/`)](examples/) · [`uvx` 1-Click Setup](#1-click-setup-via-uvx-claude-desktop--cursor--windsurf) · [7 MCP Tools](#included-mcp-tools-7-identity-verified-apify-actors)

---

## Done-For-You Bulk China Datasets ($49 / $79 / $99 / $199 Flat Fee · 24h Delivery)

Need clean, deduplicated, analysis-ready China datasets without managing scrapers, Chinese proxies, or schema normalization? Inspect the 5 schema-aligned sample files below in 10 seconds, then place a 1-click fixed-price order (supports **Confidential Mode** — leave sensitive keywords blank for private intake & 4h PayPal/Invoice link) with a **free 25–50 row sample preview before payment**:

| Tier | Scope & Row Budget | Output Formats & Turnaround | Flat Fee | 1-Click Prefilled Order |
|---|---|---|---:|---|
| **Starter** | China Tier-1 Cities Dining & Specialty Retail **5,000-POI** Dataset (Meituan/Dianping schema) | UTF-8 **CSV / JSON / Parquet** · **24h** | **$49** | [**Order Starter ($49) →**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BStarter%20%2449%5D%20Custom%20China%20Dataset%20%28%E2%89%A45k%20rows%29&labels=custom-dataset,commercial-request) |
| **Growth** | Xiaohongshu (RedNote) & Douyin Consumer Trend Benchmark **10,000-Post** Dataset | **CSV / JSON / Parquet** · **24h** | **$79** | [**Order Growth ($79) →**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BGrowth%20%2479%5D%20RedNote%20%26%20Douyin%2010k%20Benchmark&labels=custom-dataset,commercial-request) |
| **Pro** | 1688-to-Shopify Cross-Border Winning Product **5,000-SKU** Catalog (EN titles + variant pricing) | **28-col Shopify CSV / JSON / Parquet** · **24h** | **$99** | [**Order Pro ($99) →**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BPro%20%2499%5D%201688-to-Shopify%205k%20SKU%20Catalog&labels=custom-dataset,commercial-request) |
| **Custom** | Tailored Multi-City / Custom Keyword Bulk Extraction (**up to 100,000 rows**) | **CSV / JSON / Parquet / Shopify CSV** · **24–48h** | **$199** | [**Order Custom ($199) →**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BCustom%20%24199%5D%20Bulk%20Extraction%20%28%E2%89%A4100k%20rows%29&labels=custom-dataset,commercial-request) |

### 10-Second Schema Inspection (`samples/` · 1:1 Live Actor Schema, 100% Desensitized)

Every file in [`samples/`](samples/) contains 5 synthetic, PII-free JSON records matching our live Apify Actor dataset schemas 1:1:

| Dataset | Sample File (5 Rows) | Backing Verified Actor | Key Fields |
|---|---|---|---|
| **Meituan / Dianping POIs & Deals** | [`samples/meituan_dianping_poi_sample.json`](samples/meituan_dianping_poi_sample.json) | [`meituan-dianping-scraper`](https://apify.com/edgy_dock/meituan-dianping-scraper) (`v0.5.8`, #1 Ranked) | `source, shopId, name, cityName, districtName, areaName, category, avgPrice, avgScore, allCommentNum, shopUrl, dealId, price, latitude, longitude` |
| **Xiaohongshu / RedNote Notes** | [`samples/xiaohongshu_rednote_notes_sample.json`](samples/xiaohongshu_rednote_notes_sample.json) | [`xiaohongshu-rednote-scraper`](https://apify.com/edgy_dock/xiaohongshu-rednote-scraper) (`v0.2.6`) | `source, noteId, title, authorNickname, likedCount, collectedCount, commentCount, noteUrl, userId, createdAt` |
| **1688 / Taobao → Shopify Products** | [`samples/china_shopify_1688_products_sample.json`](samples/china_shopify_1688_products_sample.json) | [`china-shopify-importer`](https://apify.com/edgy_dock/china-shopify-importer) (`v0.1.7`) | `handle, titleEn, vendor, variantsCount, minShopifyPrice, currency, moq, sourceUrl` |
| **Douyin (TikTok China) Videos** | [`samples/douyin_videos_sample.json`](samples/douyin_videos_sample.json) | [`douyin-tiktok-cn-scraper`](https://apify.com/edgy_dock/douyin-tiktok-cn-scraper) (`v0.2.6`) | `source, awemeId, title, authorNickname, diggCount, playCount, commentCount, awemeUrl, userId, createdAt` |
| **Weibo Posts & Hot Topics** | [`samples/weibo_posts_sample.json`](samples/weibo_posts_sample.json) | [`weibo-scraper`](https://apify.com/edgy_dock/weibo-scraper) (`v0.2.6`) | `source_scrape, postId, text, authorName, repostsCount, commentsCount, attitudesCount, postUrl, userId, createdAt` |

**Zero-friction 24h order entry:**
- **1-Click GitHub Order Form (fastest):** [Starter $49](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BStarter%20%2449%5D%20Custom%20China%20Dataset%20%28%E2%89%A45k%20rows%29&labels=custom-dataset,commercial-request) · [Growth $99](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BGrowth%20%2499%5D%20Multi-City%20China%20Dataset%20%28%E2%89%A425k%20rows%29&labels=custom-dataset,commercial-request) · [Pro $199](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BPro%20%24199%5D%20Enterprise%20%2F%20Shopify%20China%20Dataset%20%28%E2%89%A4100k%20rows%29&labels=custom-dataset,commercial-request) · [Blank Form](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml)
- **Confidential / NDA briefs:** Email **`support@mailezhi.cn`** with platform, keywords/cities, target row count, and desired format (`CSV / JSON / Parquet`).

---

## 1-Click Setup via `uvx` (Claude Desktop / Cursor / Windsurf)

Requires **Python 3.10+** (zero third-party dependencies). Get a free `APIFY_TOKEN` (`$5/mo` included platform credit) at [Apify Console → Integrations](https://console.apify.com/settings/integrations).

### Claude Desktop (`claude_desktop_config.json`), Cursor (`.cursor/mcp.json`), or Windsurf (`mcp_config.json`)

```json
{
  "mcpServers": {
    "china-data": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/wangyanshang/china-data-mcp",
        "china-data-mcp"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

### Quick Terminal Test with `uvx` or `pip`

```bash
# Run MCP stdio server directly with uvx (zero pre-install)
APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE" uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp

# Or list all 7 bundled tools
uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp list-tools

# Or install globally via pip
pip install git+https://github.com/wangyanshang/china-data-mcp.git
```

### Claude Code CLI

```bash
claude mcp add china-data -e APIFY_TOKEN=apify_api_YOUR_TOKEN_HERE -- uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp
```

### Integration Recipes (`examples/`)

Ready-to-run drop-in configs and a zero-config Python/LangChain demo pipeline live in [`examples/`](examples/):

- **[`examples/README.md`](examples/README.md)** — End-to-end setup index (`uvx` / `pip install git+...` with zero PyPI dependency) & ready-to-paste agent prompts
- **[`examples/claude_desktop_config.json`](examples/claude_desktop_config.json)** — Claude Desktop 1-click config for Dianping/Meituan POIs & RedNote seeding notes
- **[`examples/cursor_mcp.json`](examples/cursor_mcp.json)** — Cursor IDE `.cursor/mcp.json` config + agent rules for business-district POIs, RedNote & Douyin
- **[`examples/langchain_china_to_shopify.py`](examples/langchain_china_to_shopify.py)** — Pull Dianping POI + RedNote buzz + 1688/Taobao products and export a standard Shopify Product Import CSV (run `--demo` offline in <1s with zero API key using [`samples/`](samples/))

---

## Included MCP Tools (7 Identity-Verified Apify Actors)

All 7 backing Actors are published under the verified [`edgy_dock`](https://apify.com/edgy_dock) creator profile (`Identity Verified` on Apify Store) and called via the official Apify REST endpoint (`https://api.apify.com/v2/acts/edgy_dock~<actor>/run-sync-get-dataset-items`):

| MCP Tool Name | Platform & Ranking | Key Extracted Fields | Apify Store Link |
|---|---|---|---|
| `meituan_dianping_scrape` | **Meituan & Dianping** (**#1 Ranked** for `meituan` & `dianping`) | Restaurant/retail POI profiles, ratings, avg spend, recommended dishes, group deals, city/district/business-area geo | [meituan-dianping-scraper](https://apify.com/edgy_dock/meituan-dianping-scraper) |
| `xiaohongshu_rednote_scrape` | **Xiaohongshu (RedNote / 小红书)** | Notes, titles, body text, tags, likes/collects/shares, creator profiles, comments (zero-config mode) | [xiaohongshu-rednote-scraper](https://apify.com/edgy_dock/xiaohongshu-rednote-scraper) |
| `douyin_tiktok_cn_scrape` | **Douyin (TikTok China / 抖音)** | Trending & keyword videos, play/like/comment/share stats, creator profiles, comments | [douyin-tiktok-cn-scraper](https://apify.com/edgy_dock/douyin-tiktok-cn-scraper) |
| `weibo_scrape` | **Weibo (微博)** | Public opinion posts, hot-search topics, repost/like metrics, user profiles, comments | [weibo-scraper](https://apify.com/edgy_dock/weibo-scraper) |
| `china_shopify_import` | **1688 / Taobao / AliExpress → Shopify** | PII-scrubbed, multi-variant SKU normalization, EN/ES/DE/FR translation, FX markup pricing, 28-col Shopify CSV rows | [china-shopify-importer](https://apify.com/edgy_dock/china-shopify-importer) |
| `us_federal_register_monitor` | **US Federal Register** | Final rules, proposed rules, agency slugs, tariff/trade/compliance filings | [federal-register-rule-monitor](https://apify.com/edgy_dock/federal-register-rule-monitor) |
| `pypi_release_intelligence` | **PyPI Ecosystem** | Package release history, wheel availability, upload timestamps, yanked status | [pypi-release-intelligence](https://apify.com/edgy_dock/pypi-release-intelligence) |

### Example Agent Prompts

Once connected, ask Claude Desktop / Cursor / Windsurf:
- *"Use `meituan_dianping_scrape` to find top-rated specialty coffee shops in Shanghai (`上海`, keyword `咖啡`, `maxItems: 10`) and summarize average spend and top recommended dishes."*
- *"Search RedNote via `xiaohongshu_rednote_scrape` for `露营装备` (camping gear), sorted by `most_liked`, and identify the top 5 product pain points."*
- *"Monitor Weibo public sentiment on keyword `新能源汽车` using `weibo_scrape`."*
- *"Convert these 1688 wholesale offer URLs into English USD Shopify product rows with 2.5x markup using `china_shopify_import`."*

---

## Standalone CLI Usage

```bash
# List all 7 tools & store links
china-data-mcp list-tools

# Run Meituan/Dianping search directly
export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"
china-data-mcp call meituan_dianping_scrape \
  --args '{"city": "北京", "searchKeywords": ["火锅"], "maxItems": 5}'
```

---

## Development & Testing

```bash
git clone https://github.com/wangyanshang/china-data-mcp.git
cd china-data-mcp
python3 -m unittest discover -s tests -v
```

## Privacy & Security

- This package contains **zero hardcoded credentials** and sends requests exclusively to the official Apify REST API (`https://api.apify.com/v2/...`) using your own `APIFY_TOKEN`.
- Only public data endpoints exposed through the verified Apify Actors are accessed.
- Support & custom dataset contact: `support@mailezhi.cn` or [GitHub Issues](https://github.com/wangyanshang/china-data-mcp/issues).

## License

[MIT](LICENSE)
