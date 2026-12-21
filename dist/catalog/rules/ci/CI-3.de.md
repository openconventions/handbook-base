+++
id = "CI-3"
revision = 2
title = "Der Update-Dienst mergt nur nach dem ganzen Prüftor"
short = "Updates mergen nur von selbst, wenn `{{check_command}}` als ein bedingungsloser Schritt grün lief, ohne Secrets."
+++

## Rule

Lass den Update-Dienst (siehe DEP-2) nur mergen, nachdem das ganze Prüftor auf seinem Branch grün
gelaufen ist. Jeder Workflow, der für die Branches des Dienstes läuft, führt das Prüftor selbst aus,
als einen Schritt, dessen Befehl genau `{{check_command}}` oder der eigene Befehl des Prüftors des
Repositorys ist (CODE-1), auf Wunsch mit dem Betreten der festgelegten Umgebung davor (siehe
CODE-9):

- Einrichtung, etwa Abhängigkeiten installieren oder Variablen setzen, steht in eigenen Schritten
  davor.
- Weder Job noch Schritt haben eine Bedingung, lassen einen Fehler durch oder nutzen eine eigene
  Shell, und der Workflow hat keinen Filter auf geänderte Pfade.
- Der Workflow bekommt keine Secrets und keine Schreibrechte; nur Jobs, die nur für Versions-Tags
  laufen, dürfen sie haben (siehe CI-2).

## Why

Auf den Branches des Dienstes läuft Code, den niemand in der Organisation geschrieben hat. Ein
Filter auf den Branch-Namen ist keine Zugangskontrolle, denn wer pushen darf, kann so einen Branch
anlegen; ein Lauf dort darf also nichts enthalten, was sich zu stehlen lohnt. Der Dienst kann nicht
unterscheiden, ob ein grüner Check alles geprüft hat, und wertet einen übersprungenen als grün; nur
ein bedingungsloser Schritt mit dem ganzen Prüftor macht aus grün auch geprüft.

## Example

In der Referenzumsetzung mit GitHub Actions und Renovate:

```yaml
on:
  workflow_dispatch:
  push:
    branches: ['renovate/**']
permissions:
  contents: read
concurrency:
  group: check-${{ github.ref }}
  cancel-in-progress: true
jobs:
  check:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<40-stelliger SHA> # v4.2.2
        with:
          persist-credentials: false
      - uses: cachix/install-nix-action@<40-stelliger SHA> # v31
      - run: nix develop --command npm ci
      - run: nix develop --command {{check_command}}
```
