+++
id = "BRAND-1"
revision = 2
title = "Die Marke kommt nur aus ihrem Release"
short = "Logos als Originaldateien, Schriften und Tokens kommen unverändert aus einem Marken-Release; nichts wird abgeschrieben."
+++

## Rule

In jedem Repository, das eine Marke zeigt, außer dem der Marke selbst:

- Nimm Logos, Symbole, Schriften und Tokens nur aus einem Release der Marke, unverändert vendort.
  Finde Dateien über das Manifest des Releases, das bei einer Marke nach brand-base von Open
  Conventions die Datei je Zweck in `usage` und jedes Logo in `assets` nennt, statt über selbst
  abgetippte Dateinamen.
- Nutze Farben und andere Werte der Marke nur über die Tokens des Releases, nie als abgeschriebenen
  Wert; die eigenen Namen des Produkts baust du darauf auf. Ein Produkt mit einem Design-System
  nimmt sie von dort. Wo sich Tokens nicht lesen lassen, etwa in einer Mail-Vorlage, erzeug die
  Kopie aus dem Release oder prüf sie mit einem Test gegen das Release.
- Nutze Logos als Original-Dateien, proportional skaliert, nie beschnitten, umgefärbt oder
  nachgezeichnet, in der Fassung für den Untergrund, auf dem sie stehen. Eine animierte Fassung im
  eigenen Code eines Produkts ist erlaubt, wo die Richtlinien der Marke sie erlauben, wenn sie
  Formen und Farben aus dem Release nimmt.
- Behebe einen Fehler in der Marke und veröffentliche eine neue Version; flick nie die vendorte
  Kopie. Was andere auch brauchen können, etwa eine Logo-Fassung, eine Animation oder ein
  Vorschaubild, gehört ins Release der Marke.

## Why

Website, Apps, Dokumente und Druck sollen wie aus einem Guss wirken. Ein abgeschriebener Wert oder
eine geflickte Datei bleibt stehen, wenn sich die Marke ändert, und keine Prüfung findet sie.

## Example

Die Website einer Schule vendort `v2.1.0` ihrer Marke nach `external/brand/`, setzt die Farbe der
Schaltflächen über die Custom Property der Marke statt über einen Hex-Wert und setzt das Logo, das
`usage.onLight` nennt, in ihren Kopf. Stellt sich heraus, dass das Logo am Rand abgeschnitten ist,
behebt die Marke das in `v2.1.1`, und die Website aktualisiert.
