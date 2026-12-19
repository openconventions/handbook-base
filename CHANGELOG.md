# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Repository scaffold: dev shell, check gate, licences (REUSE), agent instructions.
- Specification 0.1.0 (draft): rules, profiles, deviations, releases.
- JSON Schemas v1 for rules, profiles, deviations and release manifests; the pack catalogue.
- Offline validation of every specification example against its schema.
- `tools/oc_release.py`: manifest, `SHA256SUMS`, offline verification and deterministic ZIP of a
  release, shared by every base.
