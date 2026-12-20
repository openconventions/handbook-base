+++
id = "SEC-2"
revision = 2
title = "Keine nicht öffentlichen Personendaten und kein Laufzeitzustand in Repositorys"
short = "Nicht öffentliche Personendaten, Laufzeitzustand, Sicherungen und Abzüge gehören in kein Repository und keine Historie."
+++

## Rule

Committe keine Personendaten, die nicht zur Veröffentlichung bestimmt sind, etwa Mitglieder- oder
Kundenlisten, Exporte, ausgefüllte Formulare oder Kontaktdaten aus Unterlagen, und keinen
Laufzeitzustand, keine Sicherungen und keine Datenbankabzüge. Schreib sie auch nicht in
Build-Ergebnisse, in Speicher, die andere Benutzer eines Rechners lesen können, oder in
aufbewahrte Logs. Nutze für Tests, Seeds, Vorlagen und Beispiele erfundene oder erzeugte Daten,
mit reservierten Domains wie `example.com`. Für Geheimnisse gilt SEC-1.

Was die Organisation auf einer Rechtsgrundlage veröffentlicht, bleibt erlaubt: das Impressum, die
Namen von Autoren und Rechteinhabern, Danksagungen sowie Fotos und Namen mit Einwilligung (siehe
PUB-2). Ein Daten-Repository darf pseudonymisierte Daten enthalten, wie DATA-2 es beschreibt;
identifizierbare Rohdaten bleiben außerhalb.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Build-Speicher sind oft für jeden Benutzer eines Rechners lesbar. Die Daten einer Person
lassen sich nicht zurückholen, wenn sie sich einmal verbreitet haben.

## Example

Die Anwendung hält ihre Datenbank in `data/`, das in der `.gitignore` steht, und ihre Tests legen
eine frische aus erzeugten Fixtures an. Die Vorlage für den Aufnahmeantrag ist mit
`jane.doe@example.com` ausgefüllt; die echten Anträge bleiben in der Mitgliederverwaltung des
Vereins, während das Impressum der Website den Vorstand nennt, wie das Gesetz es verlangt. In der
Referenzumsetzung gibt der Build keinen Mitgliederexport in den Nix-Store, den jeder Benutzer des
Rechners lesen kann.
