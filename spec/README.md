# Handbook specification

This specification defines how an organisation keeps one handbook of rules
for people and AI agents, built from a shared catalogue, and how every repository of the
organisation follows it.

## Conformance language

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT",
"RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this specification are to be interpreted
as described in BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119),
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) when, and only when, they appear in all
capitals, as shown here.

## Principles

- **Comply or explain.** Every rule can be deviated from: a lasting departure from a `SHOULD` rule
  is explained with one reason, a `MUST` rule needs a registered exception
  ([deviations](deviations.md)).
- **Strict only where it matters.** `MUST`, and an error of a tool, are kept for what breaks or
  causes harm without them: the formats and fields that tools read, secrets and personal data,
  what agents do on live systems, releases that do not verify, licence texts that travel with a
  release. Everything else is a recommendation with a good default, and a tool reports it as a
  warning or a note.
- **Rules with reasons.** Every rule has a stable ID, a level, a revision and a reason, and may
  have an example ([rules](rules.md)).
- **No legal advice.** A rule that touches the law, such as one about personal data or consent, is a
  working aid; the law that applies to the organisation comes first.
- **Two audiences.** Agents load a short core and read an area file before work it covers; people
  read the full text with its reasons ([profiles](profiles.md#two-audiences)).
- **Adopted, not inherited.** An organisation adopts and vendors a release of the catalogue, then
  selects, sets and adds in its own profile; no handbook inherits from another (decision 0030 of
  the project).

The terms of every base, such as pack, profile, kit component, placement and repository kind, are
defined once in the [glossary][glossary] of common.

## Documents

1. [Rules](rules.md): the rule file format, IDs, levels and translations.
2. [Profiles](profiles.md): how an organisation's handbook selects, sets and adds rules, and what
   its build produces.
3. [Deviations](deviations.md): explanations, exceptions and the conformance report.
4. [Kit](kit.md): components besides rules, how a build ships them and how repositories use
   them.

Shared by every base, in the repository [common][common]:

- [Releases][releases]: the release contract shared by every base repository, licences and
  versioning.
- [Extension model][extension-model]: the six steps in which every base of Open Conventions is
  specialised.
- [Tooling][tooling]: the exit codes and the machine-readable findings (`--json`) shared by the
  tools of every base.
- [Glossary][glossary]: the terms of every base, one meaning per word.

The catalogue itself: the packs and areas in [`catalog/catalog.toml`](../catalog/catalog.toml), the
rules in [`catalog/rules/`](../catalog/rules/) and the kit components in [`kit/`](../kit/).
Machine-readable schemas live in [`schemas/v1/`](../schemas/v1/); the manifest and findings
schemas are those of common. Agents that adopt Open Conventions for an organisation start with
the skill [`adopt-open-conventions`](../skills/adopt-open-conventions/SKILL.md).

## Extension model

A handbook specialises this base along the six steps of the [extension model][extension-model]
of Open Conventions, each in one registered place:

| Step | Where |
| --- | --- |
| Vocabulary and schema | [Rules](rules.md), packs and areas in [`catalog.toml`](../catalog/catalog.toml), [kit components](kit.md), [schemas](../schemas/v1/) |
| Selection | Packs in [`handbook.toml`](profiles.md#profile-file); `applies_to` against the [repository declaration](profiles.md#repository-declaration); `kit.deselect` |
| Parameters with defaults | [Rule parameters](rules.md#parameters) and [component options](kit.md#parameters) |
| Own additions | [Own rules](profiles.md#own-rules), [amendments](profiles.md#amendments), [own languages and translations](profiles.md#own-languages-and-translations), own components and [replacements](kit.md#replacing-a-catalogue-component) |
| Deviation with a reason | [Explanations and exceptions](deviations.md) |
| A built release | The [build output](profiles.md#build-output) and [`apply`](kit.md#in-the-build-and-in-repositories) |

### Where to add what

Everything has a default; an organisation adds a place only when it needs it.

| Extension | Where | Read |
| --- | --- | --- |
| More packs, parameter values (`git_autonomy`, folders) | `handbook.toml` | [profiles](profiles.md#profile-file) |
| A stricter parameter value for one repository | `[params]` in `repository.toml` | [repository declaration](profiles.md#repository-declaration) |
| Own titles of catalogue areas, and pages that are no rule | `[areas]`, `pages/<key>.md` | [own rules](profiles.md#own-rules), [own pages](profiles.md#pages) |
| Own rules, in the handbook's language, and areas | `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, `[areas]` | [own rules](profiles.md#own-rules) |
| The organisation's details on a catalogue rule, or a wider scope of it | `amend/<ID>.<lang>.md` | [amendments](profiles.md#amendments) |
| How the agents' core and the pages for people look (rules and budget of the core, emojis) | `[settings]` in `handbook.toml` | [two audiences](profiles.md#two-audiences) |
| Retired own IDs | `[[retired]]` in `handbook.toml` | [profile file](profiles.md#profile-file) |
| Own labels, languages and translations | `locales/`, `translations/` | [own languages](profiles.md#own-languages-and-translations) |
| Own kit components, replacing a catalogue one or leaving one out | `kit/x-<id>/`, `[kit]` in `handbook.toml` | [kit](kit.md) |
| Own checks that the audit runs in every repository, with their requirements | `kit/x-<id>/` of kind `check` | [checks](kit.md#checks) |
| Deviations of the organisation | `exceptions.toml` | [deviations](deviations.md) |
| Deviations of one repository | `[[explanation]]` in `repository.toml` | [explanations](deviations.md#explanations) |

## Reference tool

The reference tool is `tools/handbook.py`; how it behaves, with its command lines, limits and
mechanics, is in [its documentation](../docs/reference-tool.md), shipped with every release.

[common]: https://github.com/openconventions/common
[releases]: ../external/common/spec/releases.md
[extension-model]: ../external/common/spec/extension-model.md
[tooling]: ../external/common/spec/tooling.md
[glossary]: ../external/common/spec/glossary.md
