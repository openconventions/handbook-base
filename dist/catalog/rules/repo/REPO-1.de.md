+++
id = "REPO-1"
revision = 1
title = "Namen der Repositorys und der Arbeitsordner"
short = "Repositorys haben kurze Namen in kebab-case ohne Namen der Organisation; ihre Klone teilen eine Ordnerstruktur."
+++

## Rule

Benenne ein Repository in kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) mit einem kurzen Substantiv und
ohne den Namen der Organisation als Präfix. Einzige Ausnahme sind Namen, die eine Plattform
vorgibt, etwa `.github`.

Der lokale Ordner heißt wie das Repository, und die Klone der Organisation folgen einer
Ordnerstruktur, die alle teilen, die daran arbeiten, sodass ein Nachbar-Repository für jeden
Menschen und jedes Werkzeug unter demselben relativen Pfad liegt (siehe DOC-9). Halte im
Arbeitsordner, dem Ort mit diesen Klonen, neben den Klonen nur, was SEC-4 und AGT-8 dorthin legen:
keine Klone fremder Projekte, keine Exporte oder Kopien anderer Projekte.

## Why

Kebab-case ist verbreitet und funktioniert in jeder URL, und die Organisation ist schon der
Namensraum. Eine gemeinsame Ordnerstruktur sorgt dafür, dass Verweise wie `../website/docs/` bei
jedem funktionieren (DOC-9) und Werkzeuge jedes Repository finden. Ein Ordner zwischen den Klonen,
der keiner ist, wird von Menschen und Werkzeugen leicht für einen gehalten.

## Example

In der Referenzumsetzung liegen alle Repositorys der Organisation nebeneinander in einem
Arbeitsordner, der selbst kein Repository ist; neben den Klonen enthält er nur den Ordner für
privates Material und die Ordner der von Hand angelegten Worktrees:

```text
example-co/          Arbeitsordner, selbst kein Repository
├── _private/        Material, das nie in ein Repository kommt (SEC-4)
├── app/
├── app.worktrees/   Worktrees von app, ein Ordner je Branch (AGT-8)
├── handbook/
└── website/
```

`website`, `app` und `infra` statt `example-co-website`, `Website` oder `brand_assets`.
