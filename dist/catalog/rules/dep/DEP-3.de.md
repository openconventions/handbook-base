+++
id = "DEP-3"
revision = 2
title = "Der Update-Dienst hat enge, kurzlebige Rechte"
short = "Der Update-Dienst handelt als eigene Identität der Organisation, mit engen Rechten und kurzlebigen Tokens."
+++

## Rule

Betreib den Update-Dienst als Identität der Organisation, nie mit dem Konto oder einem persönlichen
Token einer Person. Gib ihm Zugang nur zu den Repositorys, die er aktualisiert, und dort nur die
Rechte, die er braucht, über Tokens, die nach wenigen Stunden ablaufen. Bewahre seine Schlüssel wie
jedes andere Geheimnis auf (SEC-1), und halte fest, welcher Dienst es ist, seine Einstellungen, wo
seine Schlüssel liegen und wer ihn verwaltet.

Bedient eine Installation mehrere Organisationen, ist nur der Betrieb geteilt: Jede Organisation hat
ihre eigene Identität, ihren eigenen Schlüssel, Token und Cache, und kein Lauf liest oder schreibt
die Repositorys einer anderen Organisation.

## Why

Der Dienst schreibt in jedes Repository, das er erreicht. Ein offengelegtes langlebiges oder
persönliches Token öffnet alles, was sein Besitzer erreicht, so lange, bis es jemand merkt; ein
enges Token, das bald abläuft, begrenzt, was es öffnet und wie lange.

## Example

Der Verein nutzt den Update-Dienst, den seine Plattform betreibt, eingeschaltet für seine drei
Repositorys. Eine Notiz im Handbuch sagt das und nennt die Rolle, die ihn verwaltet.
