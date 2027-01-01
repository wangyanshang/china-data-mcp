"""Tests enforcing pure-English, zero-.cn, zero-PII hygiene on docs/ GitHub Pages storefront."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"

CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\uffef\u3000-\u303f]")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
TOKEN_RE = re.compile(r"apify_api_[A-Za-z0-9_-]+")

CONFIDENTIAL_URL = (
    "https://github.com/wangyanshang/china-data-mcp/issues/new?"
    "template=custom-dataset-request.yml&amp;"
    "title=%5BConfidential+Dataset+Order%5D+Private+Intake+%26+Invoice+Request"
)

ACTOR_SLUGS = (
    "meituan-dianping-scraper",
    "xiaohongshu-rednote-scraper",
    "china-shopify-importer",
    "douyin-tiktok-cn-scraper",
    "weibo-scraper",
    "federal-register-rule-monitor",
    "pypi-release-intelligence",
)


class TestDocsStorefront(unittest.TestCase):
    def test_docs_files_pure_english_zero_cn_zero_pii(self) -> None:
        self.assertTrue(DOCS_DIR.is_dir())
        files = sorted(p for p in DOCS_DIR.rglob("*") if p.is_file())
        self.assertTrue(any(p.name == "index.html" for p in files))
        self.assertTrue(any(p.name == ".nojekyll" for p in files))
        for path in files:
            text = path.read_text(encoding="utf-8")
            self.assertEqual(CJK_RE.findall(text), [], f"CJK characters found in {path.name}")
            self.assertNotIn(".cn", text.lower(), f".cn substring found in {path.name}")
            self.assertEqual(EMAIL_RE.findall(text), [], f"Email found in {path.name}")
            self.assertEqual(PHONE_RE.findall(text), [], f"Phone number found in {path.name}")
            real_tokens = [t for t in TOKEN_RE.findall(text) if t != "apify_api_YOUR_TOKEN_HERE"]
            self.assertEqual(real_tokens, [], f"Apify token found in {path.name}")

    def test_index_html_contains_required_packs_cta_actors_and_samples(self) -> None:
        html = (DOCS_DIR / "index.html").read_text(encoding="utf-8")
        for tier in ("$49", "$79", "$99", "$199"):
            self.assertIn(tier, html)
        self.assertIn(CONFIDENTIAL_URL, html)
        for slug in ACTOR_SLUGS:
            self.assertIn(f"https://apify.com/edgy_dock/{slug}", html)
        self.assertEqual(html.count('<details class="sample"'), 5)
        self.assertIn("Release History", html)


if __name__ == "__main__":
    unittest.main()
