+++
id = "DOC-5"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "One authoritative place per statement, the current state"
short = "Every statement has one authoritative place that describes the current state; other places link to it."
+++

## Rule

Write each fact, rule or decision in one place and link to it from everywhere else. Where a copy
cannot be avoided, such as generated files or translations, say where the original lives. When two
places disagree, fix the authoritative one and replace the other with a link. An explanation, a
reference and a how-to on the same subject may stand side by side, as long as they do not make the
same statement twice.

Describe the current state: no logbook paragraphs, no "since version 2" or "formerly". Keep apart
what the source intends, what someone observed on a running system, with its date and source
(WORK-2), and what is only planned. History lives in Git, in the changelog, in the decision records
(see DOC-7) or in an archive that never counts as a rule.

## Why

Copies drift apart, and then nobody can tell which one is right. Whoever reads a page wants to
know how things are, not how they came to be, and a "since version 2" is only half true after the
next release.

## Example

The `README.md` links to the commands in `AGENTS.md` instead of listing them a second time. The
dates of the meetings live in the shared calendar, and the newsletter links to it. When the
booking of boats moves to a new form, the page describes the form; the old procedure stays in the
Git history.
