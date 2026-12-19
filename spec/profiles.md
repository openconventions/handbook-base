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

- `[settings]` holds settings of the standard itself, such as the longest allowed exception.
- `[params]` holds values for the parameters that rules declare.

## Packs and new rules

- An organisation MUST choose its packs explicitly; `core` is always part of the list, every
  other pack applies only when listed.
- Within a chosen pack, every rule of the pinned catalogue version applies, including rules added
  in later versions once the organisation updates. Not following one is a deviation.

## Own rules

- Own rules live in the handbook repository under `rules/<family>/X-<FAMILY>-<n>.<lang>.md` in the
  format of [rules](rules.md). They MUST use the `X-` prefix, and their `pack` MUST be one of the
  packs the organisation adopts.
- An own rule in a catalogue family joins that family's area. An own family (`X-HW`) is mapped to
  an area in `[areas]`; without a mapping it goes to the area `own`.

## Amendments

If a rule is `extensible`, an organisation MAY add text to it with `[[amend]]`. An amendment MUST
NOT weaken the rule; anything that does is a [deviation](deviations.md).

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
same in every organisation.

## Consuming repositories

A repository of the organisation SHOULD pin a version of the handbook release and point people and
agents to it. The reference implementation does this by vendoring the release into the parameter
`handbook_dir` (default `external/handbook/`), linking or copying its agents' core to
`.agents/handbook.md`, and starting `AGENTS.md` with an instruction to read it. Repository-level
deviations are listed under a heading "Deviations from the handbook" in `AGENTS.md`, in the format
of [deviations](deviations.md).

## Precedence

When rules leave room for interpretation, or add to each other, the more specific source wins: the
operator (the person who instructs the agent or does the work) first, then the repository's
`AGENTS.md`, then the organisation's handbook, then the catalogue. Precedence never replaces a
deviation: a repository can only leave a `SHOULD` rule with an explanation and a `MUST` rule with
an exception registered in the organisation's handbook.
