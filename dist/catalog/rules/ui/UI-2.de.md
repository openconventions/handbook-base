+++
id = "UI-2"
revision = 1
title = "Texte der Oberfläche stehen in Textkatalogen"
short = "Sichtbare und vorgelesene Texte stehen in Textkatalogen; Fehler haben stabile Codes, getrennt vom Wortlaut."
+++

## Rule

Halte die Texte einer Oberfläche, die Menschen sehen oder hören, etwa Beschriftungen, Hinweise,
zugängliche Namen und Fehlermeldungen, in ihrem Textkatalog, einem je Sprache, nie verstreut im
Code. Gib jedem Fehler einen stabilen Code und nimm den Wortlaut für Menschen aus dem Katalog.
Sprache und Ton folgen DOC-1 und, wo es eine gibt, der Sprache der Marke.

## Why

Ein Ort für Texte heißt ein Ort für Ton, Rechtschreibung und Änderungen, und für jede Sprache, die
die Oberfläche anbietet. Ein Code statt des Wortlauts hält einen Fehler in Logs, Tests und
Support-Anfragen auffindbar, ohne dass eine Umformulierung ihn bricht.

## Example

Der Code meldet `upload.too-large`; der Katalog `texts/de.json` ordnet ihm „Die Datei ist größer
als 10 MB. Wähl eine kleinere.“ zu und `texts/en.json` den englischen Text. Der Test prüft den Code,
also bricht nichts, wenn jemand den Satz verbessert.
