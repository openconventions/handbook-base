+++
id = "SEC-3"
revision = 2
title = "Bauen braucht keinen privaten Zugang"
short = "Builds, Prüfungen und CI kommen ohne private Repositorys aus; keine persönlichen Tokens in Repositorys oder Images."
+++

## Rule

Ein Repository zu bauen, seine Prüfungen und seine CI laufen zu lassen braucht keinen Zugang zu
privaten Repositorys oder anderen privaten Quellen: Was mehrere Repositorys teilen, kommt als
vendortes Release, also als Kopie im Repository. Zugang braucht nur, wer eine solche Kopie
aktualisiert, mit einer eigenen Anmeldung: Menschen mit ihrem eigenen Schlüssel oder Login, ein
Update-Dienst mit einem kurzlebigen Token, das auf die Organisation beschränkt ist.

Halte persönliche Zugriffstokens aus Repositorys, Konfigurationsdateien, Images und Build-Speichern
heraus. Ein Rechner, der private Images oder Pakete zieht, nutzt je Organisation eine nur lesende
Anmeldung, die engste, die die Registry anbietet, und das Repository, das den Rechner betreibt,
notiert, was sie lesen kann. Ein Repository, dessen Build aus einer privaten Quelle abrufen muss,
erklärt das, und seine Prüfungen nutzen stattdessen eine Fixture.

## Why

Jeder Ort, an dem sich ein Build anmelden muss, ist ein Geheimnis mehr, das gepflegt, erneuert und
geschützt werden muss.

## Example

Die Website nutzt die Marke der Schule. Das Release der Marke liegt als Kopie im Repository; wer die
Website lesen darf, kann sie also auch bauen, ohne Zugang zum Repository der Marke.
