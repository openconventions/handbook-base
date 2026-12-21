+++
id = "DEP-2"
revision = 1
title = "Routine-Updates mergen sich selbst, gewichtige von Hand"
short = "Routine-Updates nach `update_schedule = {{update_schedule}}` mergen sich, wenn grün; Majors, eigene Releases von Hand."
+++

## Rule

| Update | Vorgeschlagen | Gemergt |
| --- | --- | --- |
| Minor, Patch, Digest und Pin fremder Abhängigkeiten | im Takt `{{update_schedule}}`, gesammelt in einem PR je Repository | vom Update-Dienst, sobald das ganze Prüftor grün ist (CI-3) |
| Major-Versionen fremder Abhängigkeiten | je ein PR, erst wenn jemand ihn anfordert | von Hand |
| Sicherheitskorrekturen | sofort, je ein PR | wie ihre Art von Update |
| Releases eigener geteilter Bausteine der Organisation (CODE-8) | sofort | von Hand |
| Lockfile-Wartung, die indirekte Abhängigkeiten erneuert | seltener als Routine-Updates, etwa monatlich | von Hand |

- Ein neues Release wird erst vorgeschlagen, wenn es seit `{{min_release_days}}` Tagen öffentlich
  ist, außer bei Sicherheitskorrekturen. Hat ein Paketmanager ein eigenes Mindestalter, stell es
  auf denselben Wert.
- Automatisch gemergt wird nur, wo der Dienst jede abgeleitete Datei selbst erneuert. Ein Update,
  das Handarbeit braucht, etwa einen neuen Hash im Build, wird von Hand gemergt, ebenso jedes
  Update in einem Repository, das Live-Systeme steuert.
- Von Hand heißt geprüft wie jede Änderung: das Prüftor, bei Bedarf ein Blick auf den Bildschirm
  und bei einer Major-Version vorher ihre Release-Notes. Eine Major-Version anzufordern öffnet
  ihren PR; es gibt den Merge nicht frei.
- Eine Laufzeitumgebung, deren Version an mehreren Stellen steht, etwa in der Werkzeugumgebung, in
  Images und in Paketmanifesten, wechselt von Hand, in einem PR, der alle Stellen ändert und prüft.
- Hat jemand auf einem Branch des Dienstes committet, wird er von Hand übernommen und per Squash
  gemergt, mit einer Nachricht, die die Änderung festhält (GIT-3).

## Why

Routine-Updates sind zahlreich und selten interessant; ist das ganze Prüftor grün, hat ein Mensch
nichts hinzuzufügen. Was Arbeit oder Urteil braucht, bleibt eine bewusste Entscheidung. Ein fester
Takt hält die Pakete klein genug, um einen Fehler einer Änderung zuzuordnen. Das Mindestalter
senkt das Risiko, ein kompromittiertes Release zu übernehmen, weil solche oft in ihren ersten
Tagen auffallen; eine Garantie ist es nicht, und die indirekten Abhängigkeiten einer
Lockfile-Wartung erfasst es nicht immer.

## Example

In der Referenzumsetzung erweitert das Renovate-Preset der Handbuch-Release
`schedule:{{update_schedule}}` (wöchentlich: montags vor 4 Uhr in der Zeitzone des Presets), setzt
`"minimumReleaseAge": "{{min_release_days}} days"`, bündelt Minor- und Patch-Updates und mergt sie
automatisch. `infra` schaltet den Automerge für alles ab:

```json
{ "packageRules": [{ "matchPackageNames": ["*"], "automerge": false }] }
```
