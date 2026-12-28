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

Hosts dürfen sich in dem unterscheiden, was sie brauchen, etwa im Werkzeug für die Sicherungen oder
im Netzwerk; Aufbau und Namen bleiben.
