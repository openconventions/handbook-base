+++
id = "REL-2"
revision = 1
title = "Release-Notes sind der Abschnitt im Changelog"
short = "Die Release-Notes einer Version sind ihr Abschnitt im CHANGELOG.md, mit dem, was Verbraucher ändern müssen, zuerst."
+++

## Rule

Nimm die Release-Notes einer Version aus ihrem Abschnitt im `CHANGELOG.md`,
`## [X.Y.Z] - <Datum>`, statt sie eigens zu schreiben (siehe DOC-5). Sammle Änderungen unter
`## [Unreleased]`, während sie entstehen, und mach daraus beim Veröffentlichen den Abschnitt der
Version.

Beginne den Abschnitt mit ein, zwei Sätzen Zusammenfassung und nutze dann diese Kategorien in
dieser Reihenfolge, zuerst Migration und dann die von
[Keep a Changelog 1.1.0](https://keepachangelog.com/de/1.1.0/); leere entfallen:

| Kategorie | Englisch | Inhalt |
| --- | --- | --- |
| `### Migration` | `### Migration` | was Verbraucher oder Betreiber ändern müssen, jeweils mit dem Weg dorthin |
| `### Hinzugefügt` | `### Added` | neue Funktionen, Dateien, Exporte |
| `### Geändert` | `### Changed` | geändertes Verhalten oder Aussehen |
| `### Veraltet` | `### Deprecated` | was später entfällt, mit seinem Ersatz |
| `### Entfernt` | `### Removed` | was entfallen ist |
| `### Behoben` | `### Fixed` | Fehlerbehebungen |
| `### Sicherheit` | `### Security` | behobene Sicherheitslücken |

Jede Version, die etwas bricht, also eine Major-Version oder vor 1.0 eine brechende Minor-Version,
hat einen Abschnitt Migration. Änderungen ohne Wirkung für Verbraucher, etwa an Build oder Tests,
bleiben weg oder bekommen eine Zeile. Das Handbuch darf die Überschriften übersetzen, wie oben oder
englisch, und eine Ergänzung der Organisation darf eigene Namen festlegen; ein Werkzeug, das ein
Changelog prüft, liest nur `## [X.Y.Z]` und die Überschrift Migration, auch übersetzt oder nach
einem Emoji.

## Why

Eine Quelle für Änderungen heißt, dass die Notizen auf der Release-Seite und im Repository nie
auseinanderlaufen. Wer ein Update einspielt, findet das, was er ändern muss, jedes Mal an derselben
Stelle zuerst.

## Example

```markdown
## [2.0.0] - 2026-11-02

Die Anmeldung läuft über das gemeinsame Single Sign-on; das alte Passwortformular entfällt.

### Migration

- Setze `AUTH_ISSUER` vor dem Update; ohne den Wert startet die App nicht.

### Entfernt

- Das Passwortformular unter `/login/password`.
```
