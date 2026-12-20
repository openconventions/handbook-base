+++
id = "DEP-4"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "New dependencies are a deliberate choice"
short = "A new dependency comes with its purpose, why nothing existing does, its maintenance and a fitting licence."
+++

## Rule

Add a new dependency only when it is clear what it is needed for, that the repository or the
platform cannot already do it, that it is maintained, and that its licence fits; licence texts
that must ship with it come along. Say so briefly in the commit message or the pull request.

A security finding in a dependency that cannot be fixed at once is fixed by a set date or
accepted as a risk with an end date by the person responsible, and written down.

## Why

Every dependency is code nobody here wrote but everybody is responsible for: updates,
vulnerabilities, licence duties. Most problems can be seen in two minutes beforehand; later they
cost a rework. An accepted risk without an end date is forgotten.

## Example

```text
build(deps): add an iCalendar library for the calendar export

The export needs recurring events, which the standard library does not cover. The library
is maintained, has no dependencies of its own and is MIT-licensed.
```
