+++
rule = "CODE-8"
+++

vendir holt das `dist/` eines Release-Tags nach `external/<repo>/`, das Handbuch nach
`{{handbook_dir}}`; nie nach `vendor/`, womit Go in seinen Vendor-Modus wechselt. Das Repository
committet `vendir.yml`, `vendir.lock.yml` und die Dateien, und `.gitattributes` setzt `external/**
linguist-generated -text`.

- Das Prüftor prüft jedes Release mit `python3 {{handbook_dir}}tools/oc_release.py verify --vendir
  vendir.yml external/<repo>`; Formatter und Linter lassen `external/` und `vendir.lock.yml` aus.
- Code liest die Dateien direkt, über einen Pfad, über `imports` in `package.json` wie `#brand/*`
  oder einen Alias des Bundlers, nie als `file:`-Abhängigkeit, deren Kopie in `node_modules`
  veraltet.
- Ein Update von Hand ändert den Tag in `vendir.yml`, ruft `vendir sync` auf und committet alles
  zusammen; Renovate macht dasselbe (DEP-1).
