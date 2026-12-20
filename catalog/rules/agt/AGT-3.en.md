+++
id = "AGT-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Repositories follow a pinned handbook release"
short = "A repository pins a handbook release in `{{handbook_dir}}` and lists its deviations in AGENTS.md."

[params.handbook_dir]
description = "Folder of a repository that holds the vendored handbook release."
default = "external/handbook/"
+++

## Rule

Vendor a release of the organisation's handbook into `{{handbook_dir}}`: a committed copy, checked
against its manifest and updated on purpose, as CODE-8 describes for shared parts. Link or copy its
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

- DOC-8: The scanned minutes keep the file names the archive's scanner gives them, because the
  archive index refers to them.
```
