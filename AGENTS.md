# AGENTS.md – handbook-base

This repository is part of Open Conventions, a public, neutral standard. It defines the handbook
format and catalogue that organisations adopt: they vendor a release and build their own handbook
from it.

Read `.agents/handbook.md` first: it is the handbook of the project, vendored in
`external/handbook/`. Before you change a convention, read the
[roadmap](https://github.com/openconventions/handbook/blob/main/docs/roadmap.md) and the
[decisions](https://github.com/openconventions/handbook/blob/main/docs/decisions/README.md) too.

@.agents/handbook.md

## Commands

Tools come from the Nix dev shell (`nix develop` or direnv).

- `scripts/check` – the check gate: licences (REUSE), EditorConfig, Markdown, links and anchors,
  typos, JSON Schemas, the catalogue, the unit tests and the freshness of `dist/`. Green before
  every commit.
- `scripts/build` – rebuilds `dist/`, the release organisations vendor. Run it after changing
  `catalog/`, `locales/`, `kit/`, `schemas/`, `skills/`, `spec/`, `docs/` or `tools/`, and commit
  the result.
- `python3 tools/handbook.py init|init-repository|check|build|update|audit|apply [--json]` – the handbook
  tool; see [docs/reference-tool.md](docs/reference-tool.md),
  [spec/profiles.md](spec/profiles.md#tools) and [tooling][common-tooling] of common. Every error it
  reports carries a hint how to fix it; the tests fail on one without. `tools/handbook.py` is the
  entry point; the code is in the package `tools/handbook_tool/` (the modules are listed in the
  reference documentation).
- `vendir sync --lazy=false` – vendors the release of common, pinned to its tag in `vendir.yml`, into
  `external/common/`, where the tool and the build take `oc_release.py`, `oc_tools.py` and the
  manifest and findings schemas from; never edit it. To try an unreleased change of common, point
  `vendir.yml` at `../common/dist` for the time of the work: `scripts/check` then also compares
  `external/common/` with that folder; release common and pin the new tag before committing.
- `skills/adopt-open-conventions/` – the adoption skill for agents, shipped in `dist/`; keep it in
  step with the tools and the specification of every base.
- `scripts/release` – makes the release of the version in `VERSION` after the gate; `--dry-run`
  tries it, and only `--publish` pushes the tag and publishes.

## Shared parts

The release library `oc_release.py`, the code the tools share `oc_tools.py`, the manifest and
findings schemas and the specifications shared by every base live in [common][common]. This
repository vendors its release with vendir into `external/common/`, pinned to a tag `vX.Y.Z`, and
`scripts/check` verifies it against its manifest. Every release of handbook-base ships
`tools/oc_release.py` and `tools/oc_tools.py`, the schemas of common in `schemas/common/v1/` and its
specification in `spec/common/`, so a vendored handbook-base needs nothing else and its hints and
the adoption skill point into it.

## Hard rules

- Translations of rules live next to the English file.
- Normative text uses the BCP 14 key words in capitals only where they are meant normatively.
- Schemas under `schemas/v1/` are a contract: a breaking change needs `schemas/v2/` and a major
  version. `$id` URLs never change.
- Rule IDs are never reused or renumbered; a rule on a different subject gets a new ID, a refined or
  tightened rule a new `revision`. The only exception is one compaction of the IDs before the first
  release, decided in the project handbook (decision 0019).
- How `handbook.py` behaves (its limits, mechanics and command lines) goes into
  `docs/reference-tool.md`, not into `spec/` (decision 0031 of the project handbook).
- `vendir sync --lazy=false` copies the logo from a release of `brand` into `external/brand/`, only
  for the pages for people; it stays out of `dist/`.

## Deviations from the handbook

Deviations of this repository are in `repository.toml`.

[common]: https://github.com/openconventions/common
[common-tooling]: external/common/spec/tooling.md
