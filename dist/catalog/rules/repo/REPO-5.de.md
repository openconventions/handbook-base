+++
id = "REPO-5"
revision = 1
title = "Umzug eines Repositorys in eine andere Organisation"
short = "Beim Umzug in eine andere Organisation ziehen Handbuch, Zugänge, privates Material und Nennungen gleich mit."
+++

## Rule

Zieht ein Repository in die Organisation oder aus ihr in eine andere, erledige in derselben Runde
wie die Übertragung selbst:

- Das Repository legt das Handbuch-Release der neuen Organisation fest und nutzt die gemeinsame
  Konfiguration dieses Release, etwa das Preset des Update-Dienstes, in derselben Version. Die
  `AGENTS.md` und ihre Abweichungen passen zum neuen Handbuch, und die Prüfungen sind grün.
- Der Update-Dienst der neuen Organisation bekommt Zugriff auf das Repository, der alte verliert
  ihn. Einstellungen der Plattform, etwa die Übertragung oder der Zugriff einer App, ändert der
  Operator oder jemand auf seine Anweisung.
- Der lokale Klon und sein privates Material ziehen an die Orte, die das Handbuch der neuen
  Organisation dafür nennt (REPO-1, SEC-4).
- Listen, Beispiele und Verweise in beiden Handbüchern und in den Nachbar-Repositorys nennen das
  Repository unter seiner neuen Organisation oder gar nicht mehr; was im Handbuch der anderen
  Organisation steht, wird in deren Repository geändert (DOC-9).
- Remotes, Konfiguration, Workflows und Links nutzen die neue Adresse; eine Weiterleitung, die die
  Plattform für die alte Adresse anlegt, ist kein Dauerzustand.

## Why

Ein halber Umzug ist schlimmer als keiner: Das Repository folgt den Regeln der falschen
Organisation, seine Updates bleiben aus, und Menschen und KI-Agenten lesen Listen, die nicht mehr
stimmen. Eine Weiterleitung verdeckt, bis sie endet, was noch auf die alte Adresse zeigt, und wer
den alten Namen registriert, etwa nachdem sich eine Organisation umbenannt hat, liefert seine
eigenen Dateien an jede Quelle, die ihn noch nutzt, etwa ein vendortes Release in `vendir.yml`.

## Example

Das Repository `app` zieht von Example Co zu dem Verein, der es nutzt. In einem Pull-Request legt
es das Handbuch-Release des Vereins fest; der Update-Dienst des Vereins bekommt Zugriff, der Klon
zieht in den Arbeitsordner des Vereins, und beide Handbücher streichen oder korrigieren ihre
Nennung.
