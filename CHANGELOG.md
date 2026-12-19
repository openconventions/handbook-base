# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Repository scaffold: dev shell, check gate, licences (REUSE), agent instructions.
- Specification 0.1.0 (draft): rules, profiles, deviations, releases. It states what the build
  and the audit do: languages and fallbacks, generated headers, determinism, rule status, one
  parameter namespace, own rule folders and reserved areas, what counts as a sentence, translated
  deviation headings, when an exception counts, and which audit findings are errors.
- JSON Schemas v1 for rules, profiles (with the `[release]` table of the built release),
  deviations and release manifests; the pack catalogue. Every specification example is validated
  against its schema offline.
- `tools/oc_release.py`, shared by every base: manifest, `SHA256SUMS`, deterministic ZIP, offline
  verification that reports broken manifests, sizes, executable bits and `SHA256SUMS`, and
  `replace_problem`, which lets a build refuse to replace a file, a link, a foreign release or a
  folder of other files.
- Seed catalogue in English and German: precedence (`PRE-1`), agent permissions with the parameter
  `git_autonomy` (`AGT-4`; deploying, production and publishing only on the operator's explicit
  order), no secrets or real personal data (`SEC-2`), material from live systems in
  `private_dir` (`SEC-4`), one authoritative place (`DOC-5`), decision records in
  `decisions_dir` (`DOC-7`), a pinned handbook release with the parameter `handbook_dir`
  (`AGT-3`), automated dependency updates (`DEP-1`, extensible) and Conventional Commits
  (`GIT-1`).
- `locales/en.toml` and `locales/de.toml`: the labels of a built handbook.
- `tools/handbook.py`: `check` validates a profile, its deviations, own rules and the catalogue;
  `build` produces the handbook release deterministically, validates its manifest, replaces only
  an earlier release of the same name and compares with `--check`; `audit` lists deviations,
  audits repositories and their pinned releases and writes the conformance report in Markdown and
  JSON.
- `scripts/build` and `dist/`: the release of handbook-base for vendoring, checked for freshness
  by the gate; `VERSION` must match the catalogue version.
- An example organisation in `tests/fixtures/example-co/` and tests of the handbook tool and the
  release library.
