+++
id = "SEC-1"
revision = 3
title = "Geheimnisse bleiben aus Repositorys und dem Kontext von KI-Agenten"
short = "Geheimnisse nur aus der Umgebung oder einem Secret Store; nie in Repositorys, Logs oder den Kontext von KI-Agenten."
+++

## Rule

Programme bekommen Geheimnisse wie Passwörter, Tokens und private Schlüssel nur aus der Umgebung
oder einem Secret Store; das dürfen verschlüsselte Dateien im Repository sein. Committe keine
Geheimnisse und keine Dateien, die welche enthalten, etwa `.env`-Dateien; committe nur Vorlagen mit
Platzhaltern, etwa eine `.env.example`. Schreib Geheimnisse nicht in Logs, Ausgaben,
Build-Ergebnisse oder Nachrichten.

KI-Agenten lesen und ändern Dateien mit echten Geheimnissen nie und nutzen Anmeldungen, etwa einen
SSH-Agenten oder den Login eines Kommandozeilenwerkzeugs, ohne Schlüssel oder Tokens zu lesen. Kann
ein Werkzeug das Lesen solcher Dateien sperren, nutze diese Sperre (DOC-4); sie gilt nur für dieses
Werkzeug, nicht für eine Shell oder einen anderen KI-Agenten.

Ist ein Geheimnis doch committet oder angezeigt worden, gilt es als offengelegt: Erst widerrufen
oder austauschen, dann aufräumen.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Was ein KI-Agent liest, kann in Ausgaben oder Zusammenfassungen wieder auftauchen und geht an
den Anbieter des Modells, wenn es nicht auf eigenen Rechnern der Organisation läuft. Eine technische
Sperre hält auch dann, wenn ein KI-Agent die geschriebene Regel in einem langen Lauf aus den Augen
verliert.

## Example

Die Website verschickt Mails über das Postfach des Vereins. Dessen Passwort steht im Passwortmanager
des Vereins und in den Einstellungen des Webservers; das Repository enthält nur eine `.env.example`
mit der Zeile `MAIL_PASSWORD=change-me`.
