+++
id = "REPO-2"
revision = 2
title = "Eine kurze Beschreibung des Repositorys"
short = "Die Beschreibung sagt in einer kurzen Zeile, am besten 60 Zeichen, was das Repository enthält, ohne Organisationsnamen."
+++

## Rule

Gib jedem Repository auf seiner Plattform eine einzeilige Beschreibung, die sagt, was es enthält:
in der Sprache der Prosa (siehe DOC-1), kurz genug, um sie in einer Liste auf einen Blick zu lesen
(etwa 60 Zeichen sind eine gute Länge), ohne Punkt am Ende und ohne den Namen der Organisation, der
schon in der Adresse steht. Eine Domain, die den Namen enthält, etwa `example.com`, ist erlaubt.

Die Beschreibung folgt dem Emoji-Stil `{{emoji_style}}` nach DOC-3: Mit `guided` darf die
Beschreibung eines privaten Repositorys mit einem Emoji aus der Legende und einem Leerzeichen
beginnen; mit `none` und bei jedem öffentlichen Repository hat sie kein Emoji.

## Why

Die Beschreibung ist die Zeile, die man in Listen und Suchergebnissen liest. Eine kurze, schlichte
Zeile erfasst man auf einen Blick, und der Name der Organisation würde nur die Adresse wiederholen.

## Example

| Repository | Beschreibung |
| --- | --- |
| `website` | `Website mit Terminen, Impressum und Datenschutz` |
| `infra` | `Rechner, Dienste und Auslieferung` |
| `handbook` | `Handbuch: Konventionen für alle Repositorys` |

Nicht `Website von Example Co.` oder `Das Repository, das den Quellcode unserer Website enthält`.
