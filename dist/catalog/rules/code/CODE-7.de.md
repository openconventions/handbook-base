+++
id = "CODE-7"
revision = 1
title = "Einfach und explizit"
short = "Vorhandenes wird genutzt, Code bleibt klein und explizit, vorhandene Werkzeuge gehen vor; Kommentare sagen, warum."
+++

## Rule

Lies zuerst, was es schon gibt, und verwende es wieder. Schreib kleinen, expliziten Code statt
cleverer Abstraktion, und füge eine Abstraktion, einen Schalter oder eine Schicht erst beim zweiten
konkreten Anwendungsfall hinzu. Was die Plattform, das Framework oder ein vorhandenes Werkzeug
schon kann, kommt vor eigener Maschinerie, und neue Prüftore oder Frameworks kommen nur, wenn sie
nötig sind. Ein Schutz für Sicherheit, Datenintegrität oder Wiederherstellung bleibt, bis sein
Zweck verstanden ist und es einen sicheren Ersatz gibt.

Kommentare erklären das Warum, etwa Fachlogik, eine Einschränkung oder einen Verweis auf ein Issue
oder eine Entscheidung, nie das Was. Behebe eine Umgehung (Workaround) oder verfolge sie dort, wo
das Repository offene Arbeit führt; ein Kommentar, der sie erklärt oder rechtfertigt, ersetzt
beides nicht. KI-Agenten nehmen, was im Repository steht, als Vorbild; Muster, die sich nicht
ausbreiten sollen, gehören also nicht hinein.

## Why

Code wird viel öfter gelesen als geschrieben, von Menschen und von KI-Agenten. Was nicht da ist,
muss niemand verstehen, und jede eigene Maschinerie muss später jemand verstehen, aktualisieren und
reparieren, meist an einem schlechten Tag. KI-Agenten kopieren vorhandene Muster samt ihren
Umgehungen, und einen Kommentar „geht nicht anders“ liest der nächste als Erlaubnis, es genauso zu
machen.

## Example

`# The payment API rejects batches over 100 items (issue 42).` sagt, warum die Schleife die Liste
teilt; `# loop over the items` sagt nichts, was der Code nicht sagt.
