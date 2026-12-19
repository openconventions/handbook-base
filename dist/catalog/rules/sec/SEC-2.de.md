+++
id = "SEC-2"
revision = 1
title = "Keine Geheimnisse und keine echten Personendaten in Repos"
short = "Geheimnisse und echte Personendaten kommen nie in ein Repo, seine Historie oder seine Build-Ergebnisse."
+++

## Rule

Committe keine Geheimnisse wie Passwörter, Tokens oder private Schlüssel und keine echten
Personendaten, und schreib sie nicht in Build-Ergebnisse oder aufbewahrte Logs. Verweise auf
Geheimnisse über die Umgebung oder einen Secret Store und nutze für Tests und Beispiele erfundene
oder erzeugte Daten.

Ein Repo, das für echte Daten gedacht ist, etwa einen Forschungsdatensatz, hält Geheimnisse
heraus wie jedes andere; für die Daten selbst gelten stattdessen die eigenen Regeln der
Organisation für dieses Repo.

Ist doch ein Geheimnis im Repo gelandet, gilt es als geleakt: Erst widerrufen oder austauschen,
dann aufräumen.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Ein geleaktes Geheimnis oder die Daten einer Person lassen sich nicht zurückholen.

## Example

Die Anwendung liest `DATABASE_URL` aus der Umgebung; das Repo liefert `.env.example` mit
Platzhaltern aus, und die Testdaten nutzen `jane.doe@example.com`.
