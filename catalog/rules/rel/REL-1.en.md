+++
id = "REL-1"
pack = "release"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Versions follow SemVer and never move"
short = "Releases get SemVer and an annotated tag `vX.Y.Z`; a published version is never moved, overwritten or deleted."
+++

## Rule

Give whatever you release, such as a package, an image, a handbook or a brand,
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), and write the version the same
everywhere; only the prefix follows the tool:

| Where | Format | Example |
| --- | --- | --- |
| Git tag, annotated | `vX.Y.Z` | `v1.4.0`, `v2.0.0-rc.1` |
| Release page | `<Name> vX.Y.Z` | `Example Co app v1.4.0` |
| Package manifest | `X.Y.Z` | `1.4.0` |
| Container image | `X.Y.Z`, optionally also `sha-<commit>` | `registry.example.com/app:1.4.0` |

- Pre-releases are plain SemVer, `X.Y.Z-beta.N` and then `X.Y.Z-rc.N`, marked as pre-releases.
- A published tag, package version or image tag is never moved, overwritten or deleted; a
  correction gets a new version.
- A deployment names an exact version, never `latest`. A moving tag, such as `X.Y` for patch
  updates or a channel for a test instance, exists only beside the exact tags and is documented.
- Before 1.0, a minor version may break; the changelog says so (see REL-2).
- A `CHANGELOG.md` with a section `## [Unreleased]` exists exactly where releases are made.
- A repository whose releases other repositories vendor commits a self-contained `dist/` in the
  tagged commit, as the release contract of Open Conventions (`spec/releases.md` in
  `openconventions/common`) describes; that folder is the only contract with its consumers.

A repository that is only deployed, never consumed, needs no versions until something pins a
fixed state of it.

## Why

Whoever pins or deploys a version must be able to rely on it being the same tomorrow, and on
`v1.2.3`, `1.2.3` and `:1.2.3` meaning the same thing. SemVer tells consumers from the number
alone whether an update may break them, and it sorts pre-releases correctly.

## Example

The `website` repository of a club is deployed from its main branch and has no versions. Its
`handbook` repository tags `v1.3.0`, and the club's repositories vendor its `dist/` at that tag.
A mistake found after the tag is fixed in `v1.3.1`; `v1.3.0` stays as it was.
