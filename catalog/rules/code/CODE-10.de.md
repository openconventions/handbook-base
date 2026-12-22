+++
id = "CODE-10"
revision = 2
title = "Migrationen und gespeicherte Daten"
short = "Eine angewandte Migration wird nie geändert; bevor Daten umgebaut werden, ist der Weg zurück bekannt."
+++

## Rule

Ändere bei Software mit gespeicherten Daten nie eine Migration, die irgendwo angewandt wurde;
ergänze sie durch eine neue. Kläre vor einer Änderung, die Daten umbaut oder löscht, dass alte und
neue Programmversion damit zurechtkommen (erweitern, umstellen, später entfernen) und wie man
zurückkommt: Rückmigration, Sicherung oder Korrektur nach vorn. Unterlagen, die das Gesetz
unverändert aufzubewahren verlangt, etwa Rechnungen, verändert keine Migration, auch keine eines
Frameworks oder Redaktionssystems.

## Why

Eine nachträglich geänderte Migration läuft auf einem Rechner anders als auf einem anderen, und
niemand merkt es bis zum nächsten Update. Ein Revert des Codes nimmt keine Datenänderung zurück;
wer das vorher klärt, hat im Fehlerfall einen Weg zurück statt einer Suche.

## Example

Um die Spalte `name` in `full_name` umzubenennen, fügt ein Release `full_name` hinzu und schreibt
beide, das nächste liest nur noch `full_name`, und ein späteres entfernt `name`. Vor dem ersten
Schritt entsteht eine Sicherung.
