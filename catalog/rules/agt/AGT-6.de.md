+++
id = "AGT-6"
revision = 1
title = "Eine Übergabe sagt, was geprüft wurde und was nicht"
short = "Eine Übergabe nennt die Änderungen, die Prüfungen mit Ergebnis, was nicht geprüft wurde, Risiken und offene Fragen."
+++

## Rule

Berichte am Ende einer Aufgabe:

- was sich geändert hat;
- welche Prüfungen mit welchem Ergebnis auf welchem Stand liefen;
- was nicht geprüft wurde;
- offene Risiken und Annahmen, die niemand bestätigt hat;
- offene Fragen;
- den Zustand, den du hinterlässt, etwa Arbeitsverzeichnis, Branches und laufende Dienste.

## Why

Planen und Umsetzen geschehen oft in getrennten Sitzungen oder durch verschiedene Menschen. Mit
einer vollständigen Übergabe entscheidet der Operator in einer Minute, ob er übernimmt, nachfragt
oder nachprüft. Was nicht geprüft wurde, muss gesagt werden, sonst gilt es als geprüft.

## Example

„Datumsformat der Terminliste geändert. `scripts/check` ist grün auf Commit `3f2a91c`. Nicht
geprüft: das gedruckte Programm, für das es keinen Test gibt. Annahme: Jeder Termin hat eine
Anfangszeit. Offen: Sollen vergangene Termine auf der Seite bleiben? Die Arbeit ist auf
`fix/date-format` committet, nicht gepusht.“
