+++
id = "REPO-1"
revision = 1
title = "Namen der Repositorys und der Arbeitsordner"
short = "Repositorys haben kurze Namen in kebab-case ohne Namen der Organisation; ihre Klone teilen eine Ordnerstruktur."
+++

## Rule

Benenne ein Repository in kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) mit einem kurzen Substantiv und
ohne den Namen der Organisation als Präfix. Einzige Ausnahme sind Namen, die eine Plattform vorgibt.

Der lokale Ordner heißt wie das Repository, und die Klone der Organisation folgen einer
Ordnerstruktur, die alle teilen, die daran arbeiten, sodass ein Nachbar-Repository für jeden
Menschen und jedes Werkzeug unter demselben relativen Pfad liegt (DOC-9). Halte neben den Klonen nur
den Ordner für privates Material (SEC-4) und die Arbeitskopien paralleler Aufgaben: keine Klone
fremder Projekte, keine Exporte oder Kopien anderer Projekte.

## Why

Die Organisation ist schon der Namensraum. Eine gemeinsame Ordnerstruktur sorgt dafür, dass Verweise
wie `../website/docs/` bei jedem funktionieren, und einen Ordner zwischen den Klonen, der keiner
ist, halten Menschen und Werkzeuge leicht für einen.

## Example

```text
example-co/          der Arbeitsordner, selbst kein Repository
├── _private/        Material, das nie in ein Repository kommt
├── app/
├── handbook/
└── website/
```

`website` und `app` statt `example-co-website` oder `Website_neu`.
