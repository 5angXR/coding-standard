"""Unit tests for scripts/check.py."""

import tempfile
import unittest
from pathlib import Path

from scripts.check import check_project
from scripts.install import install_profiles
from scripts.lib.manifest import MANIFEST_FILENAME


class TestCheck(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.target_dir = Path(self.temp_dir.name) / "project"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_check_nonexistent_directory(self):
        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_missing_manifest(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_corrupted_manifest(self):
        self.target_dir.mkdir(parents=True, exist_ok=True)
        manifest_path = self.target_dir / MANIFEST_FILENAME
        manifest_path.write_text("invalid [[ toml syntax = {", encoding="utf-8")
        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_healthy_project(self):
        install_profiles(self.target_dir, ["c", "rust"])
        code = check_project(self.target_dir)
        self.assertEqual(code, 0)

    def test_check_missing_managed_file(self):
        install_profiles(self.target_dir, ["c"])
        (self.target_dir / ".clang-format.base").unlink()

        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_modified_managed_file_fails(self):
        install_profiles(self.target_dir, ["c"])
        base_file = self.target_dir / ".clang-format.base"
        base_file.write_text("IndentWidth: 8\n", encoding="utf-8")

        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_missing_compiled_file_fails(self):
        install_profiles(self.target_dir, ["c"])
        (self.target_dir / ".clang-format").unlink()

        code = check_project(self.target_dir)
        self.assertNotEqual(code, 0)

    def test_check_typescript_wrapper_customization_and_missing(self):
        install_profiles(self.target_dir, ["typescript"])

        # Customizing biome.json and tsconfig.json must pass check
        biome_wrapper = self.target_dir / "biome.json"
        tsconfig_wrapper = self.target_dir / "tsconfig.json"
        biome_wrapper.write_text(
            '{"extends": ["./biome.base.json"], "linter": {"enabled": true}}\n', encoding="utf-8"
        )
        tsconfig_wrapper.write_text(
            '{"extends": "./tsconfig.base.json", "include": ["lib/**/*"]}\n', encoding="utf-8"
        )
        self.assertEqual(check_project(self.target_dir), 0)

        # Deleting tsconfig.json must fail check
        tsconfig_wrapper.unlink()
        self.assertNotEqual(check_project(self.target_dir), 0)

        # Restore tsconfig.json and delete biome.json -> must fail
        tsconfig_wrapper.write_text('{"extends": "./tsconfig.base.json"}\n', encoding="utf-8")
        biome_wrapper.unlink()
        self.assertNotEqual(check_project(self.target_dir), 0)

    def test_check_typescript_modified_base_fails(self):
        install_profiles(self.target_dir, ["typescript"])
        (self.target_dir / "biome.base.json").write_text("{}\n", encoding="utf-8")
        self.assertNotEqual(check_project(self.target_dir), 0)


if __name__ == "__main__":
    unittest.main()
