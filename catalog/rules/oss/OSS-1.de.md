+++
id = "OSS-1"
revision = 2
title = "Lizenz, Sicherheitsrichtlinie und vertrauliche Meldung"
short = "Ein öffentliches Repository nennt die Lizenz jeder Datei und hat eine Sicherheitsrichtlinie mit vertraulichem Meldeweg."
+++

## Rule

Gib jeder Datei eines öffentlichen Repositorys einen klaren Urheberrechtshinweis und eine klare
Lizenz, mit dem vollen Text jeder Lizenz, die im Repository vorkommt, damit jeder sie zu bekannten
Bedingungen weiterverwenden darf.

Leg eine Sicherheitsrichtlinie an, `SECURITY.md`, die sagt, wie man eine Sicherheitslücke
vertraulich meldet, nie über ein öffentliches Issue. Wo das Projekt es zusagen kann, sagt sie auch,
wie schnell eine Meldung beantwortet wird, wie eine Korrektur bekannt gemacht wird und welche
Versionen Sicherheitskorrekturen bekommen; ein kleines Projekt, das nichts zusagt, sagt das, statt
eine Frist zu erfinden.

## Why

Ohne Lizenz darf niemand das Werk rechtlich weiterverwenden, egal wie öffentlich es ist, und eine
Lizenz je Datei bleibt erhalten, wenn Dateien woanders hin kopiert werden. Eine öffentlich gemeldete
Lücke kennen Angreifer, bevor sie behoben ist.

## Example

Die erste Zeile jeder Datei nennt Inhaber und Lizenz, und der Ordner `LICENSES/` enthält die vollen
Texte. Die `SECURITY.md` nennt `security@example.com` und sagt eine Antwort binnen fünf Werktagen
und Korrekturen für die neueste Version zu.
