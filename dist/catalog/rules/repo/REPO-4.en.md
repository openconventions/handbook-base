+++
id = "REPO-4"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "retired"
replaced_by = ["AGT-1", "AGT-3", "DOC-6", "OSS-1"]
title = "Every repository has the same base files"
short = "Every repository has a README, AGENTS.md, its rights, an ignore file, its declaration and the pinned handbook release."
+++

## Rule

Give every repository the same base files, so people and agents find the same things in the same
places:

| Base file | What it does |
| --- | --- |
| README | Says what the repository is, why, and how to start (DOC-6) |
| `AGENTS.md` | The entry for agents, which says where the repository's deviations are (AGT-1, AGT-3) |
| A licence or rights notice | Says under which terms the content may be used, or that it may not |
| An ignore file | Keeps build output, local data and environment files out of version control |
| `repository.toml` | Declares the repository's name, kinds, visibility and deviations for the handbook's tools |
| The pinned handbook release | The rules the repository follows, with its core for agents (AGT-3) |

The organisation's handbook may add files that every repository needs, such as the settings that
block agents from reading secrets (SEC-1) or the configuration of the update service. Archived
repositories are exempt.

## Why

A repository that looks like every other is quick to work in, and a missing file shows at once
what is missing. What must hold without exception is secured by such a file, not by a sentence
(DOC-4).

## Example

In the reference setup, `init-repository` of the handbook tool writes `repository.toml`,
`AGENTS.md` and, with a licence, `REUSE.toml` and its licence text; `vendir.yml` pins the handbook
release in `external/handbook/`, and `.gitignore` is the ignore file. A private repository whose
content is not licensed has a `RIGHTS.md` that says so.
