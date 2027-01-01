"""Tests verifying examples/ JSON configs, Shopify CSV demo pipeline, and zero-PII hygiene."""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = REPO_ROOT / "examples"
EXPECTED_UVX_ARGS = [
    "--from",
    "git+https://github.com/wangyanshang/china-data-mcp",
    "china-data-mcp",
]


class TestExamplesRecipes(unittest.TestCase):
    def test_claude_and_cursor_json_configs_valid_and_use_uvx_git(self) -> None:
        for filename in ("claude_desktop_config.json", "cursor_mcp.json"):
            path = EXAMPLES_DIR / filename
            self.assertTrue(path.is_file(), f"Missing {filename}")
            cfg = json.loads(path.read_text(encoding="utf-8"))
            self.assertIn("mcpServers", cfg)
            server = cfg["mcpServers"]["china-data"]
            self.assertEqual(server["command"], "uvx")
            self.assertEqual(server["args"], EXPECTED_UVX_ARGS)
            self.assertEqual(server["env"]["APIFY_TOKEN"], "apify_api_YOUR_TOKEN_HERE")

    def test_examples_readme_navigation_and_tiers(self) -> None:
        raw = (EXAMPLES_DIR / "README.md").read_text(encoding="utf-8")
        for marker in (
            "uvx --from git+https://github.com/wangyanshang/china-data-mcp china-data-mcp",
            "pip install git+https://github.com/wangyanshang/china-data-mcp.git",
            "claude_desktop_config.json",
            "cursor_mcp.json",
            "langchain_china_to_shopify.py",
            "--demo",
            "$49",
            "$99",
            "$199",
            "support@mailezhi.cn",
        ):
            self.assertIn(marker, raw)

    def test_langchain_china_to_shopify_demo_mode_exports_valid_csv(self) -> None:
        script = EXAMPLES_DIR / "langchain_china_to_shopify.py"
        self.assertTrue(script.is_file())
        required_cols = {
            "Handle",
            "Title",
            "Body (HTML)",
            "Vendor",
            "Variant Price",
            "Image Src",
            "Tags",
            "Status",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            out_csv = Path(tmpdir) / "shopify_demo.csv"
            proc = subprocess.run(
                [sys.executable, str(script), "--demo", "--output", str(out_csv)],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"stderr={proc.stderr} stdout={proc.stdout}")
            self.assertIn("$49", proc.stdout)
            self.assertIn("$99", proc.stdout)
            self.assertIn("$199", proc.stdout)
            self.assertTrue(out_csv.is_file())

            with out_csv.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                self.assertTrue(required_cols.issubset(set(reader.fieldnames or [])))
                rows = list(reader)
            self.assertEqual(len(rows), 5)
            for row in rows:
                self.assertTrue(row["Handle"])
                self.assertTrue(row["Title"])
                self.assertIn("Dianping POIs", row["Body (HTML)"])
                self.assertIn("RedNote seeding notes", row["Body (HTML)"])
                self.assertTrue(row["Vendor"])
                self.assertGreater(float(row["Variant Price"]), 0.0)
                self.assertTrue(row["Image Src"].startswith("https://"))

    def test_examples_offline_sample_flag_alias(self) -> None:
        script = EXAMPLES_DIR / "langchain_china_to_shopify.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            out_csv = Path(tmpdir) / "shopify_offline.csv"
            proc = subprocess.run(
                [sys.executable, str(script), "--offline-sample", "--output", str(out_csv)],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"stderr={proc.stderr}")
            self.assertTrue(out_csv.is_file())

    def test_examples_zero_pii_and_no_real_tokens(self) -> None:
        files = sorted(p for p in EXAMPLES_DIR.rglob("*") if p.is_file())
        self.assertGreaterEqual(len(files), 4)
        for path in files:
            raw = path.read_text(encoding="utf-8")
            emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", raw))
            self.assertTrue(
                emails.issubset({"support@mailezhi.cn"}),
                f"Unexpected email(s) in {path.name}: {emails}",
            )
            real_tokens = [
                tok
                for tok in re.findall(r"apify_api_[A-Za-z0-9_-]+", raw)
                if tok != "apify_api_YOUR_TOKEN_HERE"
            ]
            self.assertEqual(real_tokens, [], f"Real Apify token leaked in {path.name}")
            self.assertEqual(
                re.findall(r"(?<!\d)1[3-9]\d{9}(?!\d)", raw),
                [],
                f"Phone number pattern found in {path.name}",
            )


if __name__ == "__main__":
    unittest.main()
