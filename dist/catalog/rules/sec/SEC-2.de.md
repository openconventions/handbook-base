+++
id = "SEC-2"
revision = 1
title = "Keine Geheimnisse und keine echten Personendaten in Repositorys"
short = "Geheimnisse und echte Personendaten kommen nie in ein Repository, seine Historie oder seine Build-Ergebnisse."
+++

## Rule

Committe keine Geheimnisse wie Passwörter, Tokens oder private Schlüssel und keine echten
Personendaten wie Mitglieder- oder Kundenlisten, Kontaktdaten oder Fotos von Menschen, und schreib
sie nicht in Build-Ergebnisse oder aufbewahrte Logs. Verweise auf Geheimnisse über die Umgebung
oder einen Secret Store und nutze für Tests, Vorlagen und Beispiele erfundene oder erzeugte Daten.

Ein Repository, das für echte Daten gedacht ist, etwa einen Forschungsdatensatz, hält Geheimnisse
heraus wie jedes andere; für die Daten selbst gelten stattdessen die eigenen Regeln der
Organisation für dieses Repository.

Ist doch ein Geheimnis im Repository gelandet, gilt es als offengelegt: Erst widerrufen oder
austauschen, dann aufräumen.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Ein offengelegtes Geheimnis oder die Daten einer Person lassen sich nicht zurückholen.

## Example

Die Anwendung liest `DATABASE_URL` aus der Umgebung, und das Repository liefert `.env.example` mit
Platzhaltern aus. Die Vorlage für den Aufnahmeantrag ist mit `jane.doe@example.com` ausgefüllt;
die echten Anträge bleiben in der Mitgliederverwaltung des Vereins.
