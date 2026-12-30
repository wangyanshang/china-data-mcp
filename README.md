# China Data MCP Server (`china-data-mcp`)

[![CI](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Apify Identity Verified](https://img.shields.io/badge/Apify-Identity%20Verified%20(7%2F7)-00B388.svg)](https://apify.com/edgy_dock)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-wangyanshang-china-data-mcp-c8848786/badge.svg)](https://www.tensorblock.co/mcp/servers/github-wangyanshang-china-data-mcp-c8848786)
[![china-data-mcp MCP server](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp/badges/score.svg)](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp)


A zero-dependency **Model Context Protocol (MCP) server & CLI** that lets **Claude Desktop, Claude Code, Cursor, Windsurf**, and any MCP-compatible AI agent query structured **China commerce, social media, and local POI data** in one tool call — powered by **7 Identity-Verified Apify Actors** (including the **#1 ranked Actor for Meituan & Dianping** on Apify Store).

No local cookies, no headless browser maintenance, and no third-party Python dependencies — just bring your own free or paid `APIFY_TOKEN`.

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

---

## 1-Minute Setup (Claude Desktop / Claude Code / Cursor / Windsurf)

### 1. Install

Requires **Python 3.10+** (zero third-party dependencies):

```bash
pip install git+https://github.com/wangyanshang/china-data-mcp.git
```

Or run directly without pre-installing via `uvx`:

```bash
uvx --from git+https://github.com/wangyanshang/china-data-mcp.git china-data-mcp
```

### 2. Get your `APIFY_TOKEN`

Sign in to [Apify Console → Integrations](https://console.apify.com/settings/integrations) (free tier includes `$5/mo` platform credit) and copy your personal API token.

### 3. Add to your MCP Client Config

#### Claude Desktop (`claude_desktop_config.json`) / Cursor (`.cursor/mcp.json`) / Windsurf (`mcp_config.json`)

```json
{
  "mcpServers": {
    "china-data": {
      "command": "china-data-mcp",
      "args": ["serve"],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

Or with `uvx` (zero manual install):

```json
{
  "mcpServers": {
    "china-data": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/wangyanshang/china-data-mcp.git",
        "china-data-mcp",
        "serve"
      ],
      "env": {
        "APIFY_TOKEN": "apify_api_YOUR_TOKEN_HERE"
      }
    }
  }
}
```

#### Claude Code CLI

```bash
claude mcp add china-data -e APIFY_TOKEN=apify_api_YOUR_TOKEN_HERE -- china-data-mcp serve
```

### 4. Example Agent Prompts

Once connected, simply ask Claude / Cursor:
- *"Use `meituan_dianping_scrape` to find top-rated specialty coffee shops in Shanghai (`上海`, keyword `咖啡`, `maxItems: 10`) and summarize average spend and top recommended dishes."*
- *"Search RedNote via `xiaohongshu_rednote_scrape` for `露营装备` (camping gear), sorted by `most_liked`, and identify the top 5 product pain points."*
- *"Monitor Weibo public sentiment on keyword `新能源汽车` using `weibo_scrape`."*
- *"Convert these 1688 wholesale offer URLs into English USD Shopify product rows with 2.5x markup using `china_shopify_import`."*

---

## Standalone CLI Usage

You can also invoke any tool directly from your terminal or CI pipelines:

```bash
# List all 7 tools & store links
china-data-mcp list-tools

# Run Meituan/Dianping search directly
export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"
china-data-mcp call meituan_dianping_scrape \
  --args '{"city": "北京", "searchKeywords": ["火锅"], "maxItems": 5}'
```

---

## Done-For-You Bulk China Dataset Export & Custom Scraper ($49–$199 Flat Fee · 24–48h Delivery)

Don't want to configure scrapers, manage proxies, or deduplicate multi-city Chinese datasets yourself?

We provide **turnkey, cleaned, analysis-ready China datasets** for market research firms, cross-border e-commerce teams, brand analysts, and quant/AI researchers:

| Package | Volume & Scope | Deliverables | Flat Fee | Turnaround |
|---|---|---|---|---|
| **Starter Export** | Up to **10,000** cleaned rows (1 platform, up to 3 cities/keywords) | UTF-8 CSV + JSON + summary schema | **$49** | 24–48 hours |
| **Growth Export** | Up to **50,000** cleaned & deduplicated rows (multi-city / multi-keyword + comments or dishes) | CSV + Parquet + JSON | **$99** | 24–48 hours |
| **Enterprise / Custom** | **100,000+** rows, custom fields, EN translation, Shopify 28-col catalog, or recurring scheduled feed | Custom schema + Parquet/CSV + optional private Actor | **$199+** | 48 hours |

**How to order (risk-free):**
1. **Open a structured request** via our [**Custom Dataset Request Form**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml) (or email **`support@mailezhi.cn`** for confidential/NDA briefs).
2. Receive a **free 25–50 row sample** matching your exact schema before paying.
3. Complete secure escrow/settlement via **PayPal, GitHub, or Apify Custom Task** and receive your cleaned dataset within 24–48 hours.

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

## License

[MIT](LICENSE)
