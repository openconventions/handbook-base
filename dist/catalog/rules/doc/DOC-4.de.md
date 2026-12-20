+++
id = "DOC-4"
revision = 1
title = "Agent-Dateien sind knapp und schlicht"
short = "Agent-Dateien sind knapp und sachlich, ohne Hervorhebungen; was immer gelten muss, sichert eine technische Sperre."
+++

## Rule

Schreib Agent-Dateien, etwa die `AGENTS.md`, die Einstiegsdateien einzelner KI-Agenten und die
eigenen Dateien der Organisation unter `.agents/`, knapp und sachlich: schlichte Sätze, je eine
Aussage, keine Hervorhebungen wie „WICHTIG“, keine Wörter in Großbuchstaben und kein gehäufter
Fettdruck. Typografische Zeichen wie → · – ≥ „“ sind erlaubt; Emojis folgen DOC-3.

Was ausnahmslos gelten muss, sichert eine technische Sperre, etwa eine Deny-Regel in den
Einstellungen des KI-Agenten, ein Hook, eine Prüfung oder eine fehlende Berechtigung, statt eines
Satzes. Die Agent-Datei nennt die Sperre in einer Zeile, damit Menschen und KI-Agenten wissen, dass
es sie gibt.

## Why

Gehäufte Hervorhebungen machen ein Modell nicht folgsamer; sie lassen es Regeln zu weit anwenden
und den Ton in seine eigenen Texte übernehmen. Einen Satz kann man übersehen oder wegdiskutieren,
eine Sperre nicht.

## Example

Statt „WICHTIG: NIEMALS .env-Dateien lesen!!!“ verbieten die Einstellungen des KI-Agenten das Lesen
von `.env`-Dateien und Schlüsseln, und die `AGENTS.md` sagt: „Die Einstellungen sperren das Lesen
von `.env`-Dateien und Schlüsseln (SEC-1).“ In der Referenzumsetzung ist diese Sperre eine
Deny-Regel in `.claude/settings.json`.
