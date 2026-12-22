+++
id = "CODE-8"
revision = 3
title = "Geteilte Bausteine kommen als vendorte Releases"
short = "Geteilte Bausteine kommen als versionierte Releases, committet, gegen ihr Manifest geprüft, nie vor Ort bearbeitet."
+++

## Rule

Übernimm, was mehrere Repositorys teilen, etwa das Handbuch, die Marke oder eine gemeinsame
Konfiguration, als versioniertes Release des Repositorys, das es herstellt. Kopiere das Release
ins Repository (Vendoring) und committe es zusammen mit der Angabe seiner Version und Herkunft.
Lass die Prüfungen die Kopie gegen das Manifest des Releases prüfen, und aktualisiere sie bewusst,
wie jede andere Abhängigkeit (DEP-1). Ein Repository, das nur einige Dateien eines Releases braucht,
darf diese mit dem Manifest vendoren, wenn die Angabe seiner Herkunft die Auswahl nennt, etwa
`includePaths` von vendir; die Prüfungen prüfen die Kopie dann als diese Auswahl.

Bearbeite die Kopie nie von Hand; eine Änderung gehört ins Quell-Repository und kommt mit dessen
nächstem Release. Code, Builds und Auslieferungen lesen die geteilten Dateien aus dem Repository
selbst: Nichts lädt sie beim Build aus einem Nachbarordner, einer privaten Quelle oder dem Netz. Was
unter einer festen Adresse liegen muss, etwa ein Icon, das eine Seite ausliefert, kopiert der Build
in seine Ausgabe; eine aus einem Release abgeleitete Datei darf committet sein, wenn die Prüfungen
belegen, dass sie dazu passt (CODE-6). Ein öffentliches Repository vendort nur, was öffentlich sein
darf, also nie ein privates Handbuch.

## Why

Builds werden hermetisch: Container, CI und Auslieferung brauchen keinen Zugang zu einem anderen,
womöglich privaten Repository, weil alles im Repository selbst liegt; Zugang braucht nur, wer
aktualisiert. Version, Lock und Manifest machen jeden Stand nachvollziehbar, und ein Prüfer, der
ohne Netz und Zugangsdaten arbeitet, schlägt bei Handänderungen oder fremden Dateien fehl.

## Example

In der Referenzumsetzung holt vendir das `dist/` eines Release-Tags nach `external/<repo>/`, und
das Repository committet `vendir.yml`, `vendir.lock.yml` und die Dateien. Das Prüftor prüft sie
gegen `manifest.json`, Formatter und Linter lassen `external/` aus, und der Update-Dienst schlägt
neue Releases vor. Code liest die Dateien über einen Pfad oder einen Import-Alias wie `#brand/*`,
nie als `file:`-Abhängigkeit. Der Ordner heißt nicht `vendor/`, weil Go damit in seinen
Vendor-Modus wechselt.

```yaml
apiVersion: vendir.k14s.io/v1alpha1
kind: Config
directories:
  - path: external/brand
    contents:
      - path: .
        git:
          url: https://git.example.com/example-co/brand.git
          ref: v3.0.0
        lazy: true
        includePaths:
          - dist/**/*
        newRootPath: dist
```
