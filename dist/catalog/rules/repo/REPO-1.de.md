+++
id = "REPO-1"
revision = 1
title = "Namen der Repositorys und der Arbeitsordner"
short = "Repositorys haben kurze Namen in kebab-case ohne Namen der Organisation und liegen in einem Arbeitsordner."
+++

## Rule

Benenne ein Repository in kebab-case (`^[a-z0-9]+(-[a-z0-9]+)*$`) mit einem kurzen Substantiv und
ohne den Namen der Organisation als Präfix. Einzige Ausnahme sind Namen, die eine Plattform
vorgibt, etwa `.github`.

Der lokale Ordner heißt wie das Repository, und alle Repositorys der Organisation liegen
nebeneinander in einem Arbeitsordner, der selbst kein Repository ist. Neben den Klonen enthält der
Arbeitsordner nur den Ordner für privates Material (siehe SEC-4) und die Ordner für paralleles
Arbeiten (siehe AGT-8): keine Klone fremder Projekte, keine Exporte und keine Kopien anderer
Projekte.

## Why

Kebab-case ist verbreitet und funktioniert in jeder URL, und die Organisation ist schon der
Namensraum. Ordner nebeneinander sorgen dafür, dass Verweise wie `../website/docs/` bei jedem
funktionieren (DOC-9) und Werkzeuge jedes Repository finden.

## Example

```text
example-co/          Arbeitsordner, selbst kein Repository
├── _private/        Material, das nie in ein Repository kommt (SEC-4)
├── app/
├── app.worktrees/   Worktrees von app, ein Ordner je Branch (AGT-8)
├── handbook/
└── website/
```

`website`, `app` und `infra` statt `example-co-website`, `Website` oder `brand_assets`.
