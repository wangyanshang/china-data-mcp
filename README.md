# China Data MCP Server (`china-data-mcp`)

[![CI](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/wangyanshang/china-data-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Apify Identity Verified](https://img.shields.io/badge/Apify-Identity%20Verified%20(7%2F7)-00B388.svg)](https://apify.com/edgy_dock)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-wangyanshang-china-data-mcp-c8848786/badge.svg)](https://www.tensorblock.co/mcp/servers/github-wangyanshang-china-data-mcp-c8848786)
[![china-data-mcp MCP server](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp/badges/score.svg)](https://glama.ai/mcp/servers/wangyanshang/china-data-mcp)

A zero-dependency **Model Context Protocol (MCP) server & CLI** that lets **Claude Desktop, Claude Code, Cursor, Windsurf**, and any MCP-compatible AI agent query structured **China commerce, social media, and local POI data** in one tool call — powered by **7 Identity-Verified Apify Actors** (including the **#1 ranked Actor for Meituan & Dianping** on Apify Store).

No local cookies, no headless browser maintenance, and no third-party Python dependencies — just run via `uvx` with your free or paid `APIFY_TOKEN`, or order a turnkey cleaned dataset delivered in 24 hours.

---

## Done-For-You Bulk China Datasets ($49–$199 Flat Fee · 24h Delivery)

Need clean, deduplicated, analysis-ready China datasets without managing scrapers, Chinese proxies, or schema normalization? Order a fixed-price batch export with a **free 25–50 row sample preview before payment**:

| Tier | Scope & Row Budget | Output Formats | Flat Fee | Turnaround |
|---|---|---|---:|---|
| **Starter Batch** | Up to **10,000** cleaned rows (1 platform, up to 3 cities or keywords) | UTF-8 **CSV + JSON** | **$49** | **24 hours** |
| **Growth Batch** | Up to **50,000** cleaned & deduplicated rows (multi-city / multi-keyword + comments or deals) | **CSV + JSON + Parquet** | **$99** | **24 hours** |
| **Enterprise / Custom** | **100,000+** rows, EN translation, 28-col Shopify catalog, custom schema, or recurring feed | **Parquet + CSV + JSON** | **$199** | **24–48 hours** |

### Desensitized Sample Output Previews

<details open>
<summary><strong>1. Meituan / Dianping POIs</strong> (<code>shopId, name, cityName, districtName, category, avgScore, avgPrice, allCommentNum, dealsCount</code>)</summary>

```json
{"source":"search","shopId":"H6jEARbpZrXRecCg","name":"Siji Minfu Roast Duck (Qianmen)","cityName":"北京","districtName":"西城区","category":"烤鸭","avgScore":4.7,"avgPrice":159.0,"allCommentNum":12480,"dealsCount":6,"shopUrl":"https://www.dianping.com/shop/H6jEARbpZrXRecCg"}
```

</details>

<details>
<summary><strong>2. Xiaohongshu / RedNote Notes</strong> (<code>noteId, title, authorNickname, likedCount, collectedCount, commentCount, noteUrl</code>)</summary>

```json
{"source":"search","noteId":"67890abcdef1234567890abc","title":"Minimalist Winter Barrier Cream Wear Test","authorNickname":"SkincareLab_CN","likedCount":12400,"collectedCount":3890,"commentCount":412,"noteUrl":"https://www.xiaohongshu.com/explore/67890abcdef1234567890abc"}
```

</details>

<details>
<summary><strong>3. Douyin / Weibo Trends</strong> (<code>source, postId, title/text, author, playCount/repostsCount, commentCount, likeCount</code>)</summary>

```json
{"source":"search","platform":"douyin","awemeId":"7451234567890123456","title":"2026 Camping Espresso Maker Field Review","authorNickname":"OutdoorGearCN","playCount":482000,"diggCount":18600,"commentCount":940}
```

</details>

<details>
<summary><strong>4. 1688 / Taobao → Shopify 28-Col Feed</strong> (<code>handle, titleEn, vendor, variantsCount, minShopifyPrice, currency, moq</code>)</summary>

```json
{"handle":"portable-titanium-pour-over-kettle","titleEn":"Portable Titanium Pour-Over Coffee Kettle (600ml)","vendor":"CN-FACTORY-042","variantsCount":4,"minShopifyPrice":34.9,"currency":"USD","moq":20,"sourceUrl":"https://detail.1688.com/offer/700000000001.html"}
```

</details>

**Zero-friction 24h order entry:**
- **GitHub Structured Form (fastest):** [**Open a Custom Dataset Request Issue →**](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml)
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
