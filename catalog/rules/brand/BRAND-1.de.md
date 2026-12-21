+++
id = "BRAND-1"
revision = 2
title = "Die Marke kommt nur aus ihrem Release"
short = "Logos als Originaldateien, Schriften und Tokens kommen unverändert aus einem Marken-Release; nichts wird abgeschrieben."
+++

## Rule

In jedem Repository, das eine Marke zeigt, außer dem der Marke selbst:

- Nimm Logos, Symbole, Schriften und Tokens nur aus einem Release der Marke, unverändert vendort
  (siehe CODE-8). Finde Dateien über das Manifest des Releases, das bei einer Marke nach brand-base
  von Open Conventions die Datei je Zweck in `usage` und jedes Logo in `assets` nennt, statt über
  selbst abgetippte Dateinamen.
- Nutze Farben und andere Werte der Marke nur über die Tokens des Releases, nie als abgeschriebenen
  Wert; die eigenen Namen des Produkts baust du darauf auf. Ein Produkt mit einem Design-System
  nimmt sie aus dem Design-System, das sie aus der Marke nimmt. Wo sich Tokens nicht lesen lassen,
  etwa in einer Mail-Vorlage, erzeug die Kopie aus dem Release oder prüf sie mit einem Test gegen
  das Release (siehe CODE-6).
- Nutze Logos als Original-Dateien, proportional skaliert, nie beschnitten, umgefärbt oder
  nachgezeichnet, in der Fassung für den Untergrund, auf dem sie stehen. Eine animierte Fassung im
  eigenen Code eines Produkts, etwa für einen Startbildschirm, ist erlaubt, wo die Richtlinien der
  Marke sie erlauben, wenn sie ihre Formen aus dem SVG der Marke und jede Farbe aus den Tokens der
  Marke nimmt, damit sie dem nächsten Release folgt; eine Animation, die andere auch brauchen
  können, gehört ins Release der Marke.
- Behebe einen Fehler in der Marke und veröffentliche eine neue Version; flick nie die vendorte
  Kopie. Eine Logo-Fassung oder ein Vorschaubild, das andere auch brauchen können, gehört ins
  Release der Marke; Seitentexte und Layout bleiben beim Produkt.

## Why

Website, Apps, Dokumente und Druck sollen wie aus einem Guss wirken. Ein abgeschriebener Wert oder
eine geflickte Datei bleibt stehen, wenn sich die Marke ändert, und keine Prüfung findet sie; eine
Korrektur in einem Produkt fehlt in allen anderen. Dateien, die über das Manifest gefunden werden,
brechen nicht still, wenn die Marke eine umbenennt.

## Example

Die Website einer Schule vendort `v2.1.0` ihrer Marke nach `external/brand/`, setzt die Farbe der
Schaltflächen über die Custom Property der Marke statt über einen Hex-Wert und setzt das Logo, das
`usage.onLight` nennt, in ihren Kopf. Stellt sich heraus, dass das Logo am Rand abgeschnitten ist,
behebt die Marke das in `v2.1.1`, und die Website aktualisiert.
