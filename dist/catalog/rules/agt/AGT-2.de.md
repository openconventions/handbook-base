+++
id = "AGT-2"
revision = 1
title = "Die AGENTS.md bleibt kurz"
short = "Die AGENTS.md enthält, was nur für das Repository gilt, in höchstens etwa {{agents_md_lines}} Zeilen."
+++

## Rule

Halte die `AGENTS.md` bei höchstens etwa {{agents_md_lines}} Zeilen. Schreib hinein, was nur für das
Repository gilt, und wiederhole das Handbuch nicht; Abläufe und seltene Einzelheiten kommen in
Skills, nach `.agents/` oder `docs/` und werden verlinkt.

Eine gute Reihenfolge ist: was das Repository ist, in zwei, drei Sätzen; Quellen der Wahrheit (was
wo steht und was bei Widerspruch gilt); Befehle; harte Regeln (was hier nie passieren darf); eine
Zeile, wo die Abweichungen stehen (AGT-3); Weiterführendes.

## Why

KI-Agenten laden die `AGENTS.md` und den Kern des Handbuchs in jeder Sitzung ganz. Jede Zeile kostet
bei jeder Aufgabe Aufmerksamkeit, ob sie passt oder nicht, und zusammen sollen beide deutlich unter
dem bleiben, was ein Modell noch zuverlässig befolgt.
