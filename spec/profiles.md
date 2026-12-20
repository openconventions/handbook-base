# Profiles

An organisation's handbook repository holds its profile: which packs it adopts, which values its
parameters take, which rules it adds and where it deviates. A build merges the catalogue release
with the profile into a handbook release that every repository of the organisation consumes.

## Profile file

The handbook repository MUST contain `handbook.toml`, valid against
[`handbook.schema.json`](../schemas/v1/handbook.schema.json), a file `VERSION` next to it with the
version of the next release (`1.4.0`), the only place of that version, and a `CHANGELOG.md` with
a section for that version ([changelog][common-releases-changelog]); `check` reports a missing one.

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
copyright = "2026 Example Co"         # or one line per holder: ["2026 Example Co", "2027 …"]
licence = "LicenseRef-Example-Co"     # the organisation's own texts; LICENSES/LicenseRef-Example-Co.txt

[release]
name = "example-co/handbook"         # name of the built release; its version is in VERSION

[settings]
exception_max_months = 12

[params]
private_dir = "../_private/<repo>/"
git_autonomy = "local"

[areas]
X-HW = { key = "hardware", title = { en = "Hardware", de = "Geräte" } }

[[amend]]
rule = "DEP-1"
text = "Our preset also groups the CMS updates in one pull request."
```

- `[standard].source` is the folder of the catalogue release, relative to the profile; it holds
  `catalog/`, `locales/`, `kit/`, `schemas/`, `LICENSES/` and `VERSION`, as a release of
  handbook-base and handbook-base itself do. `version` MUST equal the catalogue's `VERSION`. A
  source inside the handbook repository is a vendored release and MUST carry its `manifest.json`,
  against which `check` verifies it; a missing one is an error. A working copy of handbook-base
  outside the repository is used as it is.
- `[organisation]` names the organisation. `licence` MUST name the licence of its own texts (own
  rules, amendments, labels, translations): an SPDX identifier, or `LicenseRef-…` for terms of
  its own such as "all rights reserved", with the text in `LICENSES/<licence>.txt` of the handbook
  repository unless the catalogue ships it. There is no default; the catalogue's part keeps
  CC BY 4.0 with its attribution ([licences][common-releases-licences]). `copyright` MUST give the
  copyright line of those texts, or one line per holder; the release's `REUSE.toml` names it as
  `SPDX-FileCopyrightText` of the organisation's part.
- `[release]` names the handbook release the build produces; the name and the version from
  `VERSION` go into its `manifest.json`.
- `[settings]` holds settings of the standard itself, such as the longest allowed exception.
- `[params]` holds values for the parameters that rules declare and for the options of
  [kit components](kit.md). A value that nothing declares, or outside the declared `enum`, is an
  error.

## Packs and new rules

- An organisation MUST choose its packs explicitly; `core` is always part of the list, every
  other pack applies only when listed.
- Within a chosen pack, every rule of the pinned catalogue version applies, including rules added
  in later versions once the organisation updates. Not following one is a deviation.

## Own rules

- Own rules live in the handbook repository under `rules/<family>/X-<FAMILY>-<n>.<lang>.md` in the
  format of [rules](rules.md), with the family in lower case as folder, for example
  `rules/hw/X-HW-1.de.md`. They MUST use the `X-` prefix, and their `pack` MUST be one of the
  packs the organisation adopts.
- An own rule is canonical in the language of the handbook (`standard.language`): that file
  carries the full front matter, and translations next to it carry only `id`, `revision`, `title`
  and `short`. Exactly one file of a rule has the full front matter; an own rule that exists only
  in another language, such as English, builds with a fallback note.
- An own rule in a catalogue family joins that family's area. An own family (`X-HW`) is mapped to
  an area in `[areas]`, either an area of the catalogue or a new one; without a mapping it goes to
  the area `own`. The area keys `handbook` and `deviations` are reserved for generated files.
  Area keys carry no `x-`: a new own area whose key a later catalogue adds joins that area, which
  is what an organisation wants for rules on the same subject.
- A new area takes its title from `title`, one per language, falling back like labels; given
  only as a key, its title is the key with a capital letter. An area of the catalogue keeps the
  catalogue's title.

## Own languages and translations

- `locales/<lang>.toml` in the handbook repository overrides labels of the catalogue's
  `locales/` or adds a language the catalogue does not have. Its keys are keys of
  `locales/en.toml`, with no other `{placeholders}` than the English label; an unknown key is a
  warning, a missing one falls back to the catalogue's labels and in the end to English.
- `translations/<lang>/<family>/<ID>.<lang>.md` translates a catalogue rule, in the format and
  with the front matter rules of a [translation](rules.md#translations), for example
  `translations/fr/doc/DOC-7.fr.md`. It replaces the catalogue's translation in that language.
  Translations of own rules live next to them in `rules/`.
- An own translation whose `revision` is older than the catalogue rule's is skipped with a
  warning, and the build falls back as if it were missing, in the end to English. A newer
  revision is an error.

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
| `kit/<id>/` and `kit.json` | The files of the [kit components](kit.md) of the handbook and their list. |
| `tools/`, `schemas/` and `locales/` | `handbook.py` of the base and `oc_release.py` of common, the schemas they read (those of common in `schemas/common/v1/`) and the labels of the handbook, resolved for its language and English, so that every repository runs `apply` and `audit` with its vendored release. |
| `LICENSES/` and `REUSE.toml` | The licence texts and the licence of every file ([licences][common-releases-licences]). |
| `manifest.json` | The release manifest of [releases][common-releases]. |

`<area>` file names are the English area keys of the catalogue in every language, so paths are the
same in every organisation. Only areas with at least one rule get files.

The build:

- takes the rules of the adopted packs whose status is `active` or `deprecated`, and the own
  rules;
- writes the agents' core like the area files for agents: rule texts without "Why". Its one-line
  entries point to the area files by their path in the repository, below `handbook_dir`, because
  repositories link or copy the core to another place;
- uses the profile's language for rules and labels (`locales/<lang>.toml`, the organisation's
  before the catalogue's), falls back to the language's primary subtag and then to English for
  each missing translation, and reports every fallback;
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

The handbook repository follows its own handbook in the same way: it vendors its own latest
release into `handbook_dir`, so the paths that the agents' core names are right there too, and it
has a `repository.toml`, runs `apply` and is audited like every other repository. Its `dist/` is
the release it publishes, the vendored copy the one it follows. The first time, the order is:
build the release into `dist/`, vendor it into `handbook_dir` (from the tag, or a copy of `dist/`
before the first tag), then run `apply`; with every later release the vendored copy is updated
like any dependency.

## Repository declaration

Every repository that follows the handbook SHOULD declare itself in `repository.toml` at its root,
valid against [`repository.schema.json`](../schemas/v1/repository.schema.json).

<!-- validate: repository.schema.json -->
```toml
name = "website"
kind = ["code", "docs"]
visibility = "public"
handbook_dir = "external/handbook/"   # optional; this is the default

[kit]
deselect = ["editorconfig"]           # kit components this repository does not use
```

- `name` is the name that scopes of deviations match; the folder name is only a fallback.
- `kind` takes the values of `applies_to.kind` of rules, without `all`; `visibility` is
  `private` or `public`. A rule or kit component applies when its `applies_to` names `all` or one
  of the repository's kinds, and `all` or its visibility. A rule that does not apply needs no
  deviation.
- `handbook_dir` is the folder of the vendored handbook release, without `./`, `..` or `//`,
  default `external/handbook/`.
  It MUST be the same as the parameter `handbook_dir` of the handbook, because the generated files
  name that folder; an organisation that sets the parameter to another folder also sets it here,
  since `apply` reads only this file. The audit reports a difference as an error.
- `kit.deselect` lists [kit components](kit.md) the repository does not use.

## Precedence

When rules leave room for interpretation, or add to each other, the more specific source wins: the
operator (the person who instructs the agent or does the work) first, then the repository's
`AGENTS.md`, then the organisation's handbook, then the catalogue. Precedence never replaces a
deviation: a repository can only leave a `SHOULD` rule with an explanation and a `MUST` rule with
an exception registered in the organisation's handbook.

## Reference implementation

`tools/handbook.py` of handbook-base, which every release of it and every handbook release built
from it ships. It needs Python 3.11 or later with `jsonschema` 4.18 or later.

```sh
python3 handbook-base/dist/tools/handbook.py init handbook --name "Example Co" \
  --licence CC-BY-4.0 --copyright "2026 Example Co" --packs core,software --language en
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py check . --since ../handbook-1.3.0/dist
python3 external/handbook-base/tools/handbook.py build .
python3 external/handbook-base/tools/handbook.py build . --check
python3 external/handbook-base/tools/handbook.py build . --since ../handbook-1.3.0/dist
python3 external/handbook-base/tools/handbook.py audit . ../website ../deploy-bot --markdown conformance.md
python3 external/handbook-base/tools/handbook.py audit . ../website --json --report audit.json
python3 external/handbook-base/tools/handbook.py init-repository ../website --kind code,docs \
  --visibility public --source dist --licence Apache-2.0 --copyright "2026 Example Co"
python3 external/handbook-base/tools/handbook.py apply ../website
# in a repository, with the tool of its vendored handbook release:
python3 external/handbook/tools/handbook.py apply . --check
python3 external/handbook/tools/handbook.py audit external/handbook/ . --markdown conformance.md
```

`init` writes a new handbook repository: `handbook.toml` with the given name, language, packs,
licence, copyright and release name (default `<name>/handbook`) and the parameters of the packs
as comments, `VERSION` 0.1.0, `CHANGELOG.md` with its section, a commented `exceptions.toml`,
`repository.toml`, `AGENTS.md` with its commands, `README.md`, `.gitattributes` (LF line endings,
see [releases][common-releases-line-endings-and-executable-files]), `REUSE.toml` and the licence texts
in `LICENSES/`, and a `vendir.yml` that vendors handbook-base into `external/handbook-base/`, from
Git (`--source <URL> --ref vX.Y.Z`, by default the tag of the tool's own release) or from a folder
(`--source <path to dist/>`). `AGENTS.md`, `README.md` and `CHANGELOG.md` are written in the
handbook's language through the labels of `locales/`; the configuration files keep English
comments. Licence texts the base ships are copied; for any other licence, such as `LicenseRef-…`,
it writes a placeholder that `check` reports until people replace it with the terms they chose.
It refuses a folder that is not empty, and with `--force` adds only the missing files; it never
replaces a file. Once handbook-base is vendored, `check` and `build` pass.

`init-repository` writes the [repository declaration](#repository-declaration) of a consuming
repository, `.gitattributes`, and its `AGENTS.md` with the instruction to read
`.agents/handbook.md`, the commands that apply and audit with the vendored release, and the
heading for deviations (appended to an existing `AGENTS.md` that lacks it). The text follows
`--language`, by default the language of the release in `--source`. With `--source` it writes a
`vendir.yml` that vendors the handbook release into `handbook_dir`, from Git or from a folder (a
path counts from the current folder); with `--licence` and `--copyright` a `REUSE.toml` for the
repository's own files and their licence text. It never replaces a file.

`check` validates the profile, `VERSION`, `CHANGELOG.md`, `exceptions.toml`, the own rules,
labels, translations and kit components and the catalogue against the schemas and the rules of
this specification; `build` runs the same checks first, stops on an error and writes to `dist/`
next to `handbook.toml` unless `--out` names another folder. With `--since <previous dist>` both
compare with the previous release: a rule ID, area or kit component that is gone without a major
version (in `0.x`, a minor version) is an error, as is a major version whose changelog section has
no `### Migration`; new rules, and what is gone with a major version, are notes; a `VERSION` that
is not later is a warning. `audit` prints the conformance report of [deviations](deviations.md)
in Markdown, in the handbook's language, writes it with `--markdown FILE` and as JSON with
`--report FILE`; it takes the profile folder or a built handbook release, so a repository audits
itself against its vendored release. `apply` links and copies the [kit](kit.md) into a
repository. Every command takes `--json` and then prints its findings in the shared format of
[tooling][common-tooling] instead of its text; the audit's report files are written all the same.

[common-releases]: ../external/common/spec/releases.md
[common-releases-changelog]: ../external/common/spec/releases.md#changelog
[common-releases-licences]: ../external/common/spec/releases.md#licences
[common-releases-line-endings-and-executable-files]: ../external/common/spec/releases.md#line-endings-and-executable-files
[common-tooling]: ../external/common/spec/tooling.md
