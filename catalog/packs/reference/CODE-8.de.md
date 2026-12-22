+++
rule = "CODE-8"
+++

vendir holt das `dist/` eines Release-Tags nach `external/<repo>/`, das Handbuch nach
`{{handbook_dir}}`; nie nach `vendor/`, womit Go in seinen Vendor-Modus wechselt. Das Repository
committet `vendir.yml`, `vendir.lock.yml` und die Dateien, und `.gitattributes` setzt
`external/** linguist-generated -text`.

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

- Das Prüftor prüft jedes Release mit
  `python3 {{handbook_dir}}tools/oc_release.py verify --vendir vendir.yml external/<repo>`, auch
  eines, das `includePaths` auf einen Teil beschränkt; Formatter und Linter lassen `external/` und
  `vendir.lock.yml` aus.
- Code liest die Dateien direkt, über einen Pfad, über `imports` in `package.json` wie `#brand/*`
  oder einen Alias des Bundlers, nie als `file:`-Abhängigkeit, deren Kopie in `node_modules`
  veraltet.
- Ein Update von Hand ändert den Tag in `vendir.yml`, ruft `vendir sync` auf und committet alles
  zusammen; Renovate macht dasselbe (DEP-1).
- `lazy: true` neben `git:` lässt vendir nur die Quelle fragen, deren Eintrag sich geändert hat; so
  scheitert ein Update nicht an einer anderen, die der Update-Dienst nicht lesen darf. Nach dem
  Ergänzen läuft `vendir sync` einmal mit Zugriff auf alle Quellen. Eine bearbeitete Kopie, die das
  Prüftor findet, braucht `vendir sync --lazy=false`. Ein Eintrag mit lokalem Ordner bleibt ohne,
  sonst fehlen dessen Änderungen.
- `vendir.lock.yml` hält die Betreffzeile des Release-Commits fest. Bindet ein öffentliches
  Repository ein privates Release ein, steht darin nichts Privates: `chore(release): <version>` sagt
  genug.
