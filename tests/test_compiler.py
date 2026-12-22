"""Unit tests for scripts/lib/compiler.py."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.lib.compiler import (
    compile_ast_grep_rules,
    compile_clang_format,
    compile_ruff,
    compile_rustfmt,
    compile_typescript,
)


class TestCompiler(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.work_dir = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_compile_clang_format_without_override(self):
        base_file = self.work_dir / ".clang-format.base"
        base_file.write_text("IndentWidth: 4\nColumnLimit: 100\n...\n", encoding="utf-8")
        out_file = self.work_dir / ".clang-format"

        compile_clang_format(base_file, None, out_file)
        self.assertTrue(out_file.exists())
        content = out_file.read_text(encoding="utf-8")
        self.assertIn("IndentWidth: 4", content)
        self.assertIn("ColumnLimit: 100", content)

    def test_compile_clang_format_with_override(self):
        base_file = self.work_dir / ".clang-format.base"
        base_file.write_text("IndentWidth: 4\nColumnLimit: 100\n...\n", encoding="utf-8")

        override_file = self.work_dir / ".clang-format.override"
        override_file.write_text("ColumnLimit: 120\nTabWidth: 8\n", encoding="utf-8")

        out_file = self.work_dir / ".clang-format"
        compile_clang_format(base_file, override_file, out_file)

        content = out_file.read_text(encoding="utf-8")
        self.assertIn("IndentWidth: 4", content)
        self.assertIn("ColumnLimit: 120", content)
        self.assertNotIn("ColumnLimit: 100", content)
        self.assertIn("TabWidth: 8", content)

    def test_compile_rustfmt_with_override(self):
        base_file = self.work_dir / "rustfmt.base.toml"
        base_file.write_text('edition = "2021"\nmax_width = 100\n', encoding="utf-8")

        override_file = self.work_dir / "rustfmt.override.toml"
        override_file.write_text("max_width = 120\nhard_tabs = true\n", encoding="utf-8")

        out_file = self.work_dir / "rustfmt.toml"
        compile_rustfmt(base_file, override_file, out_file)

        content = out_file.read_text(encoding="utf-8")
        self.assertIn('edition = "2021"', content)
        self.assertIn("max_width = 120", content)
        self.assertNotIn("max_width = 100", content)
        self.assertIn("hard_tabs = true", content)

    def test_compile_ruff(self):
        base_file = self.work_dir / "ruff.base.toml"
        base_file.write_text("line-length = 100\n", encoding="utf-8")
        default_ruff = self.work_dir / "default_ruff.toml"
        default_ruff.write_text('extend = "ruff.base.toml"\n', encoding="utf-8")

        compile_ruff(base_file, default_ruff, self.work_dir)
        target_ruff = self.work_dir / "ruff.toml"
        self.assertTrue(target_ruff.exists())
        self.assertIn('extend = "ruff.base.toml"', target_ruff.read_text(encoding="utf-8"))

        # If ruff.toml already exists, compile_ruff should not overwrite it
        target_ruff.write_text('extend = "ruff.base.toml"\nline-length = 110\n', encoding="utf-8")
        compile_ruff(base_file, default_ruff, self.work_dir)
        self.assertIn("line-length = 110", target_ruff.read_text(encoding="utf-8"))

    def test_compile_ast_grep_rules_without_override(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('button = "btn"\ncount = "cnt"\n', encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(base_file, None, out_file)
        self.assertTrue(out_file.exists())
        content = out_file.read_text(encoding="utf-8")
        self.assertIn("id: c-naming-button", content)
        self.assertIn("id: rust-naming-button", content)
        self.assertIn("id: python-naming-button", content)
        self.assertIn("建议缩写为 'btn'", content)
        self.assertIn("建议缩写为 'cnt'", content)

    def test_compile_ast_grep_rules_with_override(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('button = "btn"\ncount = "cnt"\n', encoding="utf-8")
        override_file = self.work_dir / "abbreviations.override.toml"
        override_file.write_text('packet = "pkt"\nbutton = ""\n', encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(base_file, override_file, out_file)
        content = out_file.read_text(encoding="utf-8")
        # packet added
        self.assertIn("c-naming-packet", content)
        self.assertIn("建议缩写为 'pkt'", content)
        # button removed
        self.assertNotIn("c-naming-button", content)
        # count retained
        self.assertIn("c-naming-count", content)

    def test_compile_ast_grep_rules_with_languages_filter(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('button = "btn"\n', encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(base_file, None, out_file, languages=["c"])
        content = out_file.read_text(encoding="utf-8")
        self.assertIn("id: c-naming-button", content)
        self.assertNotIn("id: rust-naming-button", content)
        self.assertNotIn("id: python-naming-button", content)

    def test_compile_ast_grep_rules_warning_only_structure(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('button = "btn"\n', encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(base_file, None, out_file, languages=["c"])
        content = out_file.read_text(encoding="utf-8")
        self.assertIn("severity: warning", content)
        self.assertIn("建议缩写为 'btn'", content)
        self.assertIn("preproc_include", content)
        self.assertIn("__builtin_", content)
        # Verify no blind fix or transform
        self.assertNotIn("fix:", content)
        self.assertNotIn("transform:", content)

    def test_compile_typescript(self):
        default_biome = self.work_dir / "default_biome.json"
        default_biome.write_text('{"extends": ["./biome.base.json"]}\n', encoding="utf-8")
        default_tsconfig = self.work_dir / "default_tsconfig.json"
        default_tsconfig.write_text('{"extends": "./tsconfig.base.json"}\n', encoding="utf-8")

        out_dir = self.work_dir / "ts_app"
        out_dir.mkdir()
        compile_typescript(default_biome, default_tsconfig, out_dir)

        biome_target = out_dir / "biome.json"
        tsconfig_target = out_dir / "tsconfig.json"
        self.assertTrue(biome_target.exists())
        self.assertTrue(tsconfig_target.exists())
        self.assertIn("./biome.base.json", biome_target.read_text(encoding="utf-8"))
        self.assertIn("./tsconfig.base.json", tsconfig_target.read_text(encoding="utf-8"))

        # Existing wrappers must not be overwritten
        biome_target.write_text(
            '{"extends": ["./biome.base.json"], "custom": true}\n', encoding="utf-8"
        )
        tsconfig_target.write_text(
            '{"extends": "./tsconfig.base.json", "files": []}\n', encoding="utf-8"
        )
        compile_typescript(default_biome, default_tsconfig, out_dir)
        self.assertIn('"custom": true', biome_target.read_text(encoding="utf-8"))
        self.assertIn('"files": []', tsconfig_target.read_text(encoding="utf-8"))

    def test_compile_ast_grep_rules_for_typescript(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('current = "curr"\nprevious = "prev"\n', encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(base_file, None, out_file, languages=["typescript"])
        content = out_file.read_text(encoding="utf-8")
        self.assertIn("id: typescript-naming-current", content)
        self.assertIn("language: typescript", content)
        self.assertIn("id: tsx-naming-previous", content)
        self.assertIn("language: tsx", content)
        self.assertIn("property_identifier", content)
        self.assertIn("type_identifier", content)
        self.assertIn("shorthand_property_identifier", content)
        self.assertIn("shorthand_property_identifier_pattern", content)
        self.assertIn("private_property_identifier", content)
        self.assertIn("    - pattern: $NAME", content)
        self.assertIn("import_statement", content)
        self.assertIn("export_clause", content)
        self.assertNotIn("export_statement", content)
        self.assertNotIn("id: c-naming-current", content)
        self.assertNotIn("id: rust-naming-current", content)
        self.assertNotIn("id: python-naming-current", content)

    @unittest.skipUnless(shutil.which("ast-grep"), "ast-grep not installed")
    def test_compile_ast_grep_rules_multi_kind_execution(self):
        base_file = self.work_dir / "abbreviations.base.toml"
        base_file.write_text('current = "curr"\nprevious = "prev"\n', encoding="utf-8")
        sgconfig = self.work_dir / "sgconfig.yml"
        sgconfig.write_text("ruleDirs:\n  - .ast-grep-rules\n", encoding="utf-8")
        out_file = self.work_dir / ".ast-grep-rules" / "naming.yml"

        compile_ast_grep_rules(
            base_file,
            None,
            out_file,
            languages=["c", "rust", "typescript"],
        )

        (self.work_dir / "sample.c").write_text(
            '#include "current_header.h"\n'
            "typedef struct CurrentCfg_ { int previous_cnt; } CurrentCfg;\n",
            encoding="utf-8",
        )
        (self.work_dir / "sample.rs").write_text(
            "use crate::current_mod;\nstruct CurrentCfg { previous_cnt: u32 }\n",
            encoding="utf-8",
        )
        (self.work_dir / "sample.ts").write_text(
            'import { currentImport } from "./m";\n'
            "export interface CurrentInterface {\n"
            "  previousProp: number;\n"
            "}\n"
            "export class CurrentService {\n"
            "  #previousPriv = 1;\n"
            "}\n"
            "export function run({ previousShorthand }: { previousShorthand: number }): number {\n"
            "  return previousShorthand;\n"
            "}\n",
            encoding="utf-8",
        )
        (self.work_dir / "sample.tsx").write_text(
            'import { currentHook } from "./h";\n'
            "interface CurrentProps { previousTitle: string }\n"
            "export function View(props: CurrentProps) {\n"
            "  return <div>{props.previousTitle}</div>;\n"
            "}\n",
            encoding="utf-8",
        )

        proc = subprocess.run(
            ["ast-grep", "scan"],
            cwd=str(self.work_dir),
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, f"ast-grep failed:\n{proc.stderr}\n{proc.stdout}")
        out = proc.stdout

        # Excluded imports/includes must not be flagged
        self.assertNotIn("current_header", out)
        self.assertNotIn("current_mod", out)
        self.assertNotIn("currentImport", out)
        self.assertNotIn("currentHook", out)

        # Multi-kind identifiers must be flagged with interpolated $NAME
        for expected in (
            "warning[c-naming-current]: 标识符 'CurrentCfg'",
            "warning[c-naming-previous]: 标识符 'previous_cnt'",
            "warning[rust-naming-current]: 标识符 'CurrentCfg'",
            "warning[rust-naming-previous]: 标识符 'previous_cnt'",
            "warning[typescript-naming-current]: 标识符 'CurrentInterface'",
            "warning[typescript-naming-previous]: 标识符 'previousProp'",
            "warning[typescript-naming-previous]: 标识符 '#previousPriv'",
            "warning[typescript-naming-previous]: 标识符 'previousShorthand'",
            "warning[tsx-naming-current]: 标识符 'CurrentProps'",
            "warning[tsx-naming-previous]: 标识符 'previousTitle'",
        ):
            self.assertIn(expected, out)


if __name__ == "__main__":
    unittest.main()
