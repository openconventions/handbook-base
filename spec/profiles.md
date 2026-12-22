# Profiles

An organisation's handbook repository holds its profile: which packs it adopts, which values its
parameters take, which rules it adds and where it deviates. A build merges the catalogue release
with the profile into a handbook release that every repository of the organisation consumes.

## Profile file

The handbook repository MUST contain `handbook.toml`, valid against
[`handbook.schema.json`](../schemas/v1/handbook.schema.json), and a file `VERSION` next to it with
the version of the next release (`1.4.0`), the only place of that version, which the build writes
into the release. It SHOULD keep a `CHANGELOG.md` with a section for that version
([changelog][common-releases-changelog]); `check` warns about a missing one. It looks only at the
heading `## [<VERSION>]` and, for a major version after an earlier release, `### Migration`; category
names of the organisation's own below a version are allowed.

<!-- validate: handbook.schema.json -->
```toml
packs = ["core", "software", "release", "ui"]

[standard]
source = "external/handbook-base"   # the catalogue release, vendored; its VERSION is the catalogue's
language = "de"                      # language of the built handbook

[organisation]
name = "Example Co"
repositories = "https://git.example.com/example-co"
copyright = "2026 Example Co"         # or one line per holder: ["2026 Example Co", "2027 …"]
licence = "LicenseRef-Example-Co"     # the organisation's own texts; LICENSES/LicenseRef-Example-Co.txt

[release]
name = "example-co/handbook"         # name of the built release; its version is in VERSION

[settings.core]
add = ["CI-1"]                       # further rules in the agents' core; remove leaves marked ones out
max_lines = 80                       # optional budget that check reports; also max_words

[settings.docs]
emoji_style = "guided"               # emojis of the legend on the pages for people only
emoji = { security = "🔒", deviations = "🧭", exceptions = "⏳", explanations = "💬", MUST = "❗" }

[kit]
deselect = ["editorconfig"]          # catalogue components the organisation leaves out
strict = ["update-gate"]             # catalogue checks whose errors count also about SHOULD rules

[[retired]]
id = "X-OPS-2"
reason = "The server room is gone, and with it the rule."

[params]
private_dir = "../_private/<repo>/"
git_autonomy = "local"

[areas]
X-HW = { key = "hardware", title = { en = "Hardware", de = "Geräte" }, when = { de = "ein Gerät ausgibst" } }
security = { title = { de = "Sicherheit" } }   # an own title of a catalogue area
```

- `[standard].source` is the folder of the catalogue release, relative to the profile; it holds
  `catalog/`, `locales/`, `kit/`, `schemas/`, `LICENSES/` and `VERSION`, as a release of
  handbook-base and handbook-base itself do. Its `VERSION` is the catalogue's version, which the
  profile does not repeat; the build writes it into `rules.json` and the release manifest. A source
  inside the handbook repository is a vendored release and MUST carry its `manifest.json`,
  against which `check` verifies it; a missing one is an error. A working copy of handbook-base
  outside the repository is used as it is.
- `[organisation]` names the organisation: a company, a club, a team, or one person's account with
  its repositories. `licence` MUST name the licence of its own texts (own rules, amendments,
  labels, translations): an SPDX identifier, or `LicenseRef-…` for terms of its own such as "all
  rights reserved", with the text in `LICENSES/<licence>.txt` of the handbook
  repository unless the catalogue ships it. There is no default; the catalogue's part keeps
  CC BY 4.0 with its attribution ([licences][common-releases-licences]). `copyright` MUST give the
  copyright line of those texts, or one line per holder; the release's `REUSE.toml` names it as
  `SPDX-FileCopyrightText` of the organisation's part.
- `[release]` names the handbook release the build produces; the name and the version from
  `VERSION` go into its `manifest.json`.
- `[settings]` says how the build writes for each audience ([two audiences](#two-audiences)).
- `[kit].deselect` lists catalogue [kit components](kit.md) that the organisation leaves out of its
  handbook, so no repository receives them; that is not a deviation. An own component is left out
  by removing its folder; an entry that names no catalogue component is a warning. `[kit].strict`
  lists [checks](kit.md#checks) whose errors count as if the component said `level = "error"`,
  also about `SHOULD` rules; an own check may say the same with `level` in its `component.toml`. An
  entry that names no component is an error, because a misspelt one would silently leave a gate
  off; one that names a component that is no check or not part of the handbook is a warning.
- `[[retired]]` lists own rule IDs that are no longer used, each with its reason; no rule file is
  needed, and the ID is never assigned again.
- `[params]` holds values for the parameters that rules declare and for the options of
  [kit components](kit.md). A value that nothing declares, or outside the declared `enum`, is an
  error.

## Packs and new rules

- An organisation MUST choose its packs explicitly; `core` is always part of the list, every
  other pack applies only when listed.
- Within a chosen pack, every rule of the pinned catalogue version applies, including rules added
  in later versions once the organisation updates. Not following one is a deviation, which a `MUST`
  rule allows only with an exception ([deviations](deviations.md)).
- The packs of the catalogue and their families are listed in
  [`catalog/catalog.toml`](../catalog/catalog.toml). The pack `reference` has no rules of its own: it
  holds the [kit components](kit.md#catalogue-components) of the reference setup and says in
  [texts of its own](rules.md#texts-of-packs) how that setup follows the rules. An organisation
  adopts it on purpose (decisions 0029 and 0033 of the project).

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
  catalogue's title unless the organisation gives it one: with `title` of an own family mapped to
  it, or with an entry under its key, such as `security = { title = { de = "Sicherheit" } }`.
  The organisation's title comes before the catalogue's in each language; an entry for an area
  without rules is not used, and `check` warns about it.
- `when`, one per language, says before which work agents read the file of the area: it ends the
  sentence "Before you …" (in German "Bevor du …") in the agents' core. Without it, the core names
  the title of an own area; an area of the catalogue keeps the catalogue's text.

## Own pages

Text that is no rule, such as how an agent finds the rules or how a repository is created, lives in
`pages/<key>.md` of the handbook repository, in the handbook's language, starting with its title
(`# …`). The key consists of lower-case letters, digits and hyphens and is neither an area key nor
`handbook` or `deviations`. The build writes each page into `agents/<key>.md` and `docs/<key>.md`
like the area files (with the generated header, local links and emojis as for every file of its
audience), and lists the pages in one line of the agents' core and on the overview page for
people. A kit component can link a page into repositories as a `release` target. Its text follows
the emoji rules of own texts.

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
  revision is an error. A translation of an own rule whose `revision` differs from its canonical
  file is skipped the same way, and the build uses the canonical file.

## Amendments

An organisation MAY add its own details to any rule of the catalogue with an amendment: a file
`amend/<ID>.<lang>.md` in the handbook repository, one per rule and language, canonical in the
language of the handbook and falling back like [own rules](#own-rules) to the primary subtag and
then to English, with a note; hidden files in `amend/` are ignored. Its TOML front matter between
two lines of `+++` MUST validate against
[`amendment.schema.json`](../schemas/v1/amendment.schema.json); the Markdown text after it has no
first- or second-level headings.

<!-- validate: amendment.schema.json -->
```toml
+++
rule = "DEP-1"
applies_to = { kind = ["code"], visibility = ["all"] }
short = "The preset groups the updates of the content management system in one pull request."
+++

Our preset also groups the updates of the content management system in one pull request.
```

| Field | Required | Meaning |
| --- | --- | --- |
| `rule` | yes | The ID of the catalogue rule, the same as in the file name. |
| `applies_to` | no | The repository kinds and visibility the text applies to, within those where the rule applies; without it, the text applies wherever the rule does. |
| `widen` | no | A wider `applies_to` of the rule for the whole organisation, such as a rule for code that the organisation applies to infrastructure as well. |
| `short` | no | The addition in one line that is true on its own, at best at most 120 characters; the agents' core shows it after the rule's short text, so a stricter `MUST` rule is visible there too. It does not bring a rule into the core. |

- Only the canonical file carries `applies_to` and `widen`; a file in another language translates
  the text and `short` and carries only `rule` besides. A file without text needs `short` or
  `widen`.
- `widen` MUST keep every kind and visibility the rule applies to; a narrower scope is a
  [deviation](deviations.md) and an error here. The built rule, `rules.json` and the audit use the
  wider scope.
- An amendment adds to a rule and MUST NOT weaken it; anything that does is a deviation. On a `MUST`
  rule it may only add obligations, and `check` notes every amendment of a `MUST` rule; loosening a
  `MUST` rule needs an [exception](deviations.md#exceptions).
- An own rule (`X-…`) has no amendment: the organisation changes its text in the rule itself, and an
  amendment of it is an error.
- The build appends the text below the "Rule" section of the rule in `agents/` and `docs/`, after
  the [texts of the packs](rules.md#texts-of-packs), marked as the organisation's addition (label
  `amendment`) and, with `applies_to`, naming the kinds and visibility it is for (`amendment_for`,
  "for repositories of kind infra"). Where the rule is in the agents' core, its line there adds the
  amendment's `short` (`amendment_short`, `amendment_short_for`); without `short`, the line stays as
  it is, because the core says that the additions are in the area files. `check` warns about an
  amendment of a `MUST` rule with a text but no `short`, because the core would not show the
  stricter rule, and notes a `short` of a rule outside the core. `rules.json` lists the text with
  its `short`, language and `applies_to` under `amendments`. An amendment is not a deviation and is
  not listed in `docs/deviations.md`.

## Build output

The build MUST produce a release whose `dist/` contains at least:

| Path | Content |
| --- | --- |
| `agents/handbook.md` | The agents' core: when to read which area file, and one line for every core rule. |
| `agents/<area>.md` | Full rule texts per area, without the "Why" sections. |
| `docs/<area>.md` | Full rule texts with reasons, for people. |
| `docs/handbook.md` | The overview for people: the areas with their number of rules, the deviations, the own pages and, with `emoji_style = "guided"`, the legend of the emojis. |
| `agents/<key>.md`, `docs/<key>.md` | The [own pages](#own-pages), if any. |
| `rules.json` | Every rule with origin, catalogue version, revision, level and deviation, and the retired IDs, so that the audit notes an explanation of one instead of warning. |
| `docs/deviations.md` | All deviations of the organisation from the catalogue, with reasons. |
| `kit/<id>/` and `kit.json` | The files of the [kit components](kit.md) of the handbook and their list. |
| `tools/`, `schemas/` and `locales/` | `handbook.py` of the base with its modules and `oc_release.py` and `oc_tools.py` of common, the schemas they read (those of common in `schemas/common/v1/`) and the labels of the handbook, resolved for its language and English, so that every repository runs `apply` and `audit` with its vendored release. |
| `LICENSES/` and `REUSE.toml` | The licence texts and the licence of every file ([licences][common-releases-licences]). |
| `manifest.json` | The release manifest of [releases][common-releases]. |

`<area>` file names are the English area keys of the catalogue in every language, so paths are the
same in every organisation. Only areas with at least one rule get files.

### Two audiences

Files for agents (`agents/`) and pages for people (`docs/`) come from one text; the profile says
where they differ:

- **The agents' core** (`[settings.core]`) and the repository's `AGENTS.md` load in every session, so
  together they stay short: agents follow short files more reliably, and what must hold without
  exception is secured by a technical block, not by more text. The core first says, one line for each
  area, before which work agents read the area's file, because a rule outside the core is followed
  only by an agent that read it there. Then it has one line for every `MUST` rule and every
  [core rule](rules.md#core-rules). `add` and `remove` in `[settings.core]` change the choice, except
  that a `MUST` rule stays; `rules = "all"` gives every rule its line. A line marks the level only
  where it is not `SHOULD`. `max_lines` and `max_words` are an optional budget: `check` and `build`
  warn about a core that exceeds it and note its size.
- **Links** stay as written in both audiences.
- **Emojis** (`[settings.docs]`): with `emoji_style = "guided"`, the build puts one emoji of the
  legend `emoji` into the title and every second-level heading of the pages it generates in
  `docs/`, and nowhere else: an area page takes the emoji of its area key, an own page that of its
  key (in `docs/` only), a rule heading that of
  its rule ID or else of its level (`MUST`, `SHOULD`, `MAY`), `docs/deviations.md` those of
  `deviations`, `exceptions` and `explanations`, and the overview `docs/handbook.md` that of
  `handbook`, which also shows the legend for people. Without `emoji_style` here, the pages follow
  the parameter `emoji_style` of rule DOC-3, so one value governs the pages people write and those
  the build writes; with `none` the pages carry none.
  Files for agents carry no emojis, so `check` warns about an emoji in running text of an own text
  that reaches `agents/`: in the title, short text, Rule or Example of an own rule or of
  an own translation, in an amendment, in an explanation of `exceptions.toml`, in the title of an
  own area, in an own page and in an own label. An emoji in a code span or code block is content,
  not decoration, and stays everywhere. Under `guided`, the emoji that leads a list item and a
  table cell that is one emoji are decoration as decision 0020 allows it: the pages for people keep
  them and the build takes them out of the files for agents; any other emoji of the item or row is
  running text. The build also warns about a file for agents that holds an emoji outside code,
  whatever text it came from. An emoji in running text of a Why section, which only the pages for
  people show, is a warning, since emojis come from the legend. `check` also warns about keys of the
  legend it does not know, values that are not exactly one emoji (one grapheme, such as `🔒`,
  `🏷️`, `1️⃣` or a sequence joined by zero-width joiners), places without an emoji under `guided`
  and a legend under `none`; none of them stops a build.
- **Stable anchors**: every rule on a page for people starts with `<a id="<id>"></a>`, the rule ID
  in lower case (`#x-doc-2`), so links to a rule survive emojis, translations and new titles.

The build:

- takes the rules of the adopted packs whose status is `active` or `deprecated`, and the own
  rules;
- writes the area files for agents without "Why", and the agents' core, which names the area files by
  their path in the repository, below `handbook_dir`, because repositories link or copy the core to
  another place;
- marks every rule that the organisation explains in `exceptions.toml`: the full text says for
  which scope and why, a one-line entry in the core says "explained for" its scope;
- appends the texts of the adopted packs and every [amendment](#amendments) to their rules;
- uses the profile's language for rules and labels (`locales/<lang>.toml`, the organisation's
  before the catalogue's), falls back to the language's primary subtag and then to English for
  each missing translation, and reports every fallback;
- fills in parameters with the profile's values or the declared defaults, and the built-in
  parameter `{{release_version}}` with the version from `VERSION`;
- starts every generated Markdown file with a one-line comment that names the release and says
  the file is generated;
- is deterministic: the same catalogue and profile give the same bytes, without timestamps. A
  build can therefore be checked by building again and comparing;
- marks an exception or explanation given for an older revision of its rule as one to review, and
  does not evaluate dates; that is the [audit](deviations.md#audit-and-conformance-report)'s job.

## Consuming repositories

A repository of the organisation SHOULD pin a version of the handbook release and point people and
agents to it (rule `AGT-3`). The reference tool does this by vendoring the release into
the parameter `handbook_dir` of `AGT-3` (default `external/handbook/`), linking or copying its
agents' core to
`.agents/handbook.md`, and starting `AGENTS.md` with an instruction to read it. Repository-level
deviations are `[[explanation]]` entries in its [declaration](#repository-declaration), in the
format of [deviations](deviations.md#explanations); `AGENTS.md` says that they are there.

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

[params]
git_autonomy = "propose"              # stricter than the handbook's value: no deviation
check_command = "npm run check"       # describes the repository (per_repository): no deviation

[kit]
deselect = ["editorconfig"]           # kit components this repository does not use

[[explanation]]
rule = "GIT-1"
reason = "Content edits come from the editor of the hosting, which writes its own commit messages."
```

- `name` is the name that scopes of deviations match; the folder name is only a fallback. The audit
  reports two audited repositories with the same name as an error, a name that differs from the one
  of the Git remote `origin` as a warning, and one that differs only from the folder's name as a
  note.
- `kind` takes the values of `applies_to.kind` of rules, without `all`; `visibility` is
  `private` or `public`. A rule or kit component applies when its `applies_to` names `all` or one
  of the repository's kinds, and `all` or its visibility. A rule that does not apply needs no
  deviation.
- `params` sets parameters of the handbook's rules for this repository, such as `git_autonomy =
  "propose"` (decision 0027 of the project). For a parameter whose rule declares an `order`
  ([parameters](rules.md#parameters)), a value at least as strict as the handbook's needs no
  deviation; a looser value, or another value of a parameter without `order`, is a deviation from
  every rule that uses it and applies to the repository, recorded like any other (an explanation, or
  for a `MUST` rule an exception in `exceptions.toml` of the organisation whose scope covers the
  repository). The audit reports a value outside the `enum` of a parameter with `order`, and a looser
  value without that deviation where a `MUST` rule uses the parameter, as errors; a looser value
  that only `SHOULD` rules use, an unknown parameter, a value outside the `enum` of a parameter
  without `order` and another value of such a parameter are warnings. The built files
  keep the handbook's value, so the repository also names its own value in `AGENTS.md`, which agents
  read before the handbook ([precedence](#precedence)). A parameter that its rules declare
  `per_repository` ([parameters](rules.md#parameters)), such as `check_command = "npm run check"`,
  describes the repository: any value is no deviation, the audit notes it, and the checks get it in
  their options.
- `handbook_dir` is optional, because the handbook states its folder once, in the parameter
  `handbook_dir` of `handbook.toml`, and its release names that folder in `kit.json`; without it,
  a tool finds the vendored release that names its own folder. Given, it is a folder without `./`,
  `..` or `//` and MUST equal the handbook's parameter; `apply` refuses and the audit warns about a
  difference.
- `kit.deselect` lists [kit components](kit.md) the repository does not use.
- `explanation` lists the repository's [explanations](deviations.md#explanations) of `SHOULD` rules,
  one entry per rule with `rule`, `reason` and optionally `revision`.

## Precedence

When rules leave room for interpretation, or add to each other, the more specific source wins: the
operator (the person who instructs the agent or does the work) first, then the repository's
`AGENTS.md`, then the organisation's handbook, then the catalogue. Precedence never replaces a
deviation: a repository that leaves a `SHOULD` rule for good says why in an explanation, and one
that leaves a `MUST` rule needs an exception registered in the organisation's handbook.

## Tools

A tool for handbooks offers the commands of [tooling][common-tooling]: `init` writes a new handbook
repository that passes `check` and `build` once handbook-base is vendored, `check` validates the
profile, `VERSION`, `CHANGELOG.md`, `exceptions.toml`, the own rules, amendments, labels,
translations and kit components and the catalogue against the schemas and the rules of this
specification, and `build` runs the same checks first, stops on an error and writes the
[build output](#build-output). A build compared with the previous release reports as an error a
rule ID, area or kit component that is gone without a major version (in `0.x`, a minor version),
unless the rule was retired, which breaks nothing, and warns about a major version whose changelog
section has no `### Migration`. A tool MAY move the handbook to another release of the catalogue; it
then says what changed for this handbook, and leaves the version, the changelog and the commit to
people. `audit` reports as
[deviations](deviations.md#audit-and-conformance-report) says, and `apply` delivers the
[kit](kit.md#in-the-build-and-in-repositories) into a repository.

The reference tool is `tools/handbook.py` of handbook-base, which every release of it and
every handbook release built from it ships; its command lines, options and behaviour are in
[its documentation](../docs/reference-tool.md).

[common-releases]: ../external/common/spec/releases.md
[common-releases-changelog]: ../external/common/spec/releases.md#changelog
[common-releases-licences]: ../external/common/spec/releases.md#licences
[common-tooling]: ../external/common/spec/tooling.md
