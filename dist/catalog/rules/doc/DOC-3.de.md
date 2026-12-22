+++
id = "DOC-3"
revision = 2
title = "Emoji-Stil"
short = "Seiten für Menschen folgen dem Emoji-Stil `{{emoji_style}}`; Agent-Dateien, Regeln und Rechtstexte haben keine Emojis."
+++

## Rule

Seiten, die für Menschen geschrieben sind, etwa READMEs, Seiten in `docs/` und Anleitungen, folgen
dem Emoji-Stil `{{emoji_style}}`:

- `none`: keine Emojis.
- `guided`: Emojis, wo sie zum Layout passen, jedes aus einer Legende, die ihm eine Bedeutung gibt:
  genau eines im Titel, eines in jeder Überschrift zweiter Ebene sowie in Navigations- und
  Steckbriefzeilen, Hinweisen, Listenpunkten und Tabellenzellen oder einer schmalen Emoji-Spalte
  einer Tabelle. Höchstens eines je Element, nie im Fließtext und keines ab der dritten
  Überschriftenebene.

Unabhängig vom Stil nutzen Agent-Dateien (die `AGENTS.md` und die eigenen Dateien der Organisation
unter `.agents/`), die Texte von Regeln und Rechtstexte `none`. Der Stil gilt auch für öffentliche
Repositorys; eines, das schlicht bleiben soll, setzt `none` in seiner eigenen Deklaration. Ein Emoji
in Code, etwa in einem Code-Span, der ein Format zeigt, ist Inhalt und bleibt. Dateien, die von
anderswo übernommen sind, etwa installierte Skills, behalten ihren veröffentlichten Text.

Die Legende hat einen maßgeblichen Ort (DOC-5); ein Repository, das eigene Zeichen ergänzt, listet
sie in der Übersicht seiner Dokumentation. Der Stil gilt für neue Seiten und für Seiten, die
ohnehin überarbeitet werden. Ein Emoji in einer Überschrift ändert ihren Anker (aus
`## 🚀 Loslegen` wird `#-loslegen`), darum brechen Links auf sie, bis sie angepasst sind.

## Why

Emojis als feste Wegweiser machen eine Seite schnell überfliegbar. Ohne Grenzen wird es unruhig:
Screenreader lesen jedes vor. Rechtstexte brauchen ruhigen, schlichten Text. Für ein Modell trägt
ein Emoji keine Information, kostet aber Kontext, und KI-Agenten übernehmen den Stil ihrer
Anweisungen gern in Code und Commits.

## Example

Mit `guided` beginnt eine Seite im Handbuch des Vereins mit `# 🛶 Bootshaus`, ihre Abschnitte
heißen `## 🚀 Loslegen` und `## 🔑 Schlüssel und Zugänge`, und ein Tipp lautet
`> 💡 **Tipp:** …`. Die Satzung und die `AGENTS.md` bleiben schlicht.
