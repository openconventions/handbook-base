+++
id = "WORK-1"
revision = 2
title = "Kleine Schritte mit kurzem Plan"
short = "Alles über eine kleine Korrektur hinaus beginnt mit einem kurzen Plan, den der Operator bestätigt; ein Thema je Lauf."
+++

## Rule

Schreib vor allem, was größer als eine kleine Korrektur ist, einen kurzen Plan in wenigen Zeilen:
Ziel, betroffene Stellen, Schritte und Grenzfälle. Fang an, sobald der Operator ihn bestätigt hat.
Gib jedem Lauf ein Thema und beende ihn in einem lauffähigen Zustand, mit grünen Prüfungen.
Schneide ein großes Vorhaben in Schritte, die man nacheinander ansieht.

Ein Repository mit eigenem Planungsablauf, etwa einer Spezifikation für jedes größere Feature, nutzt
diesen statt eines Plans im Chat. Sonst leg den Plan nicht als eigenes Dokument ab. Was bleibt,
steht danach in der Arbeit selbst, in ihrer Dokumentation und in den Commit-Nachrichten.

## Why

Ein kurzer Plan kostet eine Minute und erspart den Umbau, wenn ein Missverständnis erst am Ende
auffällt. Kleine Lieferungen lassen sich ansehen, große nur noch durchwinken.

## Example

Soll der KI-Agent die Seite des Sommerlagers um eine Online-Anmeldung ergänzen, schreibt er zuerst:
„Ziel: ein Formular auf `camp.md`, das Anmeldungen an die Adresse des Vorstands schickt. Stellen:
die Seite, die Verarbeitung des Formulars, der Datenschutzhinweis. Schritte: Formular,
Verarbeitung, Hinweis, Test. Grenzfall: ein volles Lager.“ Der Operator antwortet „ja, vorerst ohne
Warteliste“, und erst dann beginnt die Arbeit.
