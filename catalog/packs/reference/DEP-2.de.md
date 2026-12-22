+++
rule = "DEP-2"
+++

- Das Renovate-Preset des Kits folgt der Tabelle: `schedule:{{update_schedule}}` (wöchentlich heißt
  montags vor 4 Uhr in der Zeitzone des Presets),
  `"minimumReleaseAge": "{{min_release_days}} days"`, Routine-Updates gebündelt und von selbst
  gemergt.
- Ein Repository, das Live-Systeme steuert, schaltet das automatische Mergen für alles ab, mit einer
  Paketregel für `"*"`, die `"automerge": false` setzt. Braucht nur ein Update Handarbeit, etwa ein
  `vendorHash` oder `cargoHash` in `flake.nix`, tut es das nur für dieses eine und behält den
  CI-Lauf.
- Majors der Laufzeiten in `manual_runtimes`, etwa Node.js, schlägt das Preset nie vor, auch nicht
  nach einem Häkchen im Dependency Dashboard: Die Version in Dockerfiles, `engines` und
  `@types/node` wechselt von Hand zusammen mit der in der Flake (CODE-9).
- Mit `rebase_when = "conflicted"` ist ein Branch gegen den Hauptbranch seines letzten Pushes
  geprüft, nicht gegen den beim Merge; das ist hingenommen, um CI-Läufe zu sparen, weil der nächste
  Lauf des Prüftors einen Bruch zeigt.
- Eigene Releases der Organisation kommen vor allen anderen Pull-Requests, auch wenn die Höchstzahl
  offener erreicht ist.
- Der Skill `dependency-maintenance` des Kits beschreibt den Wartungslauf, in dem jemand abarbeitet,
  was Renovate nicht selbst mergt.
