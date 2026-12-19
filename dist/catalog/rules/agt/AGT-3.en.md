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

Vendor a release of the organisation's handbook into `{{handbook_dir}}`, check it against its
manifest, and update it like any other dependency. Link or copy its agents' core to
`.agents/handbook.md`, and start `AGENTS.md` with an instruction to read it.

List the repository's deviations in `AGENTS.md` under the heading "Deviations from the handbook",
one item per rule: `- ID: reason`, with a reason of at least one full sentence.

## Why

A pinned release shows which rules a repository follows and lets it update on purpose. One fixed
place for deviations keeps them visible to people, agents and the audit.

## Example

```markdown
## Deviations from the handbook

- GIT-1: Commits come from the site generator, which writes its own messages.
```
