+++
id = "WORK-3"
revision = 2
title = "Prüfen mit Augenmaß"
short = "Das Ergebnis jedes Laufs wird geprüft, unabhängig, wo ein Fehler Daten, Zugänge oder den Betrieb kostet."
+++

## Rule

- Etwas gilt erst als fertig, wenn die Prüfungen des Repositorys grün sind (siehe CODE-1).
- Am Ende jedes Laufs wird die Änderung durchgesehen, mit einem Review-Werkzeug oder durch Lesen.
- Änderungen an Sicherheit, Rechten, Personendaten oder gespeicherten Daten und ihren Migrationen,
  an Auslieferung, Sicherungen oder Wiederherstellung bekommen eine unabhängige Prüfung durch einen
  KI-Agenten oder Menschen, der sie nicht geschrieben hat, bevor sie übernommen werden.
  Routine-Updates, die der Update-Dienst mergt, deckt das Prüftor ab. Ein lokaler Build belegt weder
  das Verhalten in der Produktion noch die Wiederherstellung.
- Eine weitere Prüfrunde gibt es nur, wenn die vorige echte Fehler fand.
- Unteragenten nur für wirklich unabhängige Arbeit oder eine unabhängige Prüfung, nicht für jeden
  Schritt.

## Why

Gründlichkeit zeigt sich darin, die richtigen Stellen zu prüfen, nicht alle mehrfach. Wer eine
Änderung geschrieben hat, übersieht ihre Lücken am leichtesten; deshalb kommt ein zweiter Blick
dorthin, wo ein Fehler Daten, Zugänge oder den Betrieb kostet. Jede zusätzliche Runde ohne Fund
kostet Zeit und Aufmerksamkeit, die beim nächsten echten Problem fehlt.

## Example

Ein behobener Tippfehler auf der Website braucht die Prüfungen und einen Blick auf den Diff. Eine
Änderung daran, wie die Mitgliederdatenbank Adressen speichert, prüft zusätzlich ein zweiter
KI-Agent, der sie nicht geschrieben hat, und die Übergabe sagt, dass die Migration nur mit
erzeugten Daten getestet wurde.
