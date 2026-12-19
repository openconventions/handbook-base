+++
id = "GIT-1"
pack = "software"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Commit messages follow Conventional Commits"
short = "Commit messages follow Conventional Commits 1.0.0."
+++

## Rule

Write commit messages in the format of
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): a type such as
`feat`, `fix`, `docs` or `chore`, an optional scope, and a short summary in the imperative. Mark
breaking changes with `!` after the type or with a `BREAKING CHANGE:` footer.

## Why

A shared format keeps the history readable and lets tools derive changelogs and version numbers
from it.

## Example

`fix(parser): accept an empty front matter block`
