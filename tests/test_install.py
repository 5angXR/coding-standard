"""Unit tests for scripts/install.py."""

import tempfile
import unittest
from pathlib import Path

from scripts.check import check_project
from scripts.install import install_profiles, safe_rel_path
from scripts.lib.manifest import load_manifest


class TestInstall(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.target_dir = Path(self.temp_dir.name) / "project"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_single_profile_install(self):
        code = install_profiles(self.target_dir, ["c"])
        self.assertEqual(code, 0)

        # .coding-standard.toml should exist
        manifest = load_manifest(self.target_dir)
        self.assertIsNotNone(manifest)
        assert manifest is not None
        self.assertIn("common", manifest.profiles)
        self.assertIn("c", manifest.profiles)

        # Expected files exist
        self.assertTrue((self.target_dir / ".editorconfig").exists())
        self.assertTrue((self.target_dir / ".clang-format.base").exists())
        self.assertTrue((self.target_dir / ".clang-format").exists())

    def test_multiple_profile_install(self):
        code = install_profiles(self.target_dir, ["rust", "python"])
        self.assertEqual(code, 0)

        manifest = load_manifest(self.target_dir)
        self.assertIsNotNone(manifest)
        assert manifest is not None
        self.assertIn("rust", manifest.profiles)
        self.assertIn("python", manifest.profiles)

        # Check rust files
        self.assertTrue((self.target_dir / "rustfmt.base.toml").exists())
        self.assertTrue((self.target_dir / "rustfmt.toml").exists())

        # Check python files
        self.assertTrue((self.target_dir / "ruff.base.toml").exists())
        self.assertTrue((self.target_dir / "ruff.toml").exists())

    def test_alias_embedded_c(self):
        code = install_profiles(self.target_dir, ["embedded-c"])
        self.assertEqual(code, 0)
        manifest = load_manifest(self.target_dir)
        self.assertIsNotNone(manifest)
        assert manifest is not None
        self.assertIn("c", manifest.profiles)
        self.assertTrue((self.target_dir / ".clang-format").exists())

    def test_invalid_profile(self):
        code = install_profiles(self.target_dir, ["invalid_lang"])
        self.assertNotEqual(code, 0)

    def test_do_not_silently_overwrite_unmanaged_file_without_force(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        custom_editorconfig = self.target_dir / ".editorconfig"
        custom_editorconfig.write_text("# my custom editorconfig\n", encoding="utf-8")

        # Install without force
        code = install_profiles(self.target_dir, ["c"], force=False)
        self.assertEqual(code, 0)

        # Custom content must be preserved!
        self.assertEqual(
            custom_editorconfig.read_text(encoding="utf-8"), "# my custom editorconfig\n"
        )

    def test_force_overwrite(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        custom_editorconfig = self.target_dir / ".editorconfig"
        custom_editorconfig.write_text("# my custom editorconfig\n", encoding="utf-8")

        # Install with force
        code = install_profiles(self.target_dir, ["c"], force=True)
        self.assertEqual(code, 0)

        # Should now have the standard content
        self.assertIn("root = true", custom_editorconfig.read_text(encoding="utf-8"))

    def test_path_traversal_prevention(self):
        with self.assertRaises(ValueError):
            safe_rel_path(self.target_dir, "../../etc/passwd")

    def test_typescript_profile_and_alias_install(self):
        code = install_profiles(self.target_dir, ["ts"])
        self.assertEqual(code, 0)

        manifest = load_manifest(self.target_dir)
        self.assertIsNotNone(manifest)
        assert manifest is not None
        self.assertIn("typescript", manifest.profiles)

        # Base files exist and are SHA-tracked
        self.assertTrue((self.target_dir / "biome.base.json").exists())
        self.assertTrue((self.target_dir / "tsconfig.base.json").exists())
        self.assertIsNotNone(manifest.get_file("biome.base.json"))
        self.assertIsNotNone(manifest.get_file("tsconfig.base.json"))

        # Wrappers exist and are NOT SHA-tracked
        self.assertTrue((self.target_dir / "biome.json").exists())
        self.assertTrue((self.target_dir / "tsconfig.json").exists())
        self.assertIsNone(manifest.get_file("biome.json"))
        self.assertIsNone(manifest.get_file("tsconfig.json"))

        # ast-grep rules cover both typescript and tsx with curr/prev rules
        rules_content = (self.target_dir / ".ast-grep-rules" / "naming.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("id: typescript-naming-current", rules_content)
        self.assertIn("id: tsx-naming-previous", rules_content)

    def test_typescript_preserves_existing_tsconfig(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        custom_tsconfig = self.target_dir / "tsconfig.json"
        custom_content = '{\n  "extends": "./tsconfig.base.json",\n  "include": ["app/**/*"]\n}\n'
        custom_tsconfig.write_text(custom_content, encoding="utf-8")

        code = install_profiles(self.target_dir, ["typescript"], force=False)
        self.assertEqual(code, 0)
        self.assertEqual(custom_tsconfig.read_text(encoding="utf-8"), custom_content)
        self.assertEqual(check_project(self.target_dir), 0)

    def test_incremental_install_retains_ast_grep_languages(self):
        self.assertEqual(install_profiles(self.target_dir, ["c"]), 0)
        self.assertEqual(install_profiles(self.target_dir, ["typescript"]), 0)

        rules_content = (self.target_dir / ".ast-grep-rules" / "naming.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("id: c-naming-current", rules_content)
        self.assertIn("id: typescript-naming-current", rules_content)
        self.assertIn("id: tsx-naming-previous", rules_content)


if __name__ == "__main__":
    unittest.main()
