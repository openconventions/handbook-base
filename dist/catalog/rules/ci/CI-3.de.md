+++
id = "CI-3"
revision = 2
title = "Der Update-Dienst mergt nur nach dem ganzen Prüftor"
short = "Updates mergen nur von selbst, wenn `{{check_command}}` als ein bedingungsloser Schritt grün lief, ohne Secrets."
+++

## Rule

Lass den Update-Dienst nur mergen, nachdem das ganze Prüftor auf seinem Branch grün gelaufen ist.
Jeder Workflow, der für die Branches des Dienstes läuft, führt das Prüftor selbst aus, als einen
Schritt, dessen Befehl genau `{{check_command}}` ist, auf Wunsch mit dem Betreten der festgelegten
Umgebung davor (CODE-9):

- Einrichtung, etwa Abhängigkeiten installieren oder Variablen setzen, steht in eigenen Schritten
  davor.
- Weder Job noch Schritt haben eine Bedingung, lassen einen Fehler durch oder nutzen eine eigene
  Shell, und der Workflow hat keinen Filter auf geänderte Pfade.
- Der Workflow bekommt keine Secrets und keine Schreibrechte; nur Jobs, die nur für Versions-Tags
  laufen, dürfen sie haben (CI-2).

## Why

Auf den Branches des Dienstes läuft Code, den niemand in der Organisation geschrieben hat; ein Lauf
dort darf also nichts enthalten, was sich zu stehlen lohnt. Der Dienst kann nicht unterscheiden, ob
ein grüner Check alles geprüft hat, und wertet einen übersprungenen als grün; nur ein
bedingungsloser Schritt mit dem ganzen Prüftor macht aus grün auch geprüft.

## Example

Der Workflow hat drei Schritte: auschecken, installieren, `{{check_command}}`. Ein zweiter Workflow,
der nur geänderte Seiten prüft, läuft auf den Branches des Dienstes nicht, weil seine übersprungenen
Jobs als grün zählen würden.
