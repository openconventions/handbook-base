+++
id = "DOC-5"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "One authoritative place per statement"
short = "Every statement has one authoritative place; other places link to it instead of repeating it."
+++

## Rule

Write each fact, rule or decision in one place and link to it from everywhere else. Where a copy
cannot be avoided, such as generated files or translations, say where the original lives. When two
places disagree, fix the authoritative one and replace the other with a link.

## Why

Copies drift apart, and then nobody can tell which one is right.

## Example

The `README.md` links to the commands in `AGENTS.md` instead of listing them a second time. The
dates of the meetings live in the shared calendar, and the newsletter links to it.
