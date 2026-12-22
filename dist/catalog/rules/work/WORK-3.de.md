+++
id = "WORK-3"
revision = 4
title = "Prüfen mit Augenmaß"
short = "Jeden Lauf prüfen; unabhängig, wo ein Fehler Daten, Zugänge, Geld oder Betrieb kostet, und immer bei Live-Systemen."
+++

## Rule

- Etwas gilt erst als fertig, wenn die Prüfungen des Repositorys grün sind.
- Am Ende jedes Laufs wird die Änderung durchgesehen, mit einem Review-Werkzeug oder durch Lesen.
- Änderungen an Sicherheit, Rechten, Geld, Personendaten oder gespeicherten Daten und ihren
  Migrationen, an Auslieferung, Sicherungen oder Wiederherstellung bekommen eine unabhängige Prüfung
  durch einen KI-Agenten oder Menschen, der sie nicht geschrieben hat, bevor sie übernommen werden.
  Das gilt auch für jede Änderung in einem Repository, das Live-Systeme steuert, etwa einer
  Host-Konfiguration. Anderswo deckt das Prüftor Routine-Updates ab, die ein Update-Dienst mergt.
- Verantwortlich für das, was übernommen wird, bleibt ein Mensch, auch wo ein KI-Agent es
  geschrieben oder geprüft hat: wer den Auftrag gab, wenn die Organisation niemand anderen nennt.
- Ein lokaler Build belegt weder das Verhalten in der Produktion noch die Wiederherstellung.
- Eine weitere Prüfrunde gibt es nur, wenn die vorige echte Fehler fand.
- Unteragenten nur für wirklich unabhängige Arbeit oder eine unabhängige Prüfung, nicht für jeden
  Schritt.

## Why

Wer eine Änderung geschrieben hat, übersieht ihre Lücken am leichtesten; deshalb kommt ein zweiter
Blick dorthin, wo ein Fehler teuer ist. Jede zusätzliche Runde ohne Fund kostet Zeit und
Aufmerksamkeit, die beim nächsten echten Problem fehlt.

## Example

Ein behobener Tippfehler auf der Website braucht die Prüfungen und einen Blick auf die Änderung.
Einen neuen Beitrag im Aufnahmeformular liest zusätzlich jemand, der ihn nicht eingetragen hat, denn
jedes Mitglied zahlt, was dort steht.
