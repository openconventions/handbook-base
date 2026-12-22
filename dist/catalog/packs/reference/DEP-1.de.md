+++
rule = "DEP-1"
+++

Wo das Handbuch die Renovate-Konfiguration des Kits behält, ist Renovate der Dienst, für alle
Abhängigkeiten aller Repositorys, auch die per vendir geholten Releases (CODE-8); ein
`.github/dependabot.yml` gibt es nicht, und die Abhängigkeitswarnungen von GitHub bleiben an.
`renovate.json` erweitert das Preset des Handbuch-Releases in genau der Version, die `vendir.yml`
holt, und Renovate hebt beide im selben Pull-Request. Jede Regel, die ein Repository dem Preset
hinzufügt, trägt eine `description`, die sagt, warum.
