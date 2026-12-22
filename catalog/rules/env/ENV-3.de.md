+++
id = "ENV-3"
revision = 3
title = "Außerhalb der Produktion: keine echten Daten, nichts versehentlich öffentlich"
short = "Außerhalb der Produktion keine echten Personendaten oder Mails; Staging geschützt und ohne Index, Cookies host-only."
+++

## Rule

Für Repositorys, die einen Dienst betreiben oder ausliefern:

- Halte echte Personendaten aus jeder Stufe außer der Produktion heraus: Entwicklung, Tests, CI,
  Vorschauen und Staging nutzen erfundene Daten (SEC-2), nie eine ungefilterte Kopie der Produktion.
  Was Menschen außerhalb der Produktion trotzdem eingeben, wird wie Daten der Produktion behandelt.
- Staging schickt keine Mail und keine andere Nachricht an echte Empfänger; es stellt alles in ein
  Testpostfach oder an eigene Adressen der Organisation zu.
- Staging sendet auf jeder Antwort `X-Robots-Tag: noindex` und steht hinter einem Zugangsschutz,
  außer es ist bewusst öffentlich.
- Von außen erreichbar ist ein Dienst nur nach einer Entscheidung, die dort festgehalten ist, wo die
  Hosts beschrieben sind (ENV-2), und ein privater nur hinter einer Anmeldung.
- Login-Cookies sind host-only, also ohne `Domain`-Attribut. Ein bewusst gewähltes Single Sign-on
  darf eines für die ganze Domain setzen; die Beschreibung der Hosts hält es fest.

## Why

Eine Rechnung, eine Mahnung oder eine indexierte Testseite, die echte Menschen erreicht, lässt sich
nicht zurückholen. Einen Dienst, der aus dem Internet erreichbar ist, treffen früher oder später
automatische Angriffe; deshalb bleibt die Liste der erreichbaren kurz und bekannt. Host-only-Cookies
verhindern, dass ein Dienst die Sitzung eines anderen auf derselben Domain zu sehen bekommt.

## Example

Auf Staging fragt die Buchungsseite des Vereins nach einem Passwort, das der Vorstand kennt, ihre
Mitglieder sind erfunden und haben Adressen unter `example.com`, und jede Bestätigung landet in
einem Testpostfach.
