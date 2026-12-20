+++
id = "DATA-1"
revision = 1
title = "Datensätze tragen Metadaten, Lizenz und eine Zitierangabe"
short = "Ein Datensatz trägt Metadaten, eine Beschreibung seiner Variablen, eine Lizenz und eine Zitierdatei."
+++

## Rule

Mach jeden Datensatz [FAIR](https://www.go-fair.org/fair-principles/), also auffindbar, zugänglich,
interoperabel und wiederverwendbar, indem du ihm gibst:

- Metadaten in einem gängigen Schema: Titel, Urheber, Beschreibung, Datum, Version, Schlagwörter,
  wie und wo die Daten erhoben wurden und welche Formate sie nutzen;
- eine Beschreibung jeder Datei und Variablen mit Typ, Einheit und erlaubten Werten;
- eine Lizenz für die Daten mit ihrem vollen Text;
- eine Zitierdatei, die sagt, wie man den Datensatz zitiert, und für eine veröffentlichte Version
  einen dauerhaften Identifikator, etwa eine DOI.

Speichere Daten in offenen, dokumentierten Formaten, etwa CSV oder Parquet statt einer
Tabellenkalkulationsdatei, wo die Daten es zulassen.

## Why

Daten, die niemand finden, verstehen oder rechtlich weiterverwenden kann, sind für alle außer ihren
Urhebern verloren, oft schon nach wenigen Jahren. Eine Spalte ohne Einheit oder eine Datei ohne
Lizenz hält einen sorgfältigen Leser auf; eine Zitierdatei macht die Nennung einfach und richtig.

## Example

In der Referenzumsetzung hat ein Datensatz ein `README.md` mit der Beschreibung, eine
`codebook.csv` mit einer Zeile je Variable, eine
[`CITATION.cff`](https://citation-file-format.github.io/) mit den Urhebern und der DOI des Releases
und `LICENSES/CC-BY-4.0.txt` mit der Lizenz der Daten. Das Archiv, das ihn veröffentlicht, liest
seine Metadaten aus der Zitierdatei.
