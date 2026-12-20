+++
id = "AGT-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Repositories follow a pinned handbook release"
short = "A repository pins a handbook release in `{{handbook_dir}}` and lists its deviations in AGENTS.md."

[params.handbook_dir]
description = "Folder of a repository that holds the vendored handbook release."
default = "external/handbook/"
+++

## Rule

Keep a copy of a release of the organisation's handbook in `{{handbook_dir}}` (vendoring), check
it against its manifest, and update it on purpose, like any other dependency. Link or copy its
agents' core to `.agents/handbook.md`, and start `AGENTS.md` with an instruction to read it.

List the repository's deviations in `AGENTS.md` under the heading "Deviations from the handbook",
or that heading in the handbook's language, one item per rule: `- ID: reason`, with a reason of
at least one full sentence.

## Why

A pinned release shows which rules a repository follows and lets it update on purpose. One fixed
place for deviations keeps them visible to people, agents and the audit.

## Example

```markdown
## Deviations from the handbook

- DOC-7: The club records its decisions in the minutes of the general meeting, kept by the board.
```
