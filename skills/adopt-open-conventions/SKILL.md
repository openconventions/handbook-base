---
name: adopt-open-conventions
description: Adopts Open Conventions for an organisation, updates an adoption or checks its conformance. Sets up the handbook of rules for people and AI agents (handbook-base), and where needed the brand (brand-base) and the design system (design-system-base), as vendored releases that the tools check, build and audit. Use when asked to adopt, introduce, set up or migrate to Open Conventions, a handbook, brand or design system built on these bases; to update a vendored release of a base or of the organisation's handbook; or to check whether repositories follow the handbook.
license: CC-BY-4.0
---

# Adopt Open Conventions

Open Conventions has three bases. Each ships a release (`dist/`) that an organisation vendors
and builds its own release from: a **handbook** of rules for people and agents, a **brand**
(logos, icons, colours, fonts) and a **design system** (tokens for products). Every repository of
the organisation then vendors the organisation's releases. You make the choices with the operator,
the person who instructs you; the tools prove the result. The terms are defined in the
[glossary][common-glossary]; use them as defined there (operator, placement, repository kind, kit
component, asset kind …).

Use this skill for four jobs: **adopt** (nothing exists yet), **migrate** (the organisation has a
handbook of its own and moves it onto the bases: follow
[references/migrate.md](references/migrate.md) as well; an existing brand or token set moves as
[references/brand.md](references/brand.md#an-existing-brand) and
[references/design-system.md](references/design-system.md#an-existing-token-set) say),
**update** (a vendored release has a new version) and **check** (run the checks and the audit,
fix the findings).

| Job | Sections |
| --- | --- |
| Adopt | Steps 1 to 3 |
| Migrate | Steps 1 to 3, and [references/migrate.md](references/migrate.md) |
| Update | "Update a vendored release" |
| Check | "Read the findings" and "Definition of done" |

## Requirements

- Python 3.11 or later with `jsonschema` 4.18 or later, for every base; the pack `reference` also
  needs `pyyaml` 6 or later.
- The brand: `rsvg-convert` of librsvg, in the versions [references/brand.md](references/brand.md)
  names.
- The design system: Node.js 20.12 or later with npm, for the pinned Terrazzo; `ds.py install`
  is the only step that needs network ([references/design-system.md](references/design-system.md)).
- Optional: [vendir](https://carvel.dev/vendir/) to vendor releases (without it, see
  [references/handbook.md](references/handbook.md#without-vendir)), and `reuse` for `reuse lint`.

## Ground rules

- Ask before you write anything (step 2). Owner facts and legal choices are the organisation's:
  take them from the operator and never invent the organisation's name, licence, copyright holder,
  approvers or deviations.
- Never edit files in `external/` or `dist/`: they are vendored or generated. Fix the sources.
- The tools never replace a file; `init --force` only adds missing ones. Do the same by hand.
- Commit, push or publish only as far as the operator allows; once the handbook exists, its rule
  `AGT-4` and parameter `git_autonomy` say how far.
- Run every tool with `--json` and work from its findings (see "Read the findings").
- Keep scratch copies, such as a release you start from, in a temporary folder of your system or
  next to the repositories, never inside one.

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
   - One: a small organisation or a single product keeps everything in one repository; follow
     [references/one-repository.md](references/one-repository.md), the only description of that
     layout.
3. **Placement of brand and design system.** `separate` always means a repository of its own;
   `embedded` means `design/` of the one product that uses it. The brand is separate when more
   than one consumer uses it: a product, an organisation profile, a website or documents. The
   design system is separate when more than one product with a user interface uses it. Either is
   embedded otherwise; an embedded design system may sit on a separate, vendored brand. A design
   system moves from embedded to separate when a second product needs it, and the brand follows
   when another consumer uses it too.

## 2. Ask the operator

Ask in one batch, in the operator's words, explain each choice and give your recommendation. Settle
technical details yourself and report them, such as the packs, the repository kinds, the folder for
skills and where the bases come from.

| Question | Becomes |
| --- | --- |
| Name of the organisation, and the owner of its repositories on the Git host | `init --name`, `--release <owner>/handbook` |
| Language of the handbook (BCP 47, such as `en` or `de`); own rules are written in it | `--language` |
| Licence of the organisation's own texts and the copyright holder. A legal choice: for example `CC-BY-4.0` (shareable with attribution, like the catalogue), `CC0-1.0`, or `LicenseRef-<Name>` for own terms such as "all rights reserved", whose text the operator supplies | `--licence`, `--copyright` |
| Packs beyond `core`: `agents` where AI agents work (the default takes it), `software` for repositories with code, `governance` and `publishing` for every field (list in `catalog/catalog.toml` of handbook-base, which also says what nobody has tried yet) | `--packs` |
| Whether the organisation uses the reference kit (Nix dev shell, Git hooks, GitHub Actions, Renovate, Claude Code); recommend it only where the organisation already uses or wants these tools | pack `reference`, see [references/handbook.md](references/handbook.md#the-reference-kit) |
| Language of prose, if it differs from the handbook language, and of commits and pull requests, if it differs from that of prose (such as German prose with English commits); when emojis are welcome on pages for people | `params.prose_language`, `params.commit_language`, `params.emoji_style` |
| Whether agents may deploy when the operator tells them to: `on-instruction` (default), `outside-production` or `never` | `params.agent_deploys` |
| Whether agents may read real user data: `never` (default) or `on-instruction` | `params.agent_user_data` |
| Whether an exception may give agents more rights in a single repository than the handbook does: `allowed` (default) or `none` | `params.agent_exceptions` |
| How far agents may go in Git: `propose`, `edit`, `local` (default), `branch` or `merge`; recommend `edit` to an organisation without Git experience, where people review and commit every change | `params.git_autonomy` |
| Which repositories follow the handbook, each with its repository kinds (`code`, `docs`, `assets`, `data`, `infra`), its visibility (`private` or `public`) and the licence of its own files | `init-repository --kind --visibility --licence --copyright` |
| Visibility of the handbook repository itself. If it is private and another repository is public: publish the handbook, or let the public one state its rules in its own words? | `init --visibility`, see [references/handbook.md](references/handbook.md#a-public-repository-beside-a-private-handbook) |
| Which agents work in the repositories, so their skills are found: `.agents/skills/` by default, `.claude/skills/` for Claude Code | `params.skills_dir`, see [references/handbook.md](references/handbook.md#skills-for-every-agent) |
| Brand: who owns the artwork, which SVG sources exist, the licence of the brand files, a dark context, the fonts and whether their licence allows shipping them, sub-brands | [references/brand.md](references/brand.md) |
| Design system: which products, outputs, modes such as dark or high contrast | [references/design-system.md](references/design-system.md) |
| Where the bases come from: a Git tag (default) or a local folder | `--source`, `--ref` |

## 3. Set up

Follow the reference of each base in this order, each with its exact commands:

1. [references/handbook.md](references/handbook.md): `init`, vendoring, `check`, `build`, the
   handbook repository following its own release, then `init-repository` and `apply` in every
   repository and the `audit`.
2. [references/brand.md](references/brand.md), if the organisation has a brand.
3. [references/design-system.md](references/design-system.md), if it has a design system.

Fill in what the skeletons leave open (parameters, own rules, deviations, artwork) only with the
operator's answers, and run the checks after each change. Give every rule its level and scope as
[levels and scope][levels-and-scope] says: `SHOULD` and `all` by default, `MUST` or a narrower
scope only where the operator confirms it.

## Read the findings

With `--json` every command prints one findings object; its fields and the exit codes are defined
in [tooling][common-tooling], the only place that defines them.

1. Fix every `error`. Its `hint` names the file and the field; change that, never the vendored
   release, and run the command again until `ok` is `true`.
2. Look at every `warning`: fix it, or tell the operator why it stays (for example a placeholder
   licence text until the terms are delivered).
3. `note` is information, such as a language fallback or a file written.
4. A usage error: correct the command line from the hint, or provide what is missing (Python with
   `jsonschema`, a vendored release, network for `ds.py install`).
5. When a hint is not enough, read the specification section it names: hints point into the
   vendored release, for example `external/handbook-base/spec/profiles.md`.

## Update a vendored release

Updates arrive in steps: apply every minor version of a base before its next major version, and
read the `CHANGELOG.md` of each in the vendored release (Changed, Deprecated, Removed and, for a
major version, `### Migration`). A release of design-system-base supports brand releases only up to
the brand-base it knows ("Supported brand releases" in
`external/design-system-base/spec/checks.md`), so update it before, or together with, a brand built
with a newer brand-base.

In a handbook repository, `python3 <handbook-base>/dist/tools/handbook.py update .` starts the
update of handbook-base. Use the tool of a checkout of the new release, not the vendored one: that
of 0.5.0 advises deleting stricter duties. It vendors the release, runs `check` and `build` with the
tool of that release, so look at the `url` in `vendir.yml` first, and names changes, sentences of
amendments a rule now seems to say, and what the agents' core no longer shows. It commits nothing.
Show the operator what it names. Delete a sentence only where a rule asks for the same: for a `MUST`
rule compare duty by duty ([texts](references/migrate.md#4-texts)). Then go on with step 3 and build
again, vendor the handbook's own release and run `apply`. For the other bases, and without `update`:

1. Change the `ref` (or the source folder) in `vendir.yml` and run `vendir sync --lazy=false`; the
   audit reports a pull request that changes only the `ref`. Dependabot does not update vendir
   sources; Renovate's `vendir` manager does.
2. For a parent brand, record the new version in `parent.version` of `identity.json`; `check`
   reports the mismatch. handbook-base needs nothing more: its vendored `VERSION` is the
   catalogue's version.
3. Raise the organisation's own `VERSION` by the rules of
   [versioning][common-releases-versioning] before building, and add its section to
   `CHANGELOG.md`, with `### Migration` for a major version.
4. Run `check --json`, then `build --since <previous dist>`: it reports rules, areas, kit
   components (and in the design system, tokens) that are gone without a major version, and it
   lists the new rules. Review each new rule with the operator: follow it, or record an
   explanation only for a lasting departure (an exception for a `MUST` rule). A rule the update
   retires, such as REPO-4 (replaced by AGT-1, AGT-3, DOC-6 and OSS-1), needs no major version of
   the organisation; delete its explanations and amendments, which the audit shows as notes.
5. Exceptions and explanations for a rule with a new revision get a review warning and still count;
   record the new revision once the operator confirms them.
6. Run `apply` and the `audit`, fix the findings, and let the repositories update their vendored
   copy the same way.

A bot that updates pins inside `kit/` also changes what `dist/` copies: let it rebuild in the same
pull request ([references/handbook.md](references/handbook.md#update-bots-and-the-built-release)).

## Definition of done

- `check --json` of every tool reports `ok: true`; `build` passes and `build --check` is up to
  date.
- `apply --check` passes in every repository that vendors the handbook.
- `audit --json` over the handbook repository and every repository reports `ok: true`; the operator
  knows every remaining warning and agreed with it.
- `reuse lint` passes in every repository that follows REUSE.
- Placeholders (licence texts, artwork, approvers) are replaced or listed as open for the operator.
- Your report to the operator names what was decided, what is still open and the commands that
  prove the result.

[common-glossary]: ../../external/common/spec/glossary.md
[levels-and-scope]: ../../spec/rules.md#levels-and-scope
[common-releases-versioning]: ../../external/common/spec/releases.md#versioning
[common-tooling]: ../../external/common/spec/tooling.md
