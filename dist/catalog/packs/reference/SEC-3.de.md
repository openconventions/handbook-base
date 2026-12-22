+++
rule = "SEC-3"
+++

Menschen lesen private Repositorys mit ihrem eigenen SSH-Schlüssel oder nach `gh auth setup-git`,
damit Git und vendir über HTTPS den `gh`-Login nutzen; Renovate liest sie als seine GitHub-App
(DEP-3). Ein Flake-Input aus einem privaten Repository zählt als Zugang, den der Build braucht.
