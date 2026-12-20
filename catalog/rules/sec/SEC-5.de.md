+++
id = "SEC-5"
revision = 1
title = "Neue Nutzungen von Personendaten werden vorher festgehalten"
short = "Bevor Personendaten neu erhoben, weitergegeben oder genutzt werden, stehen Zweck, Zugriff, Weg und Löschung fest."
+++

## Rule

Bevor du eine Änderung baust oder einrichtest, die neue Personendaten erhebt, sie an neue Empfänger
gibt, etwa einen weiteren Dienst oder Anbieter, oder sie für einen neuen Zweck nutzt, halte fest:
welche Daten, wofür, wer Zugriff hat, wohin sie fließen und wann sie gelöscht werden. Leg es dem
Operator oder dem vor, der für die Organisation entscheidet (WORK-2), und bewahre es in der
Datenschutzdokumentation auf, wo das Repository eine führt. IDs und Hashes gelten dabei nicht
automatisch als anonym.

## Why

Datenschutzerklärung, Auftragsverarbeitung und Löschfristen müssen zu dem passen, was wirklich
geschieht. Das geht nur, wenn eine Änderung am Datenfluss auffällt, bevor sie live ist, nicht erst
bei einer Anfrage oder Prüfung.

## Example

Der Verein will, dass das Anmeldeformular für das Sommerlager jede Anmeldung in seinen
Newsletter-Dienst überträgt. Bevor er es baut, schreibt der KI-Agent: „Name und Mailadresse der
Eltern; für Informationen zum Lager; der Vorstand und der Newsletter-Dienst; gelöscht einen Monat
nach dem Lager.“ Der Vorstand entscheidet, und die Notiz kommt zusammen mit der Änderung der
Datenschutzerklärung nach `docs/privacy.md`.
