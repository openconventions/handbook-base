+++
id = "ENV-2"
revision = 1
title = "Adressen nennen den Dienst; ein Repository besitzt die Hosts"
short = "Eine Adresse nennt, was der Dienst tut, nie seinen Host; ein Repository besitzt Hosts, DNS, Zertifikate, Sicherungen."
+++

## Rule

Für Repositorys, die einen Dienst betreiben oder ausliefern:

- Gib jedem Dienst, den Menschen über einen Namen erreichen, eine eigene Adresse, benannt nach dem,
  was er tut, oder nach der Anwendung, die er betreibt, nie nach dem Host, auf dem er läuft:
  `<dienst>.example.com`. Der Dienst heißt in jeder Stufe gleich, und eine Adresse außerhalb der
  Produktion zeigt ihre Stufe, etwa `<dienst>.staging.example.com`.
- Halte Hosts, DNS, Zertifikate und Sicherungen in einem Repository, etwa `infra`. Es hält fest,
  welcher Host welchen Dienst betreibt, und beschreibt, wie jeder Dienst eingerichtet, aktualisiert
  und wiederhergestellt wird.

Ausliefern und ein laufendes System ändern bleibt Arbeit des Operators (siehe AGT-4).

## Why

Eine Adresse, die den Dienst nennt, sagt, was er ist, und der Dienst kann auf einen anderen Host
umziehen, ohne dass jemand ein Lesezeichen, eine Einstellung oder einen Link ändert. Ein Repository,
das die ganze Wahrheit über die Hosts enthält, erspart die Suche danach, woher ein DNS-Eintrag oder
ein Zertifikat kommt.

## Example

Der Mitgliederbereich eines Vereins liegt unter `members.example.org` und sein Staging unter
`members.staging.example.org`, die ein Wildcard-Eintrag und ein Zertifikat abdecken. Wird der alte
Server ersetzt, zieht das Repository `infra` den Dienst um und ändert einen DNS-Eintrag; die Adresse
bleibt.
