+++
id = "CODE-6"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Generated files are marked and fresh"
short = "Generated files are marked, never edited by hand, and the checks detect when they no longer match their source."
+++

## Rule

Make generated files recognisable, by a header, a folder of their own or a marker the platform
understands. Never edit them by hand; renew them only through their generator. Name the
generator and its source, and let the repository's checks detect when a committed file no longer
matches its source.

## Why

Otherwise the next run of the generator overwrites a manual change and nobody notices, and a
stale file only shows when something built on it breaks in production.

## Example

A client generated from an API contract starts with the line `// Code generated … DO NOT EDIT.`, and
the check gate regenerates it and fails on a difference. A table of contents in the documentation is
rebuilt by a script that the checks run.
