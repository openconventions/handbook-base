+++
rule = "DEP-2"
+++

- Majors der Laufzeiten in `manual_runtimes`, etwa Node.js, schlägt das Preset nie vor, auch nicht
  nach einem Häkchen im Dependency Dashboard: Die Version in Dockerfiles, `engines` und
  `@types/node` wechselt von Hand zusammen mit der in der Flake (CODE-9).
- Braucht ein Update Handarbeit, etwa ein `vendorHash` oder `cargoHash` in `flake.nix`, setzt das
  Repository dafür `"automerge": false` in seiner `renovate.json` und behält den CI-Lauf.
- Mit `rebase_when = "conflicted"` ist ein Branch gegen den Hauptbranch seines letzten Pushes
  geprüft, nicht gegen den beim Merge; das ist hingenommen, um CI-Läufe zu sparen, weil der nächste
  Lauf des Prüftors einen Bruch zeigt.
- Eigene Releases der Organisation kommen vor allen anderen Pull-Requests, auch wenn die Höchstzahl
  offener erreicht ist.
