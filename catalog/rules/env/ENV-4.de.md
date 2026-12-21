+++
id = "ENV-4"
revision = 2
title = "Vor dem Ausrollen den Weg zurück kennen"
short = "Vor dem Ausrollen den Weg zurück kennen und was ein Rollback nicht kann; eine Migration beginnt mit frischer Sicherung."
+++

## Rule

Bevor du eine Version ausrollst, weißt du, welche Version davor lief, wie du zu ihr zurückkommst und
ob die Daten das mitmachen (siehe CODE-10). Ein Ausrollen, das gespeicherte Daten migriert oder
umbaut, beginnt mit einer Sicherung dieser Daten unmittelbar davor.

Ein Rollback eines Pakets, eines Images oder einer Konfiguration nimmt keine Änderung der Daten
zurück; dafür gibt es die Sicherung. Beschreib den Ablauf, etwa Rollback, Wiederherstellung und wie
lange Logs aufbewahrt werden, je Dienst dort, wo die Hosts beschrieben sind (siehe ENV-2): im
Repository, dem sie gehören, oder, betreibt ein Dienstleister sie, im Repository, das den Dienst
ausliefert; was
nur eine Anwendung betrifft, etwa ihre Migrationen, steht in der Betriebsdokumentation dieser
Anwendung.

## Why

Im Fehlerfall ist keine Zeit, einen Weg zurück erst zu suchen. Wer vorher weiß, was ein Rollback
nicht kann, verlässt sich nicht auf ihn, wo er nicht hilft. Die nächtliche Sicherung kann fast einen
Tag alt sein, und was Menschen seitdem eingetragen haben, ist ohne frische Sicherung weg, wenn eine
Migration scheitert.

## Example

Vor dem Update der Buchungs-App auf `v2.0.0`, das ihre Datenbank migriert, notiert der Operator,
dass `v1.9.3` läuft, sichert die Datenbank, rollt aus und prüft die App. Scheitert die Migration,
bringen der Rollback auf `v1.9.3` und die Wiederherstellung dieser Sicherung genau den Stand vor dem
Update zurück.
