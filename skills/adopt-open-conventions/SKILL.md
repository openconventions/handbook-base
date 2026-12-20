---
name: adopt-open-conventions
description: Adopts Open Conventions for an organisation, updates an adoption or checks its conformance. Sets up the handbook of rules for people and AI agents (handbook-base), and where needed the brand (brand-base) and the design system (design-system-base), as vendored releases that the tools check, build and audit. Use when asked to adopt, introduce, set up or migrate to Open Conventions, a handbook, brand or design system built on these bases; to update a vendored release of a base or of the organisation's handbook; or to check whether repositories follow the handbook.
license: CC-BY-4.0
---

# Adopt Open Conventions

Open Conventions has three bases. Each ships a release (`dist/`) that an organisation vendors
and builds its own release from: a **handbook** of rules for people and agents, a **brand**
(logos, icons, colours, fonts) and a **design system** (tokens for products). Every repository of
the organisation then vendors the organisation's releases. You make the choices with the people;
the tools prove the result.

Use this skill for three jobs: **adopt** (nothing exists yet), **update** (a vendored release
has a new version) and **check** (run the checks and the audit, fix the findings).

## Ground rules

- Ask before you write anything (step 2). Owner facts and legal choices belong to the people:
  never invent the organisation's name, licence, copyright holder, approvers or deviations.
- Never edit files in `external/` or `dist/`: they are vendored or generated. Fix the sources.
- The tools never replace a file; `init --force` only adds missing ones. Do the same by hand.
- Commit, push or publish only as far as the people allow; once the handbook exists, its rule
  `AGT-4` and parameter `git_autonomy` say how far.
- Run every tool with `--json` and work from its findings (see "Read the findings").

## 1. Decide the shape

1. **Which bases?**
   - Handbook only: always the start, and enough for an organisation without a visual identity in
     files.
   - Plus brand: the organisation has a logo or colours that websites, apps or documents use.
   - Plus design system: products with a user interface share tokens; it needs a brand.
2. **One repository or several?**
   - Several (default once there is more than one product or team): one repository each for the
     handbook, the brand and the design system, each releasing `dist/`; every other repository
     vendors those releases.
   - One: a small organisation or a single product keeps everything in one repository; read
     [references/one-repository.md](references/one-repository.md).
3. **Brand and design system separate or embedded?** Separate when more than one product uses
   them; embedded in `design/` of the one product that uses them otherwise. A design system
   moves from embedded to separate when a second product needs it.

## 2. Ask the people

Ask in one batch, explain each choice and give your recommendation; settle technical details
yourself.

| Question | Becomes |
| --- | --- |
| Name of the organisation, and the owner of its repositories on the Git host | `init --name`, `--release <owner>/handbook` |
| Language of the handbook (BCP 47, such as `en` or `de`) | `--language` |
| Licence of the organisation's own texts and the copyright holder. A legal choice: for example `CC-BY-4.0` (shareable with attribution, like the catalogue), `CC0-1.0`, or `LicenseRef-<Name>` for own terms such as "all rights reserved", whose text the people supply | `--licence`, `--copyright` |
| Packs beyond `core`, such as `software` for repositories with code (list in `catalog/catalog.toml` of handbook-base) | `--packs` |
| How far agents may go in Git: `propose`, `local` (default), `branch` or `merge` | `params.git_autonomy` |
| Which repositories follow the handbook, each with kind (`code`, `docs`, `assets`, `data`, `infra`) and visibility | `init-repository --kind --visibility` |
| Brand: who owns the artwork, which SVG sources exist, the licence of the brand files, sub-brands | [references/brand.md](references/brand.md) |
| Design system: which products, outputs, modes such as dark or high contrast | [references/design-system.md](references/design-system.md) |
| Where the bases come from: a Git tag (default) or a local folder | `--source`, `--ref` |

## 3. Set up

Follow the reference of each base in this order, each with its exact commands:

1. [references/handbook.md](references/handbook.md): `init`, vendoring with vendir, `check`,
   `build`, the handbook repository following its own release, then `init-repository` and
   `apply` in every repository and the `audit`.
2. [references/brand.md](references/brand.md), if the organisation has a brand.
3. [references/design-system.md](references/design-system.md), if it has a design system.

Fill in what the skeletons leave open (parameters, own rules, deviations, artwork) only with the
people's answers, and run the checks after each change.

## Read the findings

With `--json` every command prints one object: `ok`, and `findings` with `level`, `where`,
`message` and `hint` ([tooling](https://github.com/openconventions/handbook-base/blob/main/spec/tooling.md)).
Exit code 0 means no errors, 1 errors found, 2 a wrong command line or a tool that could not run.

1. Fix every `error`. Its `hint` names the file and the field; change that, never the vendored
   release, and run the command again until `ok` is `true`.
2. Look at every `warning`: fix it, or tell the people why it stays (for example a placeholder
   licence text until they deliver the terms).
3. `note` is information, such as a language fallback or a file written.
4. Exit code 2: correct the command line from the hint, or provide what is missing (Python with
   `jsonschema`, a vendored release, network for `ds.py install`).
5. When a hint is not enough, read the specification section the message names.

## Update a vendored release

1. Read the new release's `CHANGELOG.md`: Changed, Deprecated, Removed and, for a major
   version, the migration notes.
2. Change the `ref` (or the source folder) in `vendir.yml` and run `vendir sync`.
3. For handbook-base, set `standard.version` in `handbook.toml` to the new `VERSION`; `check`
   reports the mismatch.
4. Run `check --json`, `build`, `apply` and the `audit`, and fix the findings. Exceptions for a
   rule with a new revision no longer count: review them with the people and record the new
   revision.
5. Raise the organisation's own `VERSION` by the rules of
   [releases](https://github.com/openconventions/handbook-base/blob/main/spec/releases.md#versioning),
   build, and let the repositories update their vendored copy the same way.

## Definition of done

- `check --json` of every tool reports `ok: true`; `build` passes and `build --check` is up to
  date.
- `apply --check` passes in every repository that follows the handbook.
- `audit --json` over the handbook repository and every repository reports `ok: true`; the people
  know every remaining warning and agreed with it.
- `reuse lint` passes in every repository that follows REUSE.
- Placeholders (licence texts, artwork, approvers) are replaced or listed as open for the people.
- Your report to the people names what they decided, what is still open and the commands that
  prove the result.
