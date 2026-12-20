+++
id = "DOC-8"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "File names in kebab-case ASCII"
short = "New files and folders are named in kebab-case ASCII; entry files, code and third-party files keep their conventions."
+++

## Rule

Name new files and folders in kebab-case ASCII, without spaces: `boat-bookings.md`, with letters
such as ä written as ae. Use capitals only for entry files that should stand out in a folder, such
as README, AGENTS, CHANGELOG, CONTRIBUTING, LICENSE, SECURITY, SKILL and VERSION.

Code files and folders are named in English (DOC-1) and follow the convention of their language
(`build_tokens.py`, `BrandMark.tsx`). Pages written for people may be named in the prose language of
DOC-1, in ASCII as above. Files from third parties keep their original names, and so do names that a
tool or platform prescribes, such as `.github` or `Dockerfile`. Existing names stay; rename a file
only for a reason of its own, since renaming breaks links.

## Why

ASCII without spaces works in every shell, every URL and on every file system, and one style makes
files easy to find and to type.

## Example

The school writes its handbook in German and names its pages `stundenplan-export.md` and
`pruefungsplan.md`, not `Stundenplan Export.md` or `prüfungsplan.md`; its script is called
`export_timetable.py`, and the font it ships keeps its name `Inter-Regular.ttf`.
