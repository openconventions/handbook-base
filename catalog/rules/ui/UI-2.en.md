+++
id = "UI-2"
pack = "ui"
level = "SHOULD"
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Interface texts live in text catalogues"
short = "Visible and spoken texts live in the interface's text catalogues; errors have stable codes apart from their wording."
+++

## Rule

Keep the texts of an interface that people see or hear, such as labels, hints, accessible names
and error messages, in its text catalogue, one per language, never scattered through the code.
Give every error a stable code, and take the wording for people from the catalogue. Language and
tone follow DOC-1 and, where there is one, the voice of the brand.

## Why

One place for texts means one place for tone, spelling and changes, and for every language the
interface offers. A code instead of the wording keeps an error findable in logs, tests and support
requests, without a rewording breaking them.

## Example

The code raises `upload.too-large`; the catalogue `texts/en.json` maps it to "The file is larger
than 10 MB. Choose a smaller one." and `texts/de.json` to its German text. The test checks the
code, so improving the sentence breaks nothing.
