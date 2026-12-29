+++
id = "DEP-2"
revision = 2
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
| Lockfile-Wartung, die indirekte Abhängigkeiten erneuert | seltener, etwa monatlich; wöchentlich, wo Sicherheitskorrekturen nur so ankommen | von Hand |

- Ein neues Release wird erst vorgeschlagen, wenn es seit `{{min_release_days}}` Tagen öffentlich
  ist, außer bei Sicherheitskorrekturen. Stell das Mindestalter eines Paketmanagers auf denselben
  Wert.
- Die Korrektur einer Lücke, die kritisch ist oder schon ausgenutzt wird, in etwas, das aus dem
  Internet erreichbar ist, läuft innerhalb von drei Tagen in Produktion, jede andere
  Sicherheitskorrektur mit den nächsten Routine-Updates.
- Der Dienst kennt Sicherheitslücken nur in dem, was seine Datenbanken abdecken, meist die Pakete
  von Programmiersprachen. Für alles andere, was erreichbar ist, etwa das Image einer Anwendung oder
  das Betriebssystem, abonniert jemand die Sicherheitsmeldungen des Herstellers.
- Was Handarbeit braucht, etwa einen neuen Hash im Build, wird von Hand gemergt, ebenso jedes Update
  in einem Repository, das Live-Systeme steuert.
- Von Hand heißt geprüft wie jede Änderung, eine Major-Version nach einem Blick in ihre
  Release-Notes. Eine Major-Version anzufordern öffnet ihren PR; es gibt den Merge nicht frei.
- Eine Laufzeitumgebung, deren Version an mehreren Stellen steht, etwa in der Werkzeugumgebung, in
  Images und in Paketmanifesten, wechselt von Hand, in einem PR, der alle Stellen ändert.
- Einen Branch des Dienstes, auf dem jemand committet hat, übernimmst du von Hand per Squash, mit
  einer Nachricht, die die Änderung festhält (GIT-3).

## Why

Routine-Updates sind zahlreich und selten interessant; ist das ganze Prüftor grün, hat ein Mensch
nichts hinzuzufügen. Ein fester Takt hält die Pakete klein genug, um einen Fehler einer Änderung
zuzuordnen. Das Mindestalter senkt das Risiko, ein kompromittiertes Release zu übernehmen, weil
solche oft in ihren ersten Tagen auffallen. Eine veröffentlichte kritische Lücke wird oft innerhalb
von Tagen ausgenutzt, und eine Korrektur, die keine Datenbank meldet, sieht aus wie jedes andere
Update oder wie keines.

## Example

Am Montag hebt ein PR elf kleine Updates von `website`; das Prüftor ist grün, und der Dienst mergt
ihn. Die neue Major-Version des Frameworks wartet, bis jemand sie anfordert, ihre Release-Notes
liest und sie mergt.
