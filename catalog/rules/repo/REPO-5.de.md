+++
id = "REPO-5"
revision = 1
title = "Umzug eines Repositorys in eine andere Organisation"
short = "Beim Umzug in eine andere Organisation ziehen Handbuch, Zugänge, privates Material und Nennungen gleich mit."
+++

## Rule

Zieht ein Repository in die Organisation oder aus ihr in eine andere, erledige das in derselben
Runde wie die Übertragung selbst:

- Das Repository legt das Handbuch-Release der neuen Organisation fest und nutzt die gemeinsame
  Konfiguration dieses Release. Die `AGENTS.md` und ihre Abweichungen passen zum neuen Handbuch, und
  die Prüfungen sind grün.
- Die Dienste der neuen Organisation, etwa ihr Update-Dienst, bekommen Zugriff, die alten verlieren
  ihn. Ihre Einstellungen ändert, wer die Plattform verwaltet.
- Der lokale Klon und sein privates Material ziehen an die Orte, die das neue Handbuch dafür nennt
  (REPO-1, SEC-4).
- Beide Handbücher und die Nachbar-Repositorys nennen das Repository unter seiner neuen Organisation
  oder gar nicht mehr.
- Remotes, Konfiguration, Workflows und Links nutzen die neue Adresse; die Weiterleitung, die die
  Plattform für die alte anlegt, ist kein Dauerzustand.

## Why

Ein halber Umzug ist schlimmer als keiner: Das Repository folgt den Regeln der falschen
Organisation, seine Updates bleiben aus, und Menschen und KI-Agenten lesen Listen, die nicht mehr
stimmen. Eine Weiterleitung verdeckt, was noch auf die alte Adresse zeigt, und wer den alten Namen
später registriert, liefert seine eigenen Dateien an alles, was ihn noch nutzt.

## Example

Das Repository `app` zieht von Example Co zu dem Verein, der es nutzt. In einer Änderung legt es das
Handbuch-Release des Vereins fest; die Dienste des Vereins bekommen Zugriff, der Klon zieht in den
Arbeitsordner des Vereins, und beide Handbücher korrigieren ihre Nennung.
