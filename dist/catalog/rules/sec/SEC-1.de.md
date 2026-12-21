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
Platzhaltern, etwa eine `.env.example` oder eine je Stufe wie `.env.production.example`. Schreib
Geheimnisse nicht in Logs, Ausgaben, Build-Ergebnisse oder Nachrichten.

KI-Agenten lesen und ändern Dateien mit echten Geheimnissen nie und nutzen Anmeldungen, etwa einen
SSH-Agenten oder den Login eines Kommandozeilenwerkzeugs, ohne Schlüssel oder Tokens zu lesen. Wo
ein Werkzeug das Lesen solcher Dateien sperren kann, ist diese Sperre der empfohlene Schutz
(DOC-4); sie gilt nur für dieses Werkzeug, nicht für eine Shell oder einen anderen KI-Agenten.

Ist ein Geheimnis doch committet oder angezeigt worden, gilt es als offengelegt: Erst widerrufen
oder austauschen, dann aufräumen.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Was ein KI-Agent liest, geht an den Anbieter des Modells und kann in Ausgaben oder
Zusammenfassungen wieder auftauchen. Eine technische Sperre hält auch dann, wenn ein KI-Agent die
geschriebene Regel in einem langen Lauf aus den Augen verliert.

## Example

In der Referenzumsetzung verbietet `.claude/settings.json` Claude Code `Read` und `Edit` von
`**/.env`, `**/.env.*`, privaten Schlüsseln und Schlüsselspeichern (`**/*.pem`, `**/*.key`,
`**/id_ed25519*` …) und nimmt die Vorlagen aus (`!**/.env.example`, `!**/.env.*.example`,
`!**/.env.sample`, `!**/.env.template`), damit die Platzhalter lesbar bleiben. Die
Sperre gilt für die Dateiwerkzeuge von Claude Code, nicht für eine Shell oder andere Programme;
deshalb liegen die Geheimnisse nie im Klartext im Repository. `.gitignore` hält `.env`-Dateien aus
der Versionskontrolle heraus und lässt die Vorlagen durch, damit niemand eine aus Versehen
committet.
