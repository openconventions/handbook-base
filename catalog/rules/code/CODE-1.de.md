+++
id = "CODE-1"
revision = 2
title = "Ein Prüftor"
short = "Ein Befehl, `{{check_command}}`, prüft alles, was grün sein muss; vor dem Merge läuft er voll auf dem Stand, der landet."
+++

## Rule

Gib dem Repository einen Befehl, `{{check_command}}`, der alles prüft, was grün sein muss, bevor
eine Arbeit als fertig gilt, und nenne ihn im README und in der `AGENTS.md`. Ein Repository, dessen
Prüftor anders heißt, etwa `npm run check` oder `nix flake check`, setzt `check_command` in seiner
Deklaration; der Name beschreibt das Repository und ist keine Abweichung. Prüfungen, die
laufende Dienste brauchen oder sehr lange dauern, etwa Tests in virtuellen Maschinen oder
End-to-End-Tests im Browser, dürfen außerhalb stehen, wenn die `AGENTS.md` sagt, wann sie laufen.

Eine Arbeit gilt erst als fertig, wenn das ganze Prüftor auf ihr grün ist, egal wer sie gemacht hat.
Teilprüfungen heißen anders und genügen während der Arbeit. Vor dem Merge läuft das ganze Prüftor
einmal auf dem Stand, der landet; ein schon geprüfter, seither unveränderter Stand braucht keinen
zweiten Lauf. Für Merges des Update-Dienstes siehe CI-3.

Eine Prüfung, die nicht gelaufen ist, ist nicht bestanden. Schwäche eine Prüfung nie ab, überspring
oder umgeh sie nicht, um Grün zu bekommen; behebe die Ursache oder ändere die Prüfung bewusst, als
eigene Änderung.

## Why

Ein Name für dieselbe Sache in jedem Repository: Weder Mensch noch KI-Agent muss raten, was vor
einem Merge laufen muss. Teilprüfungen halten die Arbeit schnell, und das ganze Prüftor am Ende
hält den Hauptbranch grün. Dass nur zählt, was wirklich lief, verhindert das häufigste falsche
„fertig“.

## Example

`{{check_command}}` prüft Formatierung, Lint, Typen, Tests und ob generierte Dateien aktuell sind
(CODE-6). Teilprüfungen wie `typecheck` oder `test:e2e` heißen anders, damit das Prüftor immer das
Ganze meint. Die Tests in virtuellen Maschinen von `infra` stehen außerhalb, und dessen
`AGENTS.md` sagt „vor jeder Änderung an einem Host-Modul“.
