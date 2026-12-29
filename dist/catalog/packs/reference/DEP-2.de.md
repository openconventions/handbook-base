+++
rule = "DEP-2"
+++

- Das Renovate-Preset des Kits folgt der Tabelle: `schedule:{{update_schedule}}` (wöchentlich heißt
  montags vor 4 Uhr in der Zeitzone des Presets),
  `"minimumReleaseAge": "{{min_release_days}} days"` für jede Quelle, Routine-Updates gebündelt und
  von selbst gemergt.
- Was Renovate nicht datieren kann, kommt in einem eigenen Pull-Request, „updates without a release
  date“, und wird von Hand gemergt: Images außerhalb von Docker Hub, Tags ohne Version wie
  `latest`, Commits und eine Action, deren Tag jetzt woanders hinzeigt. Eine Action, die mit ihrer
  vollen Version gepinnt ist, etwa `# v4.2.1`, bekommt datierte Updates, eine mit `# v4` nur solche
  verschobenen Tags und Majors. Ein Tag auf Docker Hub, der öfter neu gepusht wird, als die
  Wartezeit dauert, bekommt kein Update seines Digests, weil jeder Push die Zeit neu beginnen lässt.
- Renovate öffnet Sicherheits-Pull-Requests für die Pakete von Programmiersprachen, nicht für
  Container-Images und nicht für nixpkgs. Ein korrigiertes Image ist für es ein Routine-Update und
  wartet wie eines. Für ein bewegliches Tag ohne Digest, etwa `postgres:18`, schlägt es keine
  Korrektur vor: Der Host behält das einmal geholte Image samt jeder seither gefundenen Lücke, und
  nichts zeigt es an.
- Drei Mittel helfen, einzeln oder zusammen; keines ist Pflicht. Die volle Version, etwa
  `app:4.2.1`, bringt die Releases der Anwendung, aber keinen Neubau derselben Version auf
  korrigierter Basis. Ein Digest hinter dem Tag, etwa `postgres:18@sha256:…`, bringt auch Neubauten,
  außer das Tag wird öfter neu gepusht, als die Wartezeit dauert. Eine feste Routine
  (`{{update_schedule}}`) holt die Images, vergleicht sie mit denen der laufenden Container und
  ersetzt, was älter ist. Eine dringende Korrektur wartet auf keines davon: Die Meldung des
  Herstellers stößt das Update an.
- Ein Flake-Input, der einem Branch folgt, etwa nixpkgs, wechselt nur mit der Lockfile-Wartung. Sie
  läuft monatlich, mit der `renovate.json` des Kits für die Art `infra` wöchentlich.
- Ein Repository, das Live-Systeme steuert, schaltet das automatische Mergen für alles ab, mit einer
  Paketregel für `"*"`, die `"automerge": false` setzt. Die `renovate.json` des Kits enthält sie für
  die Art `infra`; ein Repository anderer Art, das eines steuert, ergänzt sie. Braucht nur ein
  Update Handarbeit, etwa ein `vendorHash` oder `cargoHash` in `flake.nix`, tut es das nur für
  dieses eine und behält den CI-Lauf.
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
