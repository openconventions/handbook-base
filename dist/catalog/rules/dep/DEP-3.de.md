+++
id = "DEP-3"
revision = 2
title = "Der Update-Dienst hat enge, kurzlebige Rechte"
short = "Der Update-Dienst handelt als eigene Identität der Organisation, mit engen Rechten und kurzlebigen Tokens."
+++

## Rule

Betreib den Update-Dienst als Identität der Organisation, nie mit dem Konto oder einem
persönlichen Token einer Person. Gib ihm Zugang nur zu den Repositorys, die er aktualisiert, und
dort nur die Rechte, die er braucht, über Tokens, die nach wenigen Stunden ablaufen. Bewahre seine
Schlüssel wie jedes andere Geheimnis auf (SEC-1), und beschreib seinen Betrieb, etwa Version, Takt
und wo seine Schlüssel liegen, in einem Repository wie jeden anderen Dienst; bei einem Dienst, den
ein Anbieter betreibt, halte fest, welcher es ist, seine Einstellungen und wer ihn in der
Organisation verwaltet.

Bedient eine Installation mehrere Organisationen, ist nur der Betrieb geteilt: Jede Organisation
hat ihre eigene Identität, ihren eigenen Schlüssel, Token und Cache, und kein Lauf liest oder
schreibt die Repositorys einer anderen Organisation.

## Why

Der Dienst schreibt in jedes Repository, das er erreicht. Ein offengelegtes langlebiges oder
persönliches Token öffnet alles, was sein Besitzer erreicht, so lange, bis es jemand merkt; ein
enges Token, das bald abläuft, begrenzt, was es öffnet und wie lange. Getrennte Identitäten halten
die Organisationen dort auseinander, wo es zählt: bei dem, was ein Lauf lesen und schreiben darf.

## Example

In der Referenzumsetzung läuft Renovate selbst betrieben, stündlich, als GitHub-App der
Organisation, die nur in deren Repositorys installiert ist; jeder Lauf bekommt ein
Installations-Token, das eine Stunde gilt. Die Konfiguration des Servers liegt in `infra`, der
private Schlüssel der App im Secret Store. Eine zweite Organisation auf demselben Server hat eine
zweite App. Auch ein gehosteter Dienst wie Dependabot erfüllt die Regel.
