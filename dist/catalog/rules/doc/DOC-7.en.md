+++
id = "DOC-7"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Decisions are recorded"
short = "Decisions that are costly to reverse are recorded, one file each, in `{{decisions_dir}}`."

[params.decisions_dir]
description = "Folder of the decision records, relative to the repository."
default = "docs/decisions/"
+++

## Rule

Record decisions that are costly to reverse or that others will ask about, such as structure,
tools, data formats, licences, fees or the rules of membership, as one file per decision in
`{{decisions_dir}}`: context, options considered, decision and consequences.
[MADR](https://adr.github.io/madr/) is a good format for this. A decision taken in a meeting
links to its minutes. When a later decision replaces one, mark the old record as superseded
instead of deleting it.

## Why

The reasons behind a decision are forgotten first. Without them, people repeat old discussions or
undo choices whose reasons still hold.

## Example

The record `0003-store-sessions-in-the-database.md` in `{{decisions_dir}}` names the options that
were compared, the one chosen and what it costs. The record `0007-annual-fee-from-2027.md` names
the options the board discussed and links to the minutes of the general meeting that decided.
