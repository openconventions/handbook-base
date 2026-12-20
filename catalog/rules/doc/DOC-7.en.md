+++
id = "DOC-7"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
extensible = true
title = "Decisions are recorded"
short = "Decisions that are costly to reverse have one authoritative record, by default one file each in `{{decisions_dir}}`."

[params.decisions_dir]
description = "Folder of the decision records, relative to the repository."
default = "docs/decisions/"
+++

## Rule

Record decisions that are costly to reverse or that others will ask about, such as structure,
tools, data formats, licences, fees or the rules of membership: context, options considered,
decision and consequences. By default, write one file per decision in `{{decisions_dir}}`;
[MADR](https://adr.github.io/madr/) is a good format for this.

Decisions may live in other places instead, such as an issue tracker, the minutes of a meeting or
a specification, as long as each decision has exactly one authoritative place and the README or
`AGENTS.md` says where the decisions are. A decision taken in a meeting links to its minutes (see
GOV-1). When a later decision changes or replaces one, record it as a new entry and mark the old
one as superseded, with a pointer to the new one, instead of deleting or rewriting it.

## Why

The reasons behind a decision are forgotten first. Without them, people repeat old discussions or
undo choices whose reasons still hold. A visible pointer from the old entry shows at once whether
a decision still holds.

## Example

The record `0003-store-sessions-in-the-database.md` in `{{decisions_dir}}` names the options that
were compared, the one chosen and what it costs. The club keeps its decisions in the minutes of
the general meeting instead, and its README says so. When the general meeting of 2027 raises the
annual fee, the decision of 2024 that set it gets a note "superseded" with a link to the new
minutes.
