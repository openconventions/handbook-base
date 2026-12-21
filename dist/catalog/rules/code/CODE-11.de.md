+++
id = "CODE-11"
revision = 2
title = "Logs helfen und verraten nichts"
short = "Logs nennen Ereignis und Schwere, mit Bezugs-ID, wo Einträge zusammengehören; nie Geheimnisse oder Personendaten."
+++

## Rule

Lass jeden Logeintrag ein Ereignis oder einen Fehlercode und seine Schwere nennen und, wo Einträge
zusammengehören, eine ID, über die sie sich finden, etwa die Anfrage oder den Job. Logge IDs und
Hashes statt Inhalten, und nie Passwörter, Tokens, Einladungslinks, Inhalte von Nutzern oder
Personendaten im Klartext wie Namen und E-Mail-Adressen (siehe SEC-1 und SEC-2). Lege im Betrieb
des Dienstes fest, wie lange Logs bleiben und wer sie lesen darf.

## Why

Ein gutes Log beantwortet „was ist mit welchem Datensatz wann passiert“, ohne selbst zum Datenleck
zu werden. Logs landen in Diensten, Backups, Tickets und im Kontext von KI-Agenten, wo niemand mehr
an Datenschutz denkt.

## Example

```json
{"level": "warn", "event": "invite.expired", "request_id": "7f3c9a", "user_id": 4211}
```

Der Eintrag sagt, welche Einladung für welches Konto abgelaufen ist, aber nicht den Link oder die
Adresse, an die sie ging.
