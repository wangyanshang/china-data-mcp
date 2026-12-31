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
        for marker in ("$49", "$99", "$199", "CSV", "JSON", "Parquet", "support@mailezhi.cn"):
            self.assertIn(marker, readme)
        emails = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", readme))
        self.assertEqual(emails, {"support@mailezhi.cn"})


if __name__ == "__main__":
    unittest.main()
