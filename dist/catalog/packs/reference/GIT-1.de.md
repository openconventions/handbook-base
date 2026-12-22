+++
rule = "GIT-1"
+++

Der Hook `commit-msg` des Kits, verlinkt in `.githooks/`, prüft die erste Zeile. Eigene Typen eines
Repositorys kennt er aus einer Zeile in der `shellHook` der Flake, etwa `git config
handbook.commitTypes "content design"`, und er lässt die Zeilen durch, die Git für Merges, Reverts
und Fixups selbst schreibt. Renovate schreibt seine Commits und Pull-Requests über
`:semanticCommits` des Presets in derselben Form.
