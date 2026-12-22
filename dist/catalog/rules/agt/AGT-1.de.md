+++
id = "AGT-1"
revision = 1
title = "Eine Einstiegsdatei für alle KI-Agenten"
short = "Jedes Repository hat eine AGENTS.md; Dateien für ein einzelnes Werkzeug binden sie nur ein und ergänzen dessen Hinweise."
+++

## Rule

Halte die Anweisungen für KI-Agenten in einer Datei, der `AGENTS.md` im Wurzelordner des
Repositorys, im offenen Format [AGENTS.md](https://agents.md). Liest ein Werkzeug eine Datei mit
eigenem Namen, bekommt es eine, die die `AGENTS.md` einbindet oder auf sie verweist und höchstens
Hinweise ergänzt, die nur dieses Werkzeug betreffen. Einstellungen für ein Werkzeug liegen in
dessen Ordner; was alle KI-Agenten gemeinsam nutzen, etwa MCP-Server, beschreibt die `AGENTS.md`.

## Why

Werkzeuge lesen verschiedene Dateinamen. Mit einem Text lesen alle KI-Agenten und Menschen
dieselben Regeln; zwei Fassungen laufen auseinander.

## Example

Ein KI-Agent, der nach einer Datei mit eigenem Namen sucht, findet dort eine mit einer einzigen
Zeile, die die `AGENTS.md` einbindet. Seine Berechtigungen liegen in seinem eigenen Ordner.
