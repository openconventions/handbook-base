+++
id = "AGT-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Repositories follow a pinned handbook release"
short = "A repository pins a handbook release in `{{handbook_dir}}` and records its deviations in `repository.toml`."

[params.handbook_dir]
description = "Folder of a repository that holds the vendored handbook release."
default = "external/handbook/"
+++

## Rule

Vendor a release of the organisation's handbook into `{{handbook_dir}}`: a committed copy, checked
against its manifest and updated on purpose, as CODE-8 describes for shared parts. Link or copy its
agents' core to `.agents/handbook.md`, and start `AGENTS.md` with an instruction to read it.

Record the repository's deviations from `SHOULD` rules in its declaration `repository.toml`
(REPO-4), one `[[explanation]]` per rule with its ID in `rule` and a `reason`, and say in
`AGENTS.md` that they are there. A deviation from a `MUST` rule needs an exception in the
organisation's `exceptions.toml` whose scope covers the repository; `repository.toml` does not
repeat it.

## Why

A pinned release shows which rules a repository follows and lets it update on purpose. One fixed
place for deviations, which tools can read, keeps them visible to people, agents and the audit.

## Example

```toml
[[explanation]]
rule = "DOC-8"
reason = """The scanned minutes keep the file names the archive's scanner gives them, \
because the archive index refers to them."""
```
