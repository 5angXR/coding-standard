"""Unit tests for scripts/lib/profiles.py."""

import unittest
from pathlib import Path

from scripts.lib.profiles import (
    AVAILABLE_PROFILES,
    get_profile_files,
    normalize_profile_name,
    validate_profiles,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestProfiles(unittest.TestCase):
    def test_normalize_profile_name(self):
        self.assertEqual(normalize_profile_name("embedded-c"), "c")
        self.assertEqual(normalize_profile_name("C"), "c")
        self.assertEqual(normalize_profile_name("RUST"), "rust")
        self.assertEqual(normalize_profile_name("python"), "python")
        self.assertEqual(normalize_profile_name("ts"), "typescript")
        self.assertEqual(normalize_profile_name("TypeScript"), "typescript")

    def test_validate_profiles(self):
        valid, invalid = validate_profiles(
            ["c", "embedded-c", "rust", "typescript", "ts", "nonexistent"]
        )
        self.assertIn("c", valid)
        self.assertIn("rust", valid)
        self.assertIn("typescript", valid)
        self.assertEqual(invalid, ["nonexistent"])
        # embedded-c normalized to c and ts normalized to typescript, then deduplicated
        self.assertEqual(valid.count("c"), 1)
        self.assertEqual(valid.count("typescript"), 1)
        self.assertIn("typescript", AVAILABLE_PROFILES)

    def test_get_profile_files(self):
        c_files = get_profile_files("c")
        self.assertTrue(any(f.src_rel_path == ".clang-format.base" for f in c_files))
        self.assertFalse(any(f.src_rel_path == "c-naming.yml" for f in c_files))

        rust_files = get_profile_files("rust")
        self.assertTrue(any(f.src_rel_path == "rustfmt.base.toml" for f in rust_files))
        self.assertFalse(any(f.src_rel_path == "rust-naming.yml" for f in rust_files))

        python_files = get_profile_files("python")
        self.assertTrue(any(f.src_rel_path == "ruff.base.toml" for f in python_files))
        self.assertFalse(any(f.src_rel_path == "python-naming.yml" for f in python_files))

        common_files = get_profile_files("common")
        self.assertTrue(any(f.src_rel_path == ".editorconfig" for f in common_files))
        self.assertTrue(any(f.src_rel_path == "sgconfig.yml" for f in common_files))
        self.assertTrue(any(f.src_rel_path == "abbreviations.base.toml" for f in common_files))

        ts_files = get_profile_files("typescript")
        ts_paths = {f.src_rel_path for f in ts_files}
        self.assertEqual(
            ts_paths,
            {"biome.base.json", "biome.json", "tsconfig.base.json", "tsconfig.json"},
        )

    def test_abbreviations_include_curr_and_prev(self):
        abbr_file = REPO_ROOT / "profiles" / "common" / "abbreviations.base.toml"
        content = abbr_file.read_text(encoding="utf-8")
        self.assertIn('current = "curr"', content)
        self.assertIn('previous = "prev"', content)


if __name__ == "__main__":
    unittest.main()
