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

| Term | Meaning |
| --- | --- |
| Catalogue | The versioned set of general rules published by this repository, grouped into packs. |
| Pack | A named group of rule families that an organisation adopts as a whole, for example `core` or `software`. |
| Rule | One requirement with a stable ID, a level and a rationale. |
| Level | `MUST`, `SHOULD` or `MAY`, with the meaning of BCP 14. |
| Parameter | A declared variable in a rule, set by the organisation (for example a folder name). |
| Profile | The organisation's selection of packs, parameter values, own rules and deviations, kept in its handbook repository. Same idea as an OSCAL profile. |
| Own rule | A rule an organisation adds itself; its ID starts with `X-`. |
| Explanation | The reason an organisation or repository does not follow a `SHOULD` rule ("comply or explain"). |
| Exception | A registered, time-limited permission not to follow a `MUST` rule. |
| Operator | The person who instructs an agent or does the work in a repository. |
| Release | A tagged version of a repository whose contract is the `dist/` folder and its `manifest.json`. |
| Repository declaration | `repository.toml` of a repository: its name, kind, visibility and deselected kit components. |
| Kit | The files besides rules that a handbook release carries, one component per folder. |
| Component | One part of the kit, such as an agent skill, a hook or a template, delivered by reference or as a scaffold. |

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

Machine-readable schemas live in [`schemas/v1/`](../schemas/v1/). Agents that adopt Open
Conventions for an organisation start with the skill
[`adopt-open-conventions`](../skills/adopt-open-conventions/SKILL.md).
