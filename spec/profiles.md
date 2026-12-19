# Profiles

An organisation's handbook repository holds its profile: which packs it adopts, which values its
parameters take, which rules it adds and where it deviates. A build merges the catalogue release
with the profile into a handbook release that every repository of the organisation consumes.

## Profile file

The handbook repository MUST contain `handbook.toml`, valid against
[`handbook.schema.json`](../schemas/v1/handbook.schema.json).

<!-- validate: handbook.schema.json -->
```toml
packs = ["core", "software", "release", "ui"]

[standard]
source = "external/handbook-base"   # the catalogue release, vendored
version = "0.1.0"
language = "de"                      # language of the built handbook

[organisation]
name = "Example Co"
repositories = "https://git.example.com/example-co"

[release]
name = "example-co/handbook"         # name and version of the built release
version = "1.4.0"

[settings]
exception_max_months = 12

[params]
private_dir = "../_private/<repo>/"
git_autonomy = "local"

[areas]
X-HW = "hardware"

[[amend]]
rule = "DEP-1"
text = "Our preset also groups the CMS updates in one pull request."
```

- `[standard].source` is the folder of the catalogue release, relative to the profile; it holds
  `catalog/`, `locales/` and `schemas/`, as a release of handbook-base and handbook-base itself
  do. `version` MUST equal the version of that catalogue.
- `[release]` names the handbook release the build produces; the name and version go into its
  `manifest.json`.
- `[settings]` holds settings of the standard itself, such as the longest allowed exception.
- `[params]` holds values for the parameters that rules declare. A value for a parameter that no
  rule declares, or outside the parameter's `enum`, is an error.

## Packs and new rules

- An organisation MUST choose its packs explicitly; `core` is always part of the list, every
  other pack applies only when listed.
- Within a chosen pack, every rule of the pinned catalogue version applies, including rules added
  in later versions once the organisation updates. Not following one is a deviation.

## Own rules

- Own rules live in the handbook repository under `rules/<family>/X-<FAMILY>-<n>.<lang>.md` in the
  format of [rules](rules.md), with the family in lower case as folder, for example
  `rules/hw/X-HW-1.en.md`. They MUST use the `X-` prefix, and their `pack` MUST be one of the
  packs the organisation adopts.
- An own rule in a catalogue family joins that family's area. An own family (`X-HW`) is mapped to
  an area in `[areas]`, either an area of the catalogue or a new one; without a mapping it goes to
  the area `own`. The area keys `handbook` and `deviations` are reserved for generated files.

## Amendments

If a rule is `extensible`, an organisation MAY add text to it with `[[amend]]`; the build appends
the text to the rule's "Rule" section, marked as the organisation's addition. An amendment MUST
NOT weaken the rule; anything that does is a [deviation](deviations.md). Amending a rule that is
not `extensible` is an error.

## Build output

The build MUST produce a release whose `dist/` contains at least:

| Path | Content |
| --- | --- |
| `agents/handbook.md` | The agents' core: full text of `core` rules, one line for every other rule. |
| `agents/<area>.md` | Full rule texts per area, without the "Why" sections. |
| `docs/<area>.md` | Full rule texts with reasons, for people. |
| `rules.json` | Every rule with origin, catalogue version, revision, level and deviation. |
| `docs/deviations.md` | All deviations of the organisation from the catalogue, with reasons. |
| `manifest.json` | The release manifest of [releases](releases.md). |

`<area>` file names are the English area keys of the catalogue in every language, so paths are the
same in every organisation. Only areas with at least one rule get files.

The build:

- takes the rules of the adopted packs whose status is `active` or `deprecated`, and the own
  rules;
- writes the agents' core like the area files for agents: rule texts without "Why". Its one-line
  entries point to the area files by their path in the repository, below `handbook_dir`, because
  repositories link or copy the core to another place;
- uses the profile's language for rules and labels (`locales/<lang>.toml`), falls back to the
  language's primary subtag and then to English for each missing translation, and reports every
  fallback;
- fills in parameters with the profile's values or the declared defaults;
- starts every generated Markdown file with a one-line comment that names the release and says
  the file is generated;
- is deterministic: the same catalogue and profile give the same bytes, without timestamps. A
  build can therefore be checked by building again and comparing;
- marks an exception whose revision is outdated as no longer counting, but does not evaluate
  expiry dates; that is the [audit](deviations.md#audit-and-conformance-report)'s job.

## Consuming repositories

A repository of the organisation SHOULD pin a version of the handbook release and point people and
agents to it (rule `AGT-3`). The reference implementation does this by vendoring the release into
the parameter `handbook_dir` of `AGT-3` (default `external/handbook/`), linking or copying its
agents' core to
`.agents/handbook.md`, and starting `AGENTS.md` with an instruction to read it. Repository-level
deviations are listed under a heading "Deviations from the handbook" in `AGENTS.md`, in the format
of [deviations](deviations.md).

## Precedence

When rules leave room for interpretation, or add to each other, the more specific source wins: the
operator (the person who instructs the agent or does the work) first, then the repository's
`AGENTS.md`, then the organisation's handbook, then the catalogue. Precedence never replaces a
deviation: a repository can only leave a `SHOULD` rule with an explanation and a `MUST` rule with
an exception registered in the organisation's handbook.

## Reference implementation

`tools/handbook.py` of handbook-base, which every release of it ships:

```sh
python3 external/handbook-base/tools/handbook.py check .
python3 external/handbook-base/tools/handbook.py build . --out dist
python3 external/handbook-base/tools/handbook.py build . --out dist --check
python3 external/handbook-base/tools/handbook.py audit . ../website ../deploy-bot --json audit.json
```

`check` validates the profile, `exceptions.toml`, the own rules and the catalogue against the
schemas and the rules of this specification; `build` runs the same checks first and stops on an
error; `audit` writes the conformance report of [deviations](deviations.md).
