# Changelog

All notable changes to the `coding-standard` project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-22

### Added
- Added `current = "curr"` and `previous = "prev"` to `profiles/common/abbreviations.base.toml`.
- Added `typescript` profile (alias `ts`) with `biome.base.json`, `biome.json`, `tsconfig.base.json`, and `tsconfig.json` layered via native `extends`.
- Added `docs/languages/typescript.md` covering naming, strict typing, functional style, error/async safety, module boundaries, and tooling commands.
- Added `typescript` and `tsx` `ast-grep` naming rule generation in `scripts/lib/compiler.py` (excluding `import_statement` and `export_clause`).
- Added 2-space indentation section for TypeScript and JavaScript files in `profiles/common/.editorconfig`.

### Changed
- Generalized unmanaged project-editable wrapper handling (`ruff.toml`, `biome.json`, `tsconfig.json`) across `install.py` and `sync.py`.
- Updated `scripts/` internal identifiers from `current` to `curr` (`get_curr_version`, `curr_version`, `curr_table`).

### Fixed
- Expanded `ast-grep` naming rules to match type, field, property, shorthand property, and private property identifiers across C, Rust, TypeScript, and TSX (`field_identifier`, `type_identifier`, `property_identifier`, `shorthand_property_identifier`, `shorthand_property_identifier_pattern`, `private_property_identifier`).
- Resolved all `ruff` lint warnings and formatted `scripts/` and `tests/` against `profiles/python/ruff.base.toml`.

## [0.1.0] - 2026-10-16

### Added
- Initial release of the multi-language coding standard repository.
- Shared engineering principles and code review guidelines in `docs/principles.md` and `docs/code-review.md`.
- Language-specific standards for C (with embedded development addendum), Rust (2021 edition), and Python (3.10+ modern style).
- Standard profile configurations:
  - `common`: `.editorconfig`
  - `c` (alias `embedded-c`): `.clang-format.base`
  - `rust`: `rustfmt.base.toml`
  - `python`: `ruff.base.toml` and `ruff.toml`
- Core tooling scripts in pure Python standard library:
  - `scripts/install.py`: Installs profiles, compiles bases, and generates `.coding-standard.toml` manifest.
  - `scripts/sync.py`: Upgrades managed base configs and regenerates target configs without overwriting local project overrides.
  - `scripts/check.py`: Verifies manifest integrity, profile validity, file hashes, and version alignment.
- Layered override mechanism:
  - Native `extend` support for Ruff.
  - `.base` + `.override` compilation pipeline for clang-format and rustfmt.
- Integration templates for pre-commit hooks and CI pipelines (GitHub Actions, GitLab CI).
- Comprehensive unit test suite with 100% standard library compliance.
