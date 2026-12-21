+++
id = "SEC-3"
revision = 2
title = "Bauen braucht keinen privaten Zugang"
short = "Builds, Prüfungen und CI kommen ohne private Repositorys aus; keine persönlichen Tokens in Repositorys oder Images."
+++

## Rule

Ein Repository zu bauen, seine Prüfungen und seine CI laufen zu lassen braucht keinen Zugang zu
privaten Repositorys oder anderen privaten Quellen: Was mehrere Repositorys teilen, kommt als
vendortes Release (CODE-8). Zugang braucht nur, wer einen solchen geteilten Stand aktualisiert, mit
einer eigenen Anmeldung:

| Wer | Anmeldung |
| --- | --- |
| Menschen | ihr eigener Schlüssel oder der Login ihres Plattformkontos |
| Ein Update-Dienst | ein kurzlebiger Token, beschränkt auf die Organisation (DEP-3) |

Halte persönliche Zugriffstokens aus Repositorys, Konfigurationsdateien, Images und Build-Speichern
heraus. Ein Rechner, der private Images oder Pakete zieht, nutzt dafür eine nur lesende Anmeldung je
Organisation; wo eine Registry nur Tokens für ein ganzes Konto anbietet, nutzt der Rechner den
engsten, den sie anbietet, und das Repository, das den Rechner betreibt, notiert, was dieser Token
lesen kann. Ein Repository, dessen Build aus einer privaten Quelle abrufen muss, erklärt das, und
seine Prüfungen nutzen stattdessen eine Fixture.

## Why

Jeder Ort, an dem sich ein Build anmelden muss, ist ein Geheimnis mehr, das gepflegt, erneuert und
geschützt werden muss. So bleiben die Menschen, die aktualisieren, der Update-Dienst und der
Lesezugriff eines Rechners auf seine Images, und keiner von ihnen legt einen langlebigen Token in
ein Repository.

## Example

In der Referenzumsetzung holt vendir das Handbuch-Release nach `external/handbook/`, und ein Mensch
aktualisiert es nach `gh auth setup-git` über HTTPS. Renovate läuft als GitHub-App, deren Token eine
Stunde gilt und nur die Repositorys der Organisation erreicht.
