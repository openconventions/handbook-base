+++
id = "SEC-2"
revision = 3
title = "Keine nicht öffentlichen Personendaten und kein Laufzeitzustand in Repositorys"
short = "Nicht öffentliche Personendaten, Laufzeitzustand, Sicherungen und Abzüge gehören in kein Repository und keine Historie."
+++

## Rule

Committe keine Personendaten, die nicht zur Veröffentlichung bestimmt sind, etwa Mitglieder- oder
Kundenlisten, Exporte, ausgefüllte Formulare oder Kontaktdaten aus Unterlagen, und keinen
Laufzeitzustand, keine Sicherungen und keine Datenbankabzüge. Schreib sie auch nicht in
Build-Ergebnisse, in Speicher, die andere Benutzer eines Rechners lesen können, oder in aufbewahrte
Logs. Nutze für Tests, Vorlagen und Beispiele erfundene Daten, mit reservierten Domains wie
`example.com`. Für Geheimnisse gilt SEC-1.

Erlaubt bleiben:

- was die Organisation auf einer Rechtsgrundlage veröffentlicht, etwa das Impressum, die Namen von
  Autoren und Rechteinhabern oder Fotos und Namen mit Einwilligung;
- Protokolle und andere Unterlagen, die die Organisation aufbewahren muss, in einem privaten
  Repository, das nur die Berechtigten lesen können, und mit nicht mehr Personendaten, als die
  Unterlage braucht. Listen, Anlagen mit persönlichen Angaben und alles, was eines Tages gelöscht
  werden muss, bleiben außerhalb, denn die Historie eines Repositorys vergisst nichts;
- pseudonymisierte Forschungsdaten; Rohdaten, die Menschen erkennbar machen, bleiben außerhalb.

## Why

Jeder Klon kopiert die ganze Historie, und eine gelöschte Datei bleibt in jeder vorher gemachten
Kopie. Build-Speicher sind oft für jeden Benutzer eines Rechners lesbar. Die Daten einer Person
lassen sich nicht zurückholen, wenn sie sich einmal verbreitet haben.

## Example

Die Vorlage für den Aufnahmeantrag ist mit `jane.doe@example.com` ausgefüllt; die echten Anträge
bleiben in der Mitgliederverwaltung des Vereins. Das Protokoll im privaten Repository des Vorstands
sagt, wer zum Kassenwart gewählt wurde; die Anwesenheitsliste mit Unterschriften bleibt in den Akten
des Vorstands.
