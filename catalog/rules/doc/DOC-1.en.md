+++
id = "DOC-1"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Prose in one language, code in English"
short = "Prose is in `{{prose_language}}`, commits and pull requests in `{{commit_language}}`; code, comments, logs in English."

[params.prose_language]
description = "The language of prose as a BCP 47 tag: documentation and agent files."
default = "en"

[params.commit_language]
description = "The language of commit messages and the texts of pull requests as a BCP 47 tag; by default that of prose."
default = "{{prose_language}}"
+++

## Rule

Write prose in the language `{{prose_language}}` (a BCP 47 tag such as `en` or `de`): documentation,
READMEs and agent files. Write commit messages and the texts of pull or merge requests in the
language `{{commit_language}}`, which is the language of prose unless the handbook sets
`commit_language` (see GIT-1). Write everything that belongs to code in English: identifiers,
comments, test names, logs, the names of code files and folders, URL paths, tables and columns.
Pages written for people, such as the pages of a handbook, may be named in the prose language, in
ASCII as DOC-8 asks. Fixed words of a format stay as the format defines them, such as the commit
types of GIT-1.

Texts inside a product, such as an interface, a website or letters to customers, follow that
product's own language rules. A document that is deliberately in another language, such as a
guide for members or a specification for a customer, is named in `AGENTS.md`.

## Why

One language for prose keeps search, links and reviews simple, and people write best in the
language they think and discuss in. Code stays English because libraries, tools and error messages
are English, and identifiers that mix two languages are hard to read.

## Example

A school whose handbook sets `prose_language` to `de` writes the README of its timetable export
in German. The script is called `export_timetable.py`, its function `load_lessons()`, and the
commit message reads `fix: leere Zeilen im Stundenplan-Export entfernen`. The handbook page about
it is called `stundenplan-export.md`. The timetable page for parents follows the school's own
guide for texts. Example Co, whose handbook sets `prose_language = "de"` and
`commit_language = "en"`, writes its READMEs in German and the commit message
`fix: remove empty rows from the timetable export`.
