+++
id = "ENV-3"
revision = 2
title = "Außerhalb der Produktion: keine echten Daten, nichts versehentlich öffentlich"
short = "Außerhalb der Produktion keine echten Personendaten oder Mails an echte Menschen; Staging ohne Index, Host-only-Cookies."
+++

## Rule

Für Repositorys, die einen Dienst betreiben oder ausliefern:

- Halte echte Personendaten aus jeder Stufe außer der Produktion heraus: Entwicklung, Tests, CI,
  Vorschauen und Staging nutzen erfundene Daten (siehe SEC-2), nie eine ungefilterte Kopie der
  Produktion. Was Menschen auf einer bewusst öffentlichen Staging-Seite eingeben, wird wie Daten der
  Produktion behandelt. Sicherungen gehören zur Produktion.
- Staging schickt keine Mail und keine andere Nachricht an echte Empfänger; es stellt alles in ein
  Testpostfach oder an eigene Adressen der Organisation zu.
- Staging steht nie in einem Suchindex und ist nicht offener als seine Produktion.
- Von außen erreichbar ist ein Dienst nur nach einer Entscheidung, die dort festgehalten ist, wo die
  Hosts beschrieben sind (siehe ENV-2), im Repository, dem sie gehören, oder beim Dienstleister, und
  ein privater nur hinter einer Anmeldung.
- Login-Cookies sind host-only, also ohne `Domain`-Attribut. Ein bewusst gewähltes Single Sign-on
  darf eines für die ganze Domain setzen; die Beschreibung der Hosts hält es fest.

## Why

Staging ist weniger geprüft als die Produktion, und eine Rechnung, eine Mahnung oder eine indexierte
Testseite, die echte Menschen erreicht, lässt sich nicht zurückholen. Ein Dienst, der aus dem
Internet erreichbar ist, wird binnen Stunden abgetastet; deshalb bleibt die Liste der erreichbaren
kurz und bekannt. Host-only-Cookies verhindern, dass ein Dienst die Sitzung eines anderen auf
derselben Domain zu sehen bekommt.

## Example

In der Referenzumsetzung leitet Staging alle Mails an ein Sammelpostfach wie Mailpit um und
sendet `X-Robots-Tag: noindex` auf jeder Antwort. Seine Vorführ-Teams sind erfunden, mit Adressen
unter `example.com`.
