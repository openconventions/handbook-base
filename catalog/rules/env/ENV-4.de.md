+++
id = "ENV-4"
revision = 4
title = "Vor dem Ausrollen den Weg zurück kennen"
short = "Vor dem Ausrollen Weg zurück und frische Sicherung; eine Kopie ist dem Host entzogen, Wiederherstellen ist geprobt."
+++

## Rule

Bevor du eine Version ausrollst, weißt du, welche Version davor lief, wie du zu ihr zurückkommst und
ob die Daten das mitmachen. Eine neue Version eines Dienstes, der Daten speichert, beginnt mit einer
Sicherung unmittelbar davor, auch wenn sie keine Migration mitbringt.

Ein Rollback eines Pakets, eines Images oder einer Konfiguration nimmt keine Änderung der Daten
zurück; dafür gibt es die Sicherung. Beschreib Rollback, Wiederherstellung und wie lange Sicherungen
und Logs aufbewahrt werden, je Dienst dort, wo die Hosts beschrieben sind (ENV-2), oder, betreibt
ein Dienstleister sie, im Repository, das den Dienst ausliefert.

Eine Sicherung zählt nur, wenn sie den Host übersteht und sich wiederherstellen lässt:

- Eine Kopie liegt dort, wo der Host, von dem sie stammt, sie weder löschen noch überschreiben kann,
  etwa in einem Speicher, der nur neue Daten annimmt.
- Das Wiederherstellen wird mindestens einmal im Jahr geprobt, und das Datum wird festgehalten.
- Jemand wird benachrichtigt, wenn eine Sicherung ausbleibt, nicht nur, wenn eine einen Fehler
  meldet.

## Why

Im Fehlerfall ist keine Zeit, einen Weg zurück erst zu suchen. Die nächtliche Sicherung kann fast
einen Tag alt sein, und was Menschen seitdem eingetragen haben, ist ohne eine frische weg. Wer einen
Host übernimmt, oder ein Fehler darauf, kann auch die Sicherungen löschen, die er erreicht, und
eine, die nie jemand wiederhergestellt hat, ist womöglich keine.

## Example

Vor dem Update der Buchungs-App auf `v2.0.0` notiert der Operator, dass `v1.9.3` läuft, sichert die
Datenbank, rollt aus und prüft die App. Scheitert das Update, bringen der Rollback auf `v1.9.3` und
die Wiederherstellung dieser Sicherung genau den Stand davor zurück.
