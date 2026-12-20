# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- The kit component `claude-settings` also denies reading and editing SSH host keys, age keys and
  `~/.config/sops/`, and decrypting with `sops` or `age` in the shell. Repositories that have the
  file already add the rules by hand; the check `deny-rules` still requires only its four rules.

## [0.1.0] - 2026-12-20

### Added

- The handbook format (`spec/`): rules in Markdown with TOML front matter, profiles
  (`handbook.toml`) with packs and parameters, amendments that add an organisation's details to a
  catalogue rule, own rules, areas, pages and translations, and comply or explain: explanations for
  `SHOULD` rules and registered exceptions for `MUST` rules.
- Catalogue v0: 73 rules in English and German in 11 packs, three of them `MUST` (AGT-4, SEC-1,
  SEC-2), with 15 parameters.
- The kit (`spec/kit.md`, CC0-1.0): agent skills, templates, configuration and checks, delivered
  as a link into the vendored release, as a copy, or fetched from the release; the reference kit
  (the pack `reference`) for a Nix dev shell, Git hooks, a GitHub Actions workflow, Renovate and
  Claude Code settings.
- JSON Schemas v1 for rules, amendments, profiles, exceptions, repository declarations, kits and
  kit components.
- `tools/handbook.py`, the reference tool: `init`, `init-repository`, `check`, `build`, `audit`
  with a conformance report in Markdown and JSON, and `apply`; documented in
  `docs/reference-tool.md`. The audit advises by default and is a hard gate with `--strict`.
- The skill `adopt-open-conventions`, which lets an agent adopt the bases, move an existing
  handbook onto them, update a vendored release and check the result.

[Unreleased]: https://github.com/openconventions/handbook-base/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/openconventions/handbook-base/releases/tag/v0.1.0
