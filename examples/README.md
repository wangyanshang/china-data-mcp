# China Data MCP — Integration Recipes & Examples (`examples/`)

Zero-PyPI-dependency recipes for connecting **`china-data-mcp`** to **Claude Desktop**, **Cursor IDE**, and **Python / LangChain** pipelines — powered by 7 Identity-Verified Apify Actors (`edgy_dock`, including `#1` ranked Meituan & Dianping).

> **Zero-install startup (no PyPI account/mirror required):**
> ```bash
> APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE" uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp
> ```
> **Or install directly from GitHub with `pip`:**
> ```bash
> pip install git+https://github.com/wangyanshang/china-data-mcp.git
> ```
> Get a free Apify token (`$5/mo` included credit) at [Apify Console → Integrations](https://console.apify.com/settings/integrations).

---

## Recipe Index

| # | Recipe | Target Client / Stack | What It Demonstrates |
|---:|---|---|---|
| 1 | [`claude_desktop_config.json`](claude_desktop_config.json) | **Claude Desktop** | 1-click `uvx` MCP setup + ready-to-paste prompts for **Dianping/Meituan POI ratings & reviews** + **Xiaohongshu (RedNote) product-seeding notes** |
| 2 | [`cursor_mcp.json`](cursor_mcp.json) | **Cursor IDE** | `.cursor/mcp.json` drop-in config + Cursor Agent rule/prompt for **business-district Dianping POIs** + **RedNote / Douyin trend research** |
| 3 | [`langchain_china_to_shopify.py`](langchain_china_to_shopify.py) | **Python / LangChain** | End-to-end pipeline pulling **Dianping POI + RedNote buzz + 1688/Taobao products** and exporting a **standard Shopify Product Import CSV** (`--demo` offline mode runs in <1s with zero API key using [`../samples/`](../samples/)) |

---

## 1. Claude Desktop (`examples/claude_desktop_config.json`)

### Setup
1. Copy [`examples/claude_desktop_config.json`](claude_desktop_config.json) into your Claude Desktop config file:
   - **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
2. Replace `apify_api_YOUR_TOKEN_HERE` with your `APIFY_TOKEN` and restart Claude Desktop.

### Ready-to-Use Claude Desktop Prompts

- **Dianping / Meituan POI Ratings & Deal Benchmark:**
  > *"Call `meituan_dianping_scrape` for city `上海` with `searchKeywords: ["精品咖啡"]`, `sort: "rating"`, `maxItems: 15`. Group the POIs by `districtName` and `areaName`, summarize average `avgPrice`, `avgScore`, and `allCommentNum`, and highlight venues with active group deals."*
- **Xiaohongshu (RedNote) Product-Seeding Sentiment:**
  > *"Use `xiaohongshu_rednote_scrape` with `searchKeywords: ["露营咖啡装备"]`, `sort: "most_liked"`, `maxItems: 20`. Rank the top posts by `likedCount + collectedCount`, extract recurring product selling points, and propose 3 product bundle ideas."*
- **Cross-Platform Brand Audit (Dianping + RedNote):**
  > *"First call `meituan_dianping_scrape` for `成都` keyword `川味火锅` (`maxItems: 10`), then call `xiaohongshu_rednote_scrape` for `成都太古里火锅` (`maxItems: 10`). Compare offline Dianping `avgScore` vs. online RedNote buzz (`likedCount`/`collectedCount`)."*

---

## 2. Cursor IDE (`examples/cursor_mcp.json`)

### Setup
1. Copy [`examples/cursor_mcp.json`](cursor_mcp.json) to `.cursor/mcp.json` inside your project root (or `~/.cursor/mcp.json` globally).
2. Set your `APIFY_TOKEN` in the `"env"` block and refresh MCP servers in **Cursor Settings → MCP**.

### Recommended Cursor Agent Rule / Prompt (`.cursor/rules/china-data.mdc`)

```markdown
When the user asks for China local business, social trend, or 1688/Taobao product data:
1. Use `meituan_dianping_scrape` for Meituan/Dianping district POI benchmarks (`city`, `searchKeywords`, `maxItems`).
2. Use `xiaohongshu_rednote_scrape` for RedNote (小红书) consumer reviews and seeding velocity.
3. Use `douyin_tiktok_cn_scrape` for Douyin (抖音) short-video trend counts (`diggCount`, `playCount`, `commentCount`).
4. Never fabricate Chinese venue scores, prices, or engagement numbers — inspect returned JSON fields directly.
```

### Example Cursor Composer Prompt
> *"Query `meituan_dianping_scrape` (`city: "深圳"`, `searchKeywords: ["烘焙"]`, `maxItems: 10`), `xiaohongshu_rednote_scrape` (`searchKeywords: ["深圳烘焙探店"]`, `maxItems: 10`), and `douyin_tiktok_cn_scrape` (`searchKeywords: ["深圳面包店"]`, `maxItems: 10`), then generate a clean TypeScript market-sizing JSON fixture under `data/shenzhen_bakery_snapshot.json`."*

---

## 3. Python / LangChain → Shopify CSV (`examples/langchain_china_to_shopify.py`)

### Run Instantly Offline (`--demo` / `--offline-sample`, Zero API Token Required)

```bash
python3 examples/langchain_china_to_shopify.py --demo --output /tmp/shopify_china_demo.csv
```

This reads the 100% desensitized, schema-aligned files in [`../samples/`](../samples/):
- `samples/meituan_dianping_poi_sample.json`
- `samples/xiaohongshu_rednote_notes_sample.json`
- `samples/china_shopify_1688_products_sample.json`

and outputs a standard Shopify Product Import CSV (`Handle`, `Title`, `Body (HTML)`, `Vendor`, `Variant Price`, `Image Src`, `Tags`, `Status`, etc.) enriched with offline POI demand context and RedNote seeding heat scores.

### Run Live with Your `APIFY_TOKEN` (or Plug Into LangChain)

```bash
export APIFY_TOKEN="apify_api_YOUR_TOKEN_HERE"
python3 examples/langchain_china_to_shopify.py \
  --live \
  --city "上海" \
  --poi-keyword "咖啡" \
  --rednote-keyword "手冲咖啡装备" \
  --product-url "https://detail.1688.com/offer/700000000001.html" \
  --output /tmp/shopify_china_live.csv
```

You can also import `build_langchain_tools()` from `examples/langchain_china_to_shopify.py` inside any LangChain / LangGraph agent when `langchain-core` is installed.

---

## Need Bulk Cleaned Datasets Without Running Scrapers? ($49 / $99 / $199 · 24h)

For large multi-city exports (up to 100,000 deduplicated rows) or custom 28-column Shopify catalogs with free 25–50 row sample verification before payment:

- [**Starter ($49)** — ≤5,000 cleaned rows (24h CSV/JSON/Parquet)](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BStarter%20%2449%5D%20Custom%20China%20Dataset%20%28%E2%89%A45k%20rows%29&labels=custom-dataset,commercial-request)
- [**Growth ($99)** — ≤25,000 multi-city / multi-keyword rows (24h)](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BGrowth%20%2499%5D%20Multi-City%20China%20Dataset%20%28%E2%89%A425k%20rows%29&labels=custom-dataset,commercial-request)
- [**Pro ($199)** — ≤100,000 rows + EN translation & Shopify 28-column catalog](https://github.com/wangyanshang/china-data-mcp/issues/new?template=custom-dataset-request.yml&title=%5BPro%20%24199%5D%20Enterprise%20%2F%20Shopify%20China%20Dataset%20%28%E2%89%A4100k%20rows%29&labels=custom-dataset,commercial-request)
- Confidential / NDA briefs: **`support@mailezhi.cn`**
