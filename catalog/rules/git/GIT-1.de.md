+++
id = "GIT-1"
revision = 3
title = "Commit-Nachrichten folgen Conventional Commits"
short = "Commits und PR-Titel folgen Conventional Commits 1.0.0; der Text ist in `{{commit_language}}`."
+++

## Rule

Schreib Commit-Nachrichten im Format von
[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):
`<typ>(<bereich>): <zusammenfassung>`. Der Bereich ist optional. Typ und Bereich bleiben englisch,
weil Werkzeuge sie lesen; Zusammenfassung, Nachrichtentext und die Texte von Pull-Requests stehen in
`{{commit_language}}`, der Sprache der Commits nach DOC-1; das ist die Sprache der Prosa, wenn das
Handbuch `commit_language` nicht setzt. Die Zusammenfassung sagt knapp, was sich
ändert, ohne Punkt am Ende; auf Englisch steht sie im Imperativ und beginnt klein.

| Typ | Wofür |
| --- | --- |
| `feat` | neue Funktion |
| `fix` | Fehlerbehebung |
| `docs` | nur Dokumentation |
| `style` | Formatierung, ohne Verhaltensänderung |
| `refactor` | Umbau ohne Verhaltensänderung |
| `perf` | Geschwindigkeit |
| `test` | nur Tests |
| `build` | Build, Abhängigkeiten, Toolchain |
| `ci` | CI-Konfiguration |
| `chore` | Pflege, die zu keinem anderen Typ passt |
| `revert` | Rücknahme eines Commits |

Ein Repository darf eigene Typen ergänzen und nennt sie in der `AGENTS.md`. Kennzeichne eine
inkompatible Änderung mit `!` direkt vor dem Doppelpunkt und einer Fußzeile `BREAKING CHANGE:`,
die sagt, was Nutzer ändern müssen.

Ein PR-Titel hat dieselbe Form, weil er beim Squash des Pull-Requests zur Commit-Zeile wird
(GIT-3). Die Beschreibung sagt, warum und mit welchen Folgen; Prüfergebnisse, Checklisten und
offene Punkte gehören in einen Kommentar. Der Update-Dienst schreibt seine Commits und
Pull-Requests in derselben Form; seine Texte bleiben in seiner eigenen Sprache.

## Why

Ein gemeinsames Format hält die Historie lesbar, zeigt auf einen Blick, was eine Änderung ist, und
lässt Werkzeuge Changelogs und Versionsnummern daraus ableiten. Prosa in der Sprache der
Organisation schreibt und liest sich leichter; Typen auf Englisch halten die Werkzeuge am Laufen.

## Example

```text
fix(parser): accept an empty front matter block
feat(api)!: return events only in pages

BREAKING CHANGE: clients must follow the field `next` to get further events.
```

Ein Hook `commit-msg` kann die erste Zeile prüfen: ein bekannter Typ, ein optionaler Bereich, `!`
direkt vor dem Doppelpunkt, ein Leerzeichen danach und ein Text ohne Punkt am Ende. Imperativ und
Länge bleiben dem Review überlassen.
