+++
id = "CODE-1"
revision = 2
title = "Ein Prüftor"
short = "Ein Befehl, `{{check_command}}`, prüft alles, was grün sein muss; vor dem Merge läuft er voll auf dem Stand, der landet."
+++

## Rule

Gib dem Repository einen Befehl, `{{check_command}}`, der alles prüft, was grün sein muss, bevor
eine Arbeit als fertig gilt, und nenne ihn im README und in der `AGENTS.md`. Ein Repository, dessen
Prüftor anders heißt, etwa `npm run check`, setzt `check_command` in seiner Deklaration; das ist
keine Abweichung. Prüfungen, die laufende Dienste brauchen oder sehr lange dauern, etwa
End-to-End-Tests im Browser, dürfen außerhalb stehen, wenn die `AGENTS.md` sagt, wann sie laufen.

Eine Arbeit gilt erst als fertig, wenn das ganze Prüftor auf ihr grün ist, egal wer sie gemacht hat.
Teilprüfungen heißen anders und genügen während der Arbeit. Vor dem Merge läuft das ganze Prüftor
einmal auf dem Stand, der landet; ein unveränderter Stand braucht keinen zweiten Lauf.

Eine Prüfung, die nicht gelaufen ist, ist nicht bestanden. Schwäche eine Prüfung nie ab, überspring
oder umgeh sie nicht, um Grün zu bekommen; behebe die Ursache oder ändere die Prüfung bewusst, als
eigene Änderung.

## Why

Weder Mensch noch KI-Agent muss raten, was vor einem Merge laufen muss. Dass nur zählt, was wirklich
lief, verhindert das häufigste falsche „fertig“.

## Example

`{{check_command}}` prüft Formatierung, Lint, Typen, Tests und ob generierte Dateien aktuell sind.
Eine Teilprüfung heißt `typecheck` oder `test:e2e`, damit das Prüftor immer das Ganze meint.
