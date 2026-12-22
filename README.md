# handbook-base

A handbook of rules for an organisation's people and AI agents, built from a shared catalogue.
Part of [Open Conventions][open-conventions]: shared, versioned conventions for handbooks, brands
and design systems.

> [!NOTE]
> Pre-release, draft 0.1.0. Nothing is published yet; links to other Open Conventions
> repositories work once they are.

For any organisation whose work lives in at least one repository: a company, a club, a school, a
research group. It adopts a release of this base and builds its own handbook from it; every
repository vendors that handbook (keeps an unchanged, checked copy), so agents and people read the
same rules.

You get:

- **Rules with reasons**: catalogue v0, 73 rules in English and German, each with its reason and
  most with an example, adopted by packs (named groups of rules) and adjusted in your own language.
- **One short core per repository**: agents load the core rules in `.agents/handbook.md`, which says
  when to read the file of an area.
- **A kit**: agent skills, templates, hooks, configuration and checks that help to follow the rules.

The optional reference kit, the pack `reference`, adds a Nix dev shell, Git hooks, a GitHub Actions
workflow, Renovate and Claude Code settings; choose it only where you use these tools
([kit](spec/kit.md#catalogue-components)).

**Comply or explain.** You may deviate from any rule with a reason: an explanation for a `SHOULD`
rule, a registered exception for a `MUST` rule. The audit fails only where a `MUST` rule is unmet
or a pinned release cannot be trusted; `audit --strict` makes it a hard gate
([deviations](spec/deviations.md#audit-and-conformance-report)).

## Quick start

You need: Python 3.11 or later with `jsonschema` 4.18 or later, and
[vendir](https://carvel.dev/vendir/) to vendor releases
([without vendir](skills/adopt-open-conventions/references/handbook.md#without-vendir)). A brand or
a design system needs more; their READMEs say what.

### With an agent

Give your agent the skill [`adopt-open-conventions`](skills/adopt-open-conventions/SKILL.md),
shipped in `dist/skills/`: "Adopt Open Conventions for our organisation with the skill in
handbook-base/dist/skills/adopt-open-conventions/." It asks you the decisions that are yours, then
runs the commands below with `--json` ([findings][tooling]) and proves the result.

### By hand

Everything is plain text (TOML, Markdown, JSON) that you can edit in any editor.

1. Get a release: the `dist/` folder of a handbook-base tag, next to your repositories.

   ```sh
   git clone --depth 1 --branch v0.1.0 https://github.com/openconventions/handbook-base ../handbook-base-v0.1.0
   ```

2. Start your handbook repository (name, language, licence and copyright holder of your own
   texts) and vendor handbook-base into it:

   ```sh
   python3 ../handbook-base-v0.1.0/dist/tools/handbook.py init handbook --name "Example Co" \
     --language en --licence CC-BY-4.0 --copyright "2026 Example Co"
   cd handbook
   vendir sync          # vendors handbook-base into external/handbook-base/
   ```

3. In `handbook.toml`, choose your packs and remove the `#` of every parameter you want to set.
4. Check and build. Every error has a line `hint:` that says what to change.

   ```sh
   python3 external/handbook-base/tools/handbook.py check .
   python3 external/handbook-base/tools/handbook.py build .    # the release in dist/
   ```

5. Let the handbook repository follow its own release
   ([how](skills/adopt-open-conventions/references/handbook.md#the-handbook-repository-follows-its-own-release)),
   then every other repository, and audit them all:

   ```sh
   python3 external/handbook-base/tools/handbook.py init-repository ../website --kind code,docs \
     --visibility public --source dist --licence Apache-2.0 --copyright "2026 Example Co"
   (cd ../website && vendir sync)
   python3 external/handbook-base/tools/handbook.py apply ../website
   python3 external/handbook-base/tools/handbook.py audit . . ../website --markdown conformance.md
   ```

   `init-repository` declares the repository in `repository.toml`; `apply` links the agents' core
   and delivers the kit. `audit` takes the handbook profile (`.`), then the repositories: the
   handbook repository itself (`.` again) and `../website`.

## What you can adapt

Everything has a default ([where to add what](spec/README.md#where-to-add-what)):

- packs and parameters in `handbook.toml`; a stricter value for one repository in its
  `repository.toml`;
- amendments (`amend/<ID>.<lang>.md`: your details on a catalogue rule), own rules, areas, pages
  and translations;
- own kit components and checks in `kit/x-<id>/`;
- exceptions in `exceptions.toml`, explanations in a repository's `repository.toml`.

## Documentation

| I want to … | Read |
| --- | --- |
| adopt with an agent, or move an existing handbook onto the bases | [the skill](skills/adopt-open-conventions/SKILL.md), [references/migrate.md](skills/adopt-open-conventions/references/migrate.md) |
| look up a term | the [glossary][glossary] of common |
| find every document | [spec/README.md](spec/README.md) |
| write or translate a rule | [spec/rules.md](spec/rules.md) |
| set up my organisation's handbook | [spec/profiles.md](spec/profiles.md) |
| deviate from a rule, or read the audit | [spec/deviations.md](spec/deviations.md) |
| ship skills, templates, configuration or checks with the handbook | [spec/kit.md](spec/kit.md) |
| look up the commands, options and limits of `handbook.py` | [docs/reference-tool.md](docs/reference-tool.md) |

## Example

An example handbook is in [`tests/fixtures/example-co/`](tests/fixtures/example-co/); the
fictional Example Co uses every base in [examples][examples], and a small organisation can use
[one repository](skills/adopt-open-conventions/references/one-repository.md) for everything.

## Working on this repository

Inside the dev shell (`nix develop` or direnv), `scripts/check` is the gate and `scripts/build`
rebuilds `dist/`, the release organisations vendor. The rules for people and agents are in
[AGENTS.md](AGENTS.md); how to contribute is in [CONTRIBUTING][contributing].

## Licence

Code and schemas: Apache-2.0. Specification, catalogue, the adoption skill and documentation:
CC BY 4.0. The kit (`kit/`) is CC0-1.0, so a copied or linked file belongs to the repository that
uses it. See [`REUSE.toml`](REUSE.toml) and [`LICENSES/`](LICENSES/); every release carries its
licence texts and a `REUSE.toml` of its own.

[open-conventions]: https://github.com/openconventions
[examples]: https://github.com/openconventions/examples
[contributing]: https://github.com/openconventions/.github/blob/main/CONTRIBUTING.md
[tooling]: external/common/spec/tooling.md
[glossary]: external/common/spec/glossary.md
