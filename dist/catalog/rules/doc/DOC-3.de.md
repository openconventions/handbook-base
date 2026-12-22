+++
id = "DOC-3"
revision = 3
title = "Emoji-Stil"
short = "Seiten für Menschen folgen dem Emoji-Stil `{{emoji_style}}`; Agent-Dateien, Regeln und Rechtstexte haben keine Emojis."
+++

## Rule

Seiten, die für Menschen geschrieben sind, etwa READMEs, Seiten in `docs/` und Anleitungen, folgen
dem Emoji-Stil `{{emoji_style}}`:

- `none`: keine Emojis.
- `guided`: Jedes Emoji kommt von der Seite `emoji-legend` des Handbuchs, die ihm eine Bedeutung
  gibt: eines im Titel, eines in jeder Überschrift zweiter Ebene und, wo sie helfen, in Navigations-
  und Steckbriefzeilen, Hinweisen, Listenpunkten und Tabellen. Höchstens eines je Element, nie im
  Fließtext und keines ab der dritten Überschriftenebene.

Agent-Dateien, die Texte von Regeln und Rechtstexte haben in beiden Stilen keine; die Texte eines
Produkts, einer Website oder für Kunden folgen einem eigenen Stil. Auch öffentliche Repositorys sind
gemeint: Eines, das schlicht bleiben soll, setzt `none` in seiner Deklaration, und eine
Organisation, die alle schlicht will, sagt das in ihrer Ergänzung, mit einem eigenen `short`.

Ein Emoji in Code und Dateien, die von anderswo übernommen sind, bleiben, wie sie sind. Ein
Repository, das eigene Zeichen ergänzt, listet sie in der Übersicht seiner Dokumentation. Der Stil
gilt für neue Seiten und für Seiten, die ohnehin überarbeitet werden; ein Emoji in einer Überschrift
ändert ihren Anker, also ändern sich die Links darauf mit.

## Why

Emojis als feste Wegweiser machen eine Seite schnell überfliegbar. Ohne Grenzen wird es unruhig, und
Screenreader lesen jedes vor. Für ein Modell trägt ein Emoji keine Information, kostet aber Kontext,
und KI-Agenten übernehmen den Stil ihrer Anweisungen gern in Code und Commits.

## Example

Mit `guided` beginnt eine Seite im Handbuch des Vereins mit `# 🛶 Bootshaus`, ein Abschnitt heißt
`## 🔑 Schlüssel und Zugänge`, und ein Tipp lautet `> 💡 **Tipp:** …`. Die Satzung, die Briefe an die
Eltern und die `AGENTS.md` bleiben schlicht.
