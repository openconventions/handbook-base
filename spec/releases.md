# Releases

This contract is shared by every base repository of Open Conventions and by every release an
organisation builds from them (handbook, brand, design system).

## The `dist/` contract

- A release MUST be a tag `vX.Y.Z` (a pre-release `vX.Y.Z-<label>` is allowed) whose `dist/` folder
  is the only contract with consumers.
- `dist/manifest.json` MUST validate against [`manifest.schema.json`](../schemas/v1/manifest.schema.json)
  and list every file of `dist/` with its SHA-256 and size, except itself and `SHA256SUMS`,
  which is derived from it.
- Files that must be executable MUST be listed under `executable`; the list MAY be empty but MUST
  be present.
- `dist/SHA256SUMS` SHOULD repeat the hashes in the format of `sha256sum`, including
  `manifest.json`, so anyone can verify a release without tooling; if present, it MUST match.
- A consumer SHOULD verify the vendored files against the manifest offline, without access to the
  source repository.

## Versioning

Versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

| Change | Version |
| --- | --- |
| Removing or renaming a file, a token, a rule ID or a parameter | major |
| A new `MUST` rule, or a rule raised to `MUST` | major, announced one minor version earlier as `SHOULD` |
| A new `revision` of a `MUST` rule that tightens it; a rule moved to another pack | major |
| A new `revision` that refines or loosens a rule; a rule lowered from `MUST` to `SHOULD` | minor |
| A new `SHOULD` or `MAY` rule, a new pack, a wider `applies_to`, a new parameter with a default, a new file | minor |
| Wording, translations, fixes that keep the meaning | patch |

Deprecation comes first: a rule, file or token MUST be marked deprecated for at least one minor
version before a major removes it.

## Changelog

`CHANGELOG.md` MUST follow [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) with the
categories Added, Changed, Deprecated, Removed, Fixed and Security. Organisations MAY translate the
headings. The release notes of a version are its section of the changelog. Every major version
MUST come with migration notes.
