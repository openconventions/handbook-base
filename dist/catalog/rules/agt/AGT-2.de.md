+++
id = "AGT-2"
revision = 1
title = "Die AGENTS.md bleibt kurz"
short = "Die AGENTS.md enthält, was nur für das Repository gilt, in höchstens etwa {{agents_md_lines}} Zeilen."
+++

## Rule

Halte die `AGENTS.md` bei höchstens etwa {{agents_md_lines}} Zeilen. Schreib hinein, was nur für
das Repository gilt, und wiederhole das Handbuch nicht; Abläufe und seltene Einzelheiten kommen in
Skills, nach `.agents/` oder `docs/` und werden verlinkt. Diese Abschnitte sind eine gute
Reihenfolge:

| Abschnitt | Inhalt |
| --- | --- |
| Was dieses Repository ist | zwei, drei Sätze: Zweck, wichtigste Werkzeuge, Stand |
| Quellen der Wahrheit | was wo steht und was bei Widerspruch gilt |
| Befehle | das Prüftor und was täglich gebraucht wird |
| Harte Regeln | was in diesem Repository nie passieren darf |
| Abweichungen | eine Zeile, die sagt, wo sie stehen, wie AGT-3 es beschreibt |
| Weiterführend | Links nach `docs/` und `.agents/` |

## Why

KI-Agenten laden die `AGENTS.md` und den Kern des Handbuchs in jeder Sitzung ganz. Jede Zeile
kostet bei jeder Aufgabe Aufmerksamkeit, ob sie passt oder nicht, und zusammen sollen beide
deutlich unter dem bleiben, was ein Modell noch zuverlässig befolgt; Claude Code etwa empfiehlt für
seine Memory-Datei samt Importen unter 200 Zeilen.
