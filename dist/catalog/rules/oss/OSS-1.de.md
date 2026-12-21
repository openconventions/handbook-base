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
Lücke kennen Angreifer, bevor sie behoben ist; erst ein vertraulicher Weg mit zugesagter Antwort
bringt Menschen dazu, zu melden, statt sie zu posten oder aufzugeben.

## Example

In der Referenzumsetzung folgt das Repository der
[REUSE-Spezifikation](https://reuse.software/): Lizenztexte in `LICENSES/`, SPDX-Kopfzeilen oder
eine `REUSE.toml` und `reuse lint` im Prüftor. Seine `SECURITY.md` verweist auf die vertrauliche
Meldung von Sicherheitslücken bei GitHub und auf `security@example.com`, sagt eine Antwort binnen
fünf Werktagen zu und Korrekturen für die neueste Minor-Version.
