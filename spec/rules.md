# Rules

## File format

Each rule MUST be one Markdown file per language with a TOML front matter block between two lines
of `+++`. One file is canonical and carries the full front matter; every other language is a
translation of it. The catalogue is canonical in English. An organisation writes its
[own rules](profiles.md#own-rules) canonically in the language of its handbook, so a German
handbook has `X-HW-1.de.md` and needs no English text.

```text
catalog/rules/<family>/<ID>.<lang>.md     e.g. catalog/rules/sec/SEC-4.en.md
```

The folder is the family in lower case; `<lang>` is a BCP 47 language tag.

The front matter of the canonical file MUST validate against
[`rule.schema.json`](../schemas/v1/rule.schema.json). A translation MUST repeat `id` and
`revision` and MAY repeat `title` and `short`; it MUST NOT carry other fields, which come from the
canonical file.

<!-- validate: rule.schema.json -->
```toml
+++
id = "SEC-4"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Material from live systems"
short = "Material from live systems or customers lives outside the repository in `{{private_dir}}`."

[params.private_dir]
description = "Folder for material that never enters a repository, relative to the repository."
default = "../_private/<repo>/"
+++

## Rule

…

## Why

…

## Example

…
```

The body MUST contain the section `## Rule`, which the build takes the rule's text from, SHOULD
contain `## Why`, and MAY contain `## Example`; it has no other second-level sections and no text
before the first one. `check` warns about a rule without `## Why`, whose pages for people then give
no reason. These headings are markers in every
language; a build replaces them with localised labels. An organisation adds its own details to any
catalogue rule with an [amendment](profiles.md#amendments), not by changing the rule.

## Fields

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | `<FAMILY>-<n>`, for example `SEC-4`. Never reused, never renumbered. |
| `pack` | yes | The pack the rule belongs to. |
| `level` | yes | `MUST`, `SHOULD` or `MAY`. |
| `applies_to.kind` | no | Repository kinds: `all` or any of `code`, `docs`, `assets`, `data`, `infra`. Without `applies_to`, the rule applies to every repository (`all` and `all`). |
| `applies_to.visibility` | no | `all`, `private` or `public`; given together with `kind`. |
| `core` | no, default `false` | Whether the agents' core has the rule's line ([core rules](#core-rules)). |
| `revision` | yes | Increases when the rule is refined, tightened, loosened or changes level; not for wording. |
| `status` | no, default `active` | `active` applies; `draft` is published for comment and does not apply; `deprecated` still applies and names its successor; `retired` no longer applies. |
| `title`, `short` | yes | A title and a one-line summary that is true on its own. About 80 and 120 characters at most read best in the agents' core; `check` warns about longer ones. |
| `replaced_by` | no | IDs that replace a deprecated or retired rule. |
| `checks` | no | Keys of automated checks outside the kit that test this rule, such as a job of a build server. A check that the audit runs is a [kit component](kit.md#checks) of kind `check`, which names the rule in its `implements`. |
| `params` | no | Declared parameters with `description`, `default` and optionally `enum`, the allowed values, `order`, those values from the loosest to the strictest, and `per_repository`, whether the parameter describes the repository ([parameters](#parameters)). |
| `mappings` | no | References to other frameworks, for example `{ framework = "OSPS Baseline", id = "OSPS-AC-01.01" }`. |
| `review_by` | no | Date by which the rule should be reviewed. |
| `must_from` | no | Only for a `SHOULD` rule: the version of the catalogue (for an own rule, of the handbook) in which it becomes a `MUST` rule. The announcement one minor version ahead that [versioning][common-releases-versioning] requires; `check` notes it, warns when the organisation explains the rule, and the built rule says so. |

## Levels and scope

The level says what a deviation needs ([deviations](deviations.md)), so it decides how much
work the rule causes; `applies_to` decides where it causes it. For the catalogue and for an
organisation that writes down its existing rules, comply or explain applies:

- `SHOULD` is the default. It asks for the rule and lets a repository depart with a reason, which
  covers most rules of a way of working.
- `MUST` only where not following the rule clearly causes harm that is hard to undo: leaked
  secrets or personal data, a deployment or a message to people without an instruction, lost
  records that the law or the organisation's statutes require. A text that already allows
  exceptions ("as a rule", "where possible") is a `SHOULD` rule.
- `MAY` for an allowed option that people should know about; it needs no deviation and is rare.
- `applies_to` stays `all` unless the rule makes no sense elsewhere, as when its text names the
  repositories it is for ("repositories that deploy something", "public repositories"); then name
  those kinds or that visibility. A rule that applies but is not followed needs a deviation, not a
  narrower scope.

When in doubt, choose `SHOULD` and `all`, and list the rules for which `MUST` or a narrower scope
is still open as questions for the people who decide.

## Core rules

Every session of an agent loads the [agents' core](profiles.md#two-audiences); the other rules reach
an agent only when it reads their area file. `core = true` marks a rule for the core. A `MUST` rule
is always there and needs no mark. Any other rule is marked only when it counts for every task, or
when an agent cannot know it or would plausibly get it wrong without being told, such as the level of
Git autonomy, the language of commits or that vendored files are never edited. General good practice
that agents follow anyway, and rules for a kind of work that has its own area file, stay out: the core
of all packs that a software organisation uses has at most 30 rules. The mark says how a rule is
delivered, not what it asks, so changing it raises no `revision`.

Each area in `catalog.toml` has a `when` per language, the end of the sentence "Before you …": it
tells agents before which work they read the file of the area.

## Texts of packs

A pack MAY add a text to a rule of any pack: `catalog/packs/<pack>/<ID>.<lang>.md`, in the format of
an [amendment](profiles.md#amendments) with only `rule` in its front matter. The build shows it
below the rule's "Rule" section, before the organisation's amendment, when the handbook adopts that
pack. The pack `reference` uses it to say how the reference setup follows a rule, so organisations
with that setup need no amendment for it.

- The text says how a rule is followed with the tools of the pack. What holds for everyone belongs
  into the rule, what holds for one organisation into its amendment.
- It MAY use the parameters that rules and kit components declare. It falls back between languages
  like a rule, and `rules.json` lists it under `pack_texts`.
- It is part of the rule: an organisation that does it another way says so in its amendment. A
  changed text raises no `revision`; the changelog names it.

## IDs

- A family is a short upper-case code (`DOC`, `SEC`, `GIT` …); every family belongs to exactly one
  pack. The catalogue lists families and packs in [`catalog/catalog.toml`](../catalog/catalog.toml).
- Catalogue IDs MUST NOT start with `X-`. Organisations use `X-` for their own rules
  (`X-ENV-1`) and own families (`X-HW-1`), so they never collide with a later catalogue version.
- A rule keeps its ID while it stays about the same subject; refining, tightening, loosening or a
  new level raises its `revision`. A rule that would cover a different subject MUST get a new ID,
  and the old one is retired.
- Retired IDs stay in the catalogue with their reason and are never assigned again: as a rule
  file with `status = "retired"`, or as an entry `{ id = "DEP-3", reason = "…" }` in `retired` of
  `catalog.toml` once the file is gone. A rule that uses a retired ID is an error.

## Parameters

A rule MAY declare parameters and use them as `{{name}}` in `title`, `short` and its body, in the
canonical file and in translations. A parameter name consists of lower-case letters, digits and
underscores and may have spaces inside the braces (`{{ name }}`); other text in double braces is not
a parameter and stays as it is. Only declared parameters may be used, and an unknown one is an
error; there is no other templating. Two parameters are built in and declared by nobody:
`{{release_version}}`, the version of the handbook release that the build writes, and
`{{release_name}}`, its name from `[release]` of the profile, such as `example-co/handbook`. A
`default` MUST be one of the `enum` values if the parameter has any. A `default` that is exactly
another declared parameter in braces, such as `default = "{{prose_language}}"` of `commit_language`,
takes that parameter's value, so the two agree until the handbook sets the first one; with `enum`,
the value it follows MUST be one of them, and defaults that name each other in a cycle are an error.
Parameters share one namespace across the catalogue and the own rules: two rules that use the same
name mean the same value, so they MUST declare the same `default`, `enum` and `order`, and the same
`per_repository` where both state it. Setting a parameter is configuration, not a deviation.

A parameter with `enum` MAY declare `order`, its values from the loosest to the strictest, such as
`order = ["merge", "branch", "local", "edit", "propose"]` of `git_autonomy`. A repository may then
set a stricter value in its [declaration](profiles.md#repository-declaration) without a deviation; a
looser value, or another value of a parameter without `order`, is a deviation from the rules that
use the parameter (decision 0027 of the project).

A parameter that describes the repository rather than how strictly it follows a rule, such as the
command of its check gate, MAY declare `per_repository = true`. A repository then sets its own value
in its declaration without a deviation, and the audit passes that value to the checks that have the
parameter as an option. A parameter with `order` is a scale of strictness and MUST NOT declare it,
nor may a parameter whose other value would loosen a rule.

## Translations

- A translation MUST carry the same `revision` as the canonical file; a build MUST fail if it does
  not, so no translation silently describes an older meaning.
- A missing translation falls back to the primary subtag of the language and then to English, and
  finally to the canonical file of an own rule; the build reports it.
- An organisation MAY translate catalogue rules in its own handbook repository; an outdated one
  falls back instead of failing the build
  ([own languages and translations](profiles.md#own-languages-and-translations)).

## Status

The build takes rules whose `status` is `active` or `deprecated`; a `deprecated` rule MUST name
its successor in `replaced_by`. `draft` and `retired` rules are not part of a handbook. An entry of
a profile or a repository that still names a retired rule, such as an amendment, an explanation, an
exception or an old ID mapped to it, does nothing and is a note, and the build leaves it out, so an
update that retires a rule breaks nothing and needs no major version; one that names a `draft` rule
is a warning.

[common-releases-versioning]: ../external/common/spec/releases.md#versioning
