+++
id = "UI-1"
revision = 1
title = "Barrierefrei nach WCAG 2.2 Stufe `{{wcag_level}}`"
short = "Jede Oberfläche, die ein Repository baut, erfüllt WCAG 2.2 in Stufe `{{wcag_level}}`, automatisch und von Hand geprüft."
+++

## Rule

Sorg dafür, dass jede Oberfläche, die das Repository baut,
[WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/) in Stufe `{{wcag_level}}` erfüllt; eine
Anwendung, die nur betrieben und nicht gebaut wird, folgt ihrem Upstream-Projekt. Im Alltag heißt
das vor allem:

| Was | Kriterium | Stufe |
| --- | --- | --- |
| Jedes Bild mit einer Aussage hat einen Alternativtext, ein schmückendes ist als solches markiert | 1.1.1 | A |
| Alles ist mit der Tastatur bedienbar | 2.1.1 | A |
| Informationen und Fehler stehen in Worten, nicht nur in Farbe | 1.4.1, 3.3.1 | A |
| Jeder Link, jeder Knopf und jedes Feld hat einen zugänglichen Namen, der die sichtbare Beschriftung enthält, und jedes Feld eine sichtbare Beschriftung | 2.4.4, 2.5.3, 3.3.2, 4.1.2 | A |
| Ein Zeitlimit, etwa das Ablaufen einer Sitzung, lässt sich verlängern | 2.2.1 | A |
| Kontrast für Text mindestens 4,5:1, für großen Text 3:1; in AAA 7:1 und 4,5:1 | 1.4.3, 1.4.6 | AA, AAA |
| Der Fokus ist immer sichtbar und nie ganz verdeckt | 2.4.7, 2.4.11 | AA |
| Nichts geht nur durch Ziehen | 2.5.7 | AA |
| Ziele mindestens 24 × 24 CSS-Pixel, in AAA 44 × 44 | 2.5.8, 2.5.5 | AA, AAA |

In jeder Stufe respektiert Bewegung die Systemeinstellung für reduzierte Bewegung. Prüf automatisch,
wo das Repository es kann, und von Hand mit Tastatur, Bildschirmleser und 200 % Zoom, wenn ein
Ablauf neu ist.

## Why

Oberflächen werden in Eile bedient, auf dem Handy, bei schlechtem Licht, mit einer Hand oder mit
assistiver Technik. Was mit Tastatur, Bildschirmleser und schlechtem Licht geht, geht für alle
besser, und Barrierefreiheit ist zunehmend gesetzliche Pflicht. Von Anfang an mitgebaut ist sie
einfacher, als fertige Bildschirme zu ändern.

## Example

Die Browser-Tests von `app` prüfen jede Seite auf Barrierefreiheit und schlagen bei einem Verstoß
gegen die gewählte Stufe fehl. Den neuen Buchungsablauf eines Sportvereins probiert außerdem jemand
einmal nur mit der Tastatur und mit einem Bildschirmleser aus, bevor er live geht.
