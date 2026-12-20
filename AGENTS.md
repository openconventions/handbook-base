# AGENTS.md – handbook-base

This repository is part of Open Conventions, a public, neutral standard. It defines the handbook
format and catalogue that organisations inherit.

## Commands

Tools come from the Nix dev shell (`nix develop` or direnv).

- `scripts/check` – the check gate: licences (REUSE), EditorConfig, Markdown, links and anchors,
  typos, JSON Schemas, the catalogue, the unit tests and the freshness of `dist/`. Green before
  every commit.
- `scripts/build` – rebuilds `dist/`, the release organisations vendor. Run it after changing
  `catalog/`, `locales/`, `kit/`, `schemas/` or `tools/`, and commit the result.
- `python3 tools/handbook.py check|build|audit|apply` – the handbook tool; see
  [spec/profiles.md](spec/profiles.md#reference-implementation) and [spec/kit.md](spec/kit.md).

## Hard rules

- Everything is written in English; translations of rules live next to the English file.
- Never name a real organisation, person or customer anywhere in this repository; examples use
  fictional names such as "Example Co" and reserved domains (`example.com`). Open standards,
  platforms and reference tools may be named.
- Normative text uses the BCP 14 key words in capitals only where they are meant normatively.
- Schemas under `schemas/v1/` are a contract: a breaking change needs `schemas/v2/` and a major
  version. `$id` URLs never change.
- Rule IDs are never reused or renumbered; a rule on a different subject gets a new ID, a refined
  or tightened rule a new `revision`. The only exception is one compaction of the IDs before the
  first release, decided in the project handbook (decision 0019).
- Requirements are phrased as outcomes, not as tools; tools appear only as the reference
  implementation.
- Every change goes into `CHANGELOG.md` under "Unreleased".
- Commit, push, tag and publish only on the operator's explicit instruction.
