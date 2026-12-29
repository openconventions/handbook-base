+++
rule = "ENV-2"
+++

Ein Repository `infra`, das NixOS-Hosts mit ihren Compose-Projekten beschreibt, hat diesen Aufbau;
wer eines kennt, findet sich im nächsten zurecht:

| Ort | Inhalt |
| --- | --- |
| `hosts/<host>/` | ein Modul je Thema, etwa `hardware.nix`, `disko.nix`, `networking.nix`, `sops.nix`; `default.nix` bindet sie ein |
| `modules/` | NixOS-Module, die mehrere Hosts oder Stacks nutzen |
| `stacks/<projekt>/` | ein Compose-Projekt: `compose.yml`, seine Vorlagen, sein NixOS-Teil und die Hinweise zu Update und Wiederherstellung |
| `deploy` | der eine Weg auf einen Host; es nimmt den Host aus der Flake und liefert nur Committetes aus |
| `{{check_command}}`, `tests/` | das Prüftor und die Tests in virtuellen Maschinen, die auf Wunsch laufen |
| `docs/` | Architektur, Betriebsmodell, Deployment, Sicherheit, Wiederherstellung und Benennung |

- Ein Container heißt `<projekt>_<funktion>`. Die Funktion ist der Schlüssel seines Compose-Service
  und sagt, was der Container tut, nicht welche Software darin läuft: `server`, `web`, `worker`, `db`,
  `cache`, `proxy`. Ein Wechsel der Software ändert dann das Image und keinen Namen.
- Dauerhafte Daten liegen in `/docker/<projekt>/<software>/`, benannt nach der Software, deren Format
  sie haben; so liegen bei einem Wechsel alte und neue Daten nebeneinander.
- `docs/naming.md` führt die verwendeten Wörter, und das Prüftor vergleicht die Compose-Dateien
  damit.
- Kein Login-Konto eines Menschen hat die numerische Benutzer-ID eines Benutzers in einem Container.
  Es könnte ohne `sudo` dessen eingebundene Daten lesen und, bei gleicher Gruppen-ID, in
  `/proc/<pid>/environ` dessen Geheimnisse.
- Ein Socket oder Port, der Befehle ohne Anmeldung annimmt, etwa FastCGI oder eine Admin-API, ist
  nur im eigenen Projekt erreichbar, nie über ein Netzwerk, das sich mehrere Projekte teilen.

`docs/security.md` sagt in wenigen Schritten, was in drei Fällen zu tun ist:

- Ein Host ist kompromittiert: vom Netz nehmen, aus dem Repository neu aufbauen, eine Sicherung von
  vor dem Einbruch einspielen und jedes Geheimnis ersetzen, das er lesen konnte.
- Der Schlüssel eines Operators ist kompromittiert: zuerst seinen Zugang zu den Hosts und zur
  Git-Plattform schließen. Dann ihn aus den Empfängern entfernen und den verschlüsselten Dateien
  einen neuen Datenschlüssel und jedem Geheimnis darin einen neuen Wert geben. Den Empfänger nur zu
  entfernen widerruft nichts: Der alte Schlüssel öffnet die früheren Commits weiter, und der
  Datenschlüssel darin die späteren.
- Ein Operator geht: seine Konten auf den Hosts, bei Dienstleistern und auf der Git-Plattform am
  selben Tag schließen und seinen Schlüssel und die Geheimnisse, die er kannte, wie kompromittierte
  behandeln.

Hosts dürfen sich in dem unterscheiden, was sie brauchen, etwa im Werkzeug für die Sicherungen oder
im Netzwerk; Aufbau und Namen bleiben.
