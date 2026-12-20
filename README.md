# handbook-base

**You get** help for the people and the AI agents who work in your repositories:

- **One short core per repository**: every repository vendors a release of your handbook, and its
  agents read one line per rule in `.agents/handbook.md`, with the full text of an area one file
  away when their work touches it.
- **Rules with reasons**: a catalogue of general rules, each with why it exists and an example, that
  you adopt by packs, adjust with parameters and amendments, and extend with your own rules, in your
  own language.
- **A kit** of files that help to follow the rules: agent skills, templates, hooks, configuration
  and checks.

**For** any organisation whose work lives in at least one repository, in any field: a company, a
club, a school, a research group. A small organisation can keep the handbook, its brand and its
design system in [one repository](skills/adopt-open-conventions/references/one-repository.md).

> Status: draft 0.1.0. The specification, the schemas, a seed catalogue of general rules and the
> build tool exist; the catalogue grows towards the first release.

**Comply or explain.** Your organisation may deviate from any rule: from a `SHOULD` rule with a
reason, from a `MUST` rule through an exception of the organisation. The audit advises where a
repository departs from the handbook and writes a conformance report; it fails only where a `MUST`
rule is unmet, a pinned release does not verify or a repository loosens a parameter, unless you ask
for a hard gate with `audit --strict`.

**Needs** Python 3.11 or later with `jsonschema` 4.18 or later. [vendir](https://carvel.dev/vendir/)
and [REUSE](https://reuse.software/) are optional helpers. The brand and the design system need
more; their READMEs and the [adoption skill](skills/adopt-open-conventions/SKILL.md) name it.

## By hand

Everything is plain text (TOML, Markdown, JSON) that you can edit in any editor, and every tool
prints findings for people, each error with a line `hint:` that says what to change.

1. Download a release of handbook-base and keep its `dist/` folder.
2. Start your handbook repository and answer four questions: the name, the language, the licence
   of your own texts and their copyright holder.

   ```sh
   python3 dist/tools/handbook.py init ../handbook --name "Example Co" --language en \
     --licence CC-BY-4.0 --copyright "2026 Example Co"
   ```

3. Copy that `dist/` folder unchanged to `../handbook/external/handbook-base/`.
4. In `handbook.toml`, choose your packs and remove the `#` of every parameter you want to set.
5. In `../handbook`, run `python3 external/handbook-base/tools/handbook.py check .`, fix what it
   reports, then `build .`: the handbook release is in `dist/`.
6. For each repository that follows the handbook, see
   [repositories follow the handbook](#repositories-follow-the-handbook).

## With an agent

Ask your agent to follow the skill [`adopt-open-conventions`](skills/adopt-open-conventions/SKILL.md),
shipped in every release as `dist/skills/adopt-open-conventions/`, for example: "Adopt Open
Conventions for our organisation with the skill in handbook-base/dist/skills/". It asks you the
decisions that are yours, then runs the commands and proves the result. The minimal commands:

```sh
python3 dist/tools/handbook.py init ../handbook --name "Example Co" \
  --licence CC-BY-4.0 --copyright "2026 Example Co"     # the licence of your own texts
cd ../handbook
vendir sync                                             # vendors this base into external/
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py build .     # the release in dist/
```

Every command takes `--json` and prints one findings object; the format and the exit codes are
defined in [tooling][tooling] of [common][common].

## Extension points (optional)

Everything here has a default; add it when the organisation needs it
([extension model][extension-model]).

| Extension | Where | Read |
| --- | --- | --- |
| More packs, parameter values (`git_autonomy`, folders) | `handbook.toml` | [profiles](spec/profiles.md#profile-file) |
| A stricter parameter value for one repository | `[params]` in `repository.toml` | [repository declaration](spec/profiles.md#repository-declaration) |
| Own titles of catalogue areas, and pages that are no rule | `[areas]`, `pages/<key>.md` | [own rules](spec/profiles.md#own-rules), [own pages](spec/profiles.md#own-pages) |
| Own rules, in the handbook's language, and areas | `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, `[areas]` | [own rules](spec/profiles.md#own-rules) |
| The organisation's details on a catalogue rule, or a wider scope of it | `amend/<ID>.<lang>.md` | [amendments](spec/profiles.md#amendments) |
| How the agents' core and the pages for people look (budget of the core, emojis) | `[settings]` in `handbook.toml` | [two audiences](spec/profiles.md#two-audiences) |
| Retired own IDs | `[[retired]]` in `handbook.toml` | [profile file](spec/profiles.md#profile-file) |
| Own labels, languages and translations | `locales/`, `translations/` | [own languages](spec/profiles.md#own-languages-and-translations) |
| Own kit components, replacing a catalogue one, leaving one out, or counting a catalogue check strictly | `kit/x-<id>/`, `[kit]` in `handbook.toml` | [kit](spec/kit.md) |
| Own checks that the audit runs in every repository, with their requirements | `kit/x-<id>/` of kind `check` | [checks](spec/kit.md#checks) |
| Deviations of the organisation | `exceptions.toml` | [deviations](spec/deviations.md) |
| Deviations of one repository | `[[explanation]]` in `repository.toml` | [explanations](spec/deviations.md#explanations) |

## Repositories follow the handbook

Every repository, the handbook repository itself included
([order](spec/profiles.md#consuming-repositories)), declares itself in `repository.toml`
([repository declaration](spec/profiles.md#repository-declaration)), vendors the release's `dist/`
into `external/handbook/` and records its deviations as `[[explanation]]` in `repository.toml`.
`init-repository` writes the declaration, an `AGENTS.md` and a `vendir.yml`; `apply` links the
agents' core to `.agents/handbook.md` and links and copies the other kit components that apply to
it:

```sh
python3 external/handbook-base/tools/handbook.py init-repository ../website \
  --kind code,docs --visibility public --source dist \
  --licence Apache-2.0 --copyright "2026 Example Co"   # the website's own licence, for REUSE.toml
(cd ../website && vendir sync)
python3 external/handbook-base/tools/handbook.py apply ../website
```

Audit the organisation with every release; the findings go to stdout, the conformance report to
a file:

```sh
python3 external/handbook-base/tools/handbook.py audit . . ../website --json --markdown conformance.md
```

A repository can also audit itself with the tool its vendored release ships:
`python3 external/handbook/tools/handbook.py audit external/handbook/ .`. A complete example
organisation lives in [`tests/fixtures/example-co/`](tests/fixtures/example-co/).

## Shared parts

The release library `oc_release.py`, the code the tools share `oc_tools.py`, the manifest and
findings schemas and the specifications shared by every base live in [common][common]. This
repository vendors its release with vendir into `external/common/` (`vendir sync`), and
`scripts/check` verifies it against its manifest and, while `vendir.yml` names the directory
`../common/dist`, against that folder; the comparison ends when the source becomes a git tag. Until
common is published, `vendir.yml` names the directory `../common/dist`; after its first release the
source becomes a `git` source pinned to a tag `vX.Y.Z`. Every release of handbook-base ships
`tools/oc_release.py` and `tools/oc_tools.py`, the schemas of common in `schemas/common/v1/` and its
specification in `spec/common/`, so a vendored handbook-base needs nothing else and its hints and
the adoption skill point into it.

## Documentation

| I want to … | Read |
| --- | --- |
| adopt Open Conventions with an agent | [skills/adopt-open-conventions/](skills/adopt-open-conventions/SKILL.md) |
| look up a term | the [glossary][glossary] of common |
| understand the structure | [spec/README.md](spec/README.md) |
| write or translate a rule | [spec/rules.md](spec/rules.md) |
| set up my organisation's handbook | [spec/profiles.md](spec/profiles.md) |
| deviate from a rule | [spec/deviations.md](spec/deviations.md) |
| publish a release or choose a version number | [releases][releases] of common |
| read the tools' findings and exit codes | [tooling][tooling] of common |
| look up the commands, options and limits of `handbook.py` | [docs/reference-tool.md](docs/reference-tool.md) |
| see how every base is extended | the [extension model][extension-model] of common, [spec/README.md](spec/README.md#extension-model) |
| ship skills, templates, configuration or checks with the handbook | [spec/kit.md](spec/kit.md) |
| move an existing handbook onto the bases | [references/migrate.md](skills/adopt-open-conventions/references/migrate.md) of the skill |
| see the packs and areas | [catalog/catalog.toml](catalog/catalog.toml) |
| read the rules | [catalog/rules/](catalog/rules/) |
| see the kit components | [kit/](kit/) |
| work on this repository | [AGENTS.md](AGENTS.md) |

## Licence

Code and schemas: Apache-2.0. Specification, catalogue, the adoption skill and documentation:
CC BY 4.0. Kit components by what they are: scaffold templates CC0-1.0, configuration and code
Apache-2.0, skills and other texts CC BY 4.0. See [`REUSE.toml`](REUSE.toml) and
[`LICENSES/`](LICENSES/); every release carries its licence texts and a `REUSE.toml` of its own.

[common]: https://github.com/openconventions/common
[releases]: https://github.com/openconventions/common/blob/main/spec/releases.md
[tooling]: https://github.com/openconventions/common/blob/main/spec/tooling.md
[extension-model]: https://github.com/openconventions/common/blob/main/spec/extension-model.md
[glossary]: https://github.com/openconventions/common/blob/main/spec/glossary.md
