+++
id = "DOC-9"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "References to neighbouring repositories"
short = "References to neighbouring repositories use paths from the repository root that exist; neighbours are only read."
+++

## Rule

Refer to a neighbouring repository of the workspace (see REPO-1) in running text and code spans by
a path relative to the repository root, such as `../website/docs/`, and in Markdown links by a path
relative to the file, as Markdown requires. Point to a path that exists today. Name targets that
move often, such as single sections, by a stable ID, such as a rule ID, a decision number or a
section number, rather than by file and line.

Only read neighbouring repositories when you follow such a reference; fix what is wrong there in
that repository, not by rewriting it in the one that refers to it.

## Why

When a file moves, a reference silently leads nowhere, and an agent then works without the source
it should rely on. Because all repositories sit side by side, the same path works for everyone,
and a fixed base makes references checkable.

## Example

From `docs/` of the `app` repository, the text names `../website/docs/events.md`, and the link
reads `[Events](../../website/docs/events.md)`. A check can then report every reference whose
target repository is cloned but whose path is missing.
