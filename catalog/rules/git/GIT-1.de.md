+++
id = "GIT-1"
revision = 1
title = "Commit-Nachrichten folgen Conventional Commits"
short = "Commit-Nachrichten folgen Conventional Commits 1.0.0."
+++

## Rule

Schreib Commit-Nachrichten im Format von
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): ein Typ wie `feat`,
`fix`, `docs` oder `chore`, ein optionaler Bereich und eine kurze Zusammenfassung im Imperativ.
Kennzeichne inkompatible Änderungen mit `!` nach dem Typ oder mit einer Fußzeile
`BREAKING CHANGE:`.

## Why

Ein gemeinsames Format hält die Historie lesbar und lässt Werkzeuge Changelogs und Versionsnummern
daraus ableiten.

## Example

`fix(parser): accept an empty front matter block`
