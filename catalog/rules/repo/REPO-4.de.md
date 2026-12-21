+++
id = "REPO-4"
revision = 1
title = "Jedes Repository hat dieselben Grunddateien"
short = "Jedes Repository hat README, AGENTS.md, Rechte, Ignore-Datei, `repository.toml` und das festgelegte Handbuch-Release."
+++

## Rule

Gib jedem Repository dieselben Grunddateien, damit Menschen und KI-Agenten dasselbe an denselben
Stellen finden:

| Grunddatei | Was sie leistet |
| --- | --- |
| README | Sagt, was das Repository ist, warum, und wie man anfängt (DOC-6) |
| `AGENTS.md` | Der Einstieg für KI-Agenten, der sagt, wo die Abweichungen des Repositorys stehen (AGT-1, AGT-3) |
| Eine Lizenz oder ein Rechtehinweis | Sagt, unter welchen Bedingungen der Inhalt genutzt werden darf, oder dass er es nicht darf |
| Eine Ignore-Datei | Hält Build-Ausgaben, lokale Daten und Umgebungsdateien aus der Versionsverwaltung |
| `repository.toml` | Deklariert Name, Arten, Sichtbarkeit und Abweichungen des Repositorys für die Werkzeuge des Handbuchs |
| Das festgelegte Handbuch-Release | Die Regeln, denen das Repository folgt, mit ihrem Kern für KI-Agenten (AGT-3) |

Das Handbuch der Organisation darf Dateien ergänzen, die jedes Repository braucht, etwa die
Einstellungen, die KI-Agenten das Lesen von Geheimnissen sperren (SEC-1), oder die Konfiguration
des Update-Dienstes. Archivierte Repositorys sind ausgenommen.

## Why

Ein Repository, das aussieht wie jedes andere, ist schnell zu bearbeiten, und eine fehlende Datei
zeigt sofort, was fehlt. Was ausnahmslos gelten muss, sichert eine solche Datei, nicht ein Satz
(DOC-4).

## Example

In der Referenzumsetzung schreibt `init-repository` des Handbuch-Werkzeugs `repository.toml`, die
`AGENTS.md` und, mit einer Lizenz, `REUSE.toml` und deren Lizenztext; `vendir.yml` legt das
Handbuch-Release in `external/handbook/` fest, und `.gitignore` ist die Ignore-Datei. Ein privates
Repository, dessen Inhalt nicht lizenziert ist, hat eine `RIGHTS.md`, die das sagt.
