# handbook-base

The base for an organisation's handbook: a catalogue of general rules for people and AI agents,
the format to adopt, adjust and extend it, a kit of components besides rules (agent skills,
templates, configuration), and the tooling that builds one handbook release that every repository
of the organisation follows.

**Agents:** to adopt, update or check Open Conventions for an organisation, follow the skill
[`adopt-open-conventions`](skills/adopt-open-conventions/SKILL.md), shipped in every release as
`dist/skills/adopt-open-conventions/`.

**Comply or explain.** An organisation picks packs, sets parameters and adds its own rules. It may
deviate from any rule: from a `SHOULD` rule with a reason, from a `MUST` rule only through a
registered, time-limited exception.

> Status: draft 0.1.0. The specification, the schemas, a seed catalogue of general rules and the
> build tool exist; the catalogue grows towards the first release.

## Minimal path

```sh
python3 dist/tools/handbook.py init ../handbook --name "Example Co" \
  --licence CC-BY-4.0 --copyright "2026 Example Co"     # the licence of your own texts
cd ../handbook
vendir sync                                             # vendors this base into external/
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py build .     # the release in dist/
```

The tool needs Python 3.11 or later with `jsonschema`; without vendir, copy `dist/` of a tag
into `external/handbook-base/`.

## Extension points (optional)

Everything here has a default; add it when the organisation needs it
([extension model](spec/extension-model.md)).

| Extension | Where | Read |
| --- | --- | --- |
| More packs, parameter values (`git_autonomy`, folders) | `handbook.toml` | [profiles](spec/profiles.md#profile-file) |
| Own rules and areas | `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, `[areas]` | [own rules](spec/profiles.md#own-rules) |
| Text added to an extensible rule | `[[amend]]` in `handbook.toml` | [amendments](spec/profiles.md#amendments) |
| Own labels, languages and translations | `locales/`, `translations/` | [own languages](spec/profiles.md#own-languages-and-translations) |
| Own kit components, replacing a catalogue one | `kit/x-<id>/` | [kit](spec/kit.md) |
| Deviations of the organisation | `exceptions.toml` | [deviations](spec/deviations.md) |

## Repositories follow the handbook

Every repository, the handbook repository itself included
([order](spec/profiles.md#consuming-repositories)), declares itself in `repository.toml`
([repository declaration](spec/profiles.md#repository-declaration)), vendors the release's `dist/`
into `external/handbook/` and lists its deviations in `AGENTS.md`. `init-repository` writes the
declaration, the `AGENTS.md` section and a `vendir.yml`; `apply` links the agents' core to
`.agents/handbook.md` and links and copies the other kit components that apply to it:

```sh
python3 external/handbook-base/tools/handbook.py init-repository ../website \
  --kind code,docs --visibility public --source dist
(cd ../website && vendir sync)
python3 external/handbook-base/tools/handbook.py apply ../website
```

Audit the organisation with every release; the findings go to stdout, the conformance report to
a file:

```sh
python3 external/handbook-base/tools/handbook.py audit . . ../website --json --markdown conformance.md
```

Every command takes `--json` and prints one findings object with a hint for every error; exit
code 0 means no errors, 1 errors, 2 a usage error ([tooling](spec/tooling.md)). A complete example
organisation lives in [`tests/fixtures/example-co/`](tests/fixtures/example-co/).

## Documentation

| I want to … | Read |
| --- | --- |
| adopt Open Conventions with an agent | [skills/adopt-open-conventions/](skills/adopt-open-conventions/SKILL.md) |
| understand the terms and the structure | [spec/README.md](spec/README.md) |
| write or translate a rule | [spec/rules.md](spec/rules.md) |
| set up my organisation's handbook | [spec/profiles.md](spec/profiles.md) |
| deviate from a rule | [spec/deviations.md](spec/deviations.md) |
| publish a release or choose a version number | [spec/releases.md](spec/releases.md) |
| read the tools' findings and exit codes | [spec/tooling.md](spec/tooling.md) |
| see how every base is extended | [spec/extension-model.md](spec/extension-model.md) |
| ship skills, templates or configuration with the handbook | [spec/kit.md](spec/kit.md) |
| see the packs and areas | [catalog/catalog.toml](catalog/catalog.toml) |
| read the rules | [catalog/rules/](catalog/rules/) |
| see the kit components | [kit/](kit/) |
| work on this repository | [AGENTS.md](AGENTS.md) |

## Licence

Code and schemas: Apache-2.0. Specification, catalogue, the adoption skill and documentation:
CC BY 4.0. Kit components by what they are: scaffold templates CC0-1.0, configuration and code
Apache-2.0, skills and other texts CC BY 4.0. See [`REUSE.toml`](REUSE.toml) and
[`LICENSES/`](LICENSES/); every release carries its licence texts and a `REUSE.toml` of its own.
