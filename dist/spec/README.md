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
defined once in the [glossary](glossary.md).

## Documents

1. [Rules](rules.md): the rule file format, IDs, levels and translations.
2. [Profiles](profiles.md): how an organisation's handbook selects, sets and adds rules, and what
   its build produces.
3. [Deviations](deviations.md): explanations, exceptions and the conformance report.
4. [Releases](releases.md): the release contract shared by every base repository, licences and
   versioning.
5. [Extension model](extension-model.md): the six steps in which every base of Open Conventions
   is specialised.
6. [Kit](kit.md): components besides rules, how a build ships them and how repositories use
   them.
7. [Tooling](tooling.md): the exit codes and the machine-readable findings (`--json`) shared by
   the tools of every base.
8. [Glossary](glossary.md): the terms of every base, one meaning per word.

Machine-readable schemas live in [`schemas/v1/`](../schemas/v1/). Agents that adopt Open
Conventions for an organisation start with the skill
[`adopt-open-conventions`](../skills/adopt-open-conventions/SKILL.md).
