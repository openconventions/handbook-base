# Handbook specification

Version 0.1.0 (draft). This specification defines how an organisation keeps one handbook of rules
for people and AI agents, built from a shared catalogue, and how every repository of the
organisation follows it.

## Conformance language

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT",
"RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this specification are to be interpreted
as described in BCP 14 ([RFC 2119](https://www.rfc-editor.org/rfc/rfc2119),
[RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)) when, and only when, they appear in all
capitals, as shown here.

## Terms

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

Machine-readable schemas live in [`schemas/v1/`](../schemas/v1/); the manifest and findings
schemas are those of common. The reference implementation is `tools/handbook.py`; how it behaves,
with its command lines, limits and mechanics, is in [its documentation](../docs/reference-tool.md),
shipped with every release. Agents that adopt Open Conventions for an organisation start with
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

[common]: https://github.com/openconventions/common
[releases]: ../external/common/spec/releases.md
[extension-model]: ../external/common/spec/extension-model.md
[tooling]: ../external/common/spec/tooling.md
[glossary]: ../external/common/spec/glossary.md
