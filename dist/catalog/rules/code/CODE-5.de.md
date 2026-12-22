+++
id = "CODE-5"
revision = 2
title = "Tests prüfen Verhalten"
short = "Tests prüfen Verhalten auf der günstigsten Ebene; sicherheitsrelevanter Code testet auch seine Fehlerpfade."
+++

## Rule

Teste Verhalten, nicht Implementierung, auf der günstigsten Ebene, die es beweist: Unit-Test vor
Integrationstest vor End-to-End-Test. Breite, etwa Rechte und Grenzfälle, gehört in Unit- und
Integrationstests; End-to-End-Tests decken die wenigen Hauptabläufe ab.

Sicherheitsrelevanter Code, etwa Anmeldung, Rechte, Parser, Uploads und alles, was einen Host
erreicht oder Geld bewegt, testet auch seine Fehlerpfade. Dass jemand nur seine eigenen Daten sieht,
wird mit mindestens zwei Mandanten, Kunden oder Nutzern getestet. Ein behobener Fehler bekommt einen
Test, der ihn zeigt. Schreib einen dauerhaften Test nur, wo er vor einem realistischen Rückfall
schützt: Ein Test, der nur Konfigurationswerte wiederholt, schützt nichts, und eine Abdeckungsquote
ist kein Ziel für sich.

## Why

Wenige Tests an den richtigen Stellen finden mehr als viele an den falschen, und jeder Test will
gepflegt werden. Die teuren Fehler bei Zugängen und Daten entstehen auf den Fehlerpfaden.

## Example

Die Rechteprüfung von `app` hat Unit-Tests für eine erlaubte, eine verweigerte und eine fehlende
Rolle. Ein End-to-End-Test meldet sich an und öffnet das Dashboard.
