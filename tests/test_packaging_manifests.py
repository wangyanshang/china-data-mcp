"""Tests verifying packaging, uvx entrypoint, smithery.yaml, glama.json, and README privacy hygiene."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestPackagingAndManifests(unittest.TestCase):
    def test_glama_manifest_valid(self) -> None:
        glama = json.loads((REPO_ROOT / "glama.json").read_text(encoding="utf-8"))
        self.assertEqual(glama["$schema"], "https://glama.ai/mcp/schemas/server.json")
        self.assertIn("wangyanshang", glama["maintainers"])

    def test_smithery_yaml_contains_stdio_start_command(self) -> None:
        raw = (REPO_ROOT / "smithery.yaml").read_text(encoding="utf-8")
        self.assertIn("startCommand:", raw)
        self.assertIn("type: stdio", raw)
        self.assertIn("configSchema:", raw)
        self.assertIn("apifyToken", raw)
        self.assertIn("china-data-mcp", raw)

    def test_pyproject_defines_uvx_script_entrypoint(self) -> None:
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn("[project.scripts]", pyproject)
        self.assertIn('china-data-mcp = "china_data_mcp.cli:main"', pyproject)

    def test_readme_has_uvx_dataset_tiers_and_zero_personal_email(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp", readme)
        for marker in (
            "$49",
            "$99",
            "$199",
            "CSV",
            "JSON",
            "Parquet",
            "support@mailezhi.cn",
            "template=custom-dataset-request.yml&title=%5BStarter",
            "template=custom-dataset-request.yml&title=%5BGrowth",
            "template=custom-dataset-request.yml&title=%5BPro",
            "samples/meituan_dianping_poi_sample.json",
            "samples/xiaohongshu_rednote_notes_sample.json",
            "samples/china_shopify_1688_products_sample.json",
            "samples/douyin_videos_sample.json",
            "samples/weibo_posts_sample.json",
        ):
            self.assertIn(marker, readme)
        emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", readme))
        self.assertEqual(emails, {"support@mailezhi.cn"})

    def test_five_sample_json_files_match_live_actor_schemas_and_have_zero_pii(self) -> None:
        expected_schemas = {
            "meituan_dianping_poi_sample.json": {
                "source", "shopId", "name", "cityName", "avgPrice", "avgScore", "shopUrl",
                "districtName", "areaName", "category", "allCommentNum", "dealId", "dealUrl",
                "title", "price", "originalPrice", "soldCount", "cityId", "pinyin", "province",
                "latitude", "longitude",
            },
            "xiaohongshu_rednote_notes_sample.json": {
                "source", "noteId", "title", "authorNickname", "likedCount", "collectedCount",
                "commentCount", "noteUrl", "commentId", "userId", "createdAt",
            },
            "china_shopify_1688_products_sample.json": {
                "handle", "titleEn", "currency", "variantsCount", "minShopifyPrice",
                "sourceUrl", "vendor", "moq",
            },
            "douyin_videos_sample.json": {
                "source", "awemeId", "title", "authorNickname", "diggCount", "playCount",
                "commentCount", "awemeUrl", "commentId", "userId", "createdAt",
            },
            "weibo_posts_sample.json": {
                "source_scrape", "postId", "text", "authorName", "repostsCount", "commentsCount",
                "attitudesCount", "postUrl", "commentId", "userId", "createdAt",
            },
        }
        samples_dir = REPO_ROOT / "samples"
        self.assertTrue(samples_dir.is_dir())
        for filename, expected_keys in expected_schemas.items():
            raw = (samples_dir / filename).read_text(encoding="utf-8")
            self.assertEqual(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw), [])
            self.assertEqual(re.findall(r"apify_api_[A-Za-z0-9_-]+", raw), [])
            self.assertEqual(re.findall(r"(?<!\d)1[3-9]\d{9}(?!\d)", raw), [])
            rows = json.loads(raw)
            self.assertIsInstance(rows, list)
            self.assertEqual(len(rows), 5, f"{filename} must have 5 rows")
            for row in rows:
                self.assertEqual(set(row.keys()), expected_keys, f"Schema mismatch in {filename}")

    def test_version_0_2_0_consistent(self) -> None:
        from china_data_mcp import __version__

        self.assertEqual(__version__, "0.2.0")
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('version = "0.2.0"', pyproject)


if __name__ == "__main__":
    unittest.main()
