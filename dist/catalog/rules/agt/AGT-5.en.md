+++
id = "AGT-5"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Agent files have fixed places"
short = "The core is `.agents/handbook.md`, context for agents lives in `.agents/`, skills in `{{skills_dir}}`."

[params.skills_dir]
description = "Folder of a repository from which agents load skills in the Agent Skills format."
default = ".agents/skills/"
+++

## Rule

Keep the files that only agents need in fixed places:

| Path | Content |
| --- | --- |
| `.agents/handbook.md` | the agents' core of the pinned handbook release (AGT-3) |
| `.agents/<topic>.md` | further context for agents that does not fit into `docs/` |
| `{{skills_dir}}<name>/SKILL.md` | skills in the Agent Skills format, own ones or from the handbook release |

Link a skill from the handbook release instead of copying it. A tool that looks for skills in
another folder gets a link to `{{skills_dir}}`, not a second set.

## Why

Whoever opens a repository finds the core, the context and the skills in the same spot, and every
agent sees the same skills. A procedure written as a skill costs context only when it is needed.

## Example

In the reference setup, Claude Code finds the skills through a link `.claude/skills`, and a
skill of the handbook release is linked from `external/handbook/skills/`:

```sh
mkdir -p .claude .agents/skills
ln -s ../.agents/skills .claude/skills
ln -s ../../external/handbook/skills/release-notes .agents/skills/release-notes
```
