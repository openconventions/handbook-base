+++
id = "ENV-4"
revision = 3
title = "Vor dem Ausrollen den Weg zurück kennen"
short = "Vor dem Ausrollen den Weg zurück kennen und was ein Rollback nicht kann; wo Daten liegen, mit frischer Sicherung."
+++

## Rule

Bevor du eine Version ausrollst, weißt du, welche Version davor lief, wie du zu ihr zurückkommst und
ob die Daten das mitmachen. Eine neue Version eines Dienstes, der Daten speichert, beginnt mit einer
Sicherung unmittelbar davor, auch wenn sie keine Migration mitbringt.

Ein Rollback eines Pakets, eines Images oder einer Konfiguration nimmt keine Änderung der Daten
zurück; dafür gibt es die Sicherung. Beschreib Rollback, Wiederherstellung und wie lange Sicherungen
und Logs aufbewahrt werden, je Dienst dort, wo die Hosts beschrieben sind (ENV-2), oder, betreibt
ein Dienstleister sie, im Repository, das den Dienst ausliefert.

## Why

Im Fehlerfall ist keine Zeit, einen Weg zurück erst zu suchen. Die nächtliche Sicherung kann fast
einen Tag alt sein, und was Menschen seitdem eingetragen haben, ist ohne eine frische weg.

## Example

Vor dem Update der Buchungs-App auf `v2.0.0` notiert der Operator, dass `v1.9.3` läuft, sichert die
Datenbank, rollt aus und prüft die App. Scheitert das Update, bringen der Rollback auf `v1.9.3` und
die Wiederherstellung dieser Sicherung genau den Stand davor zurück.
