+++
id = "DOC-8"
revision = 1
title = "Dateinamen in kebab-case und ASCII"
short = "Neue Dateien und Ordner heißen kebab-case in ASCII; Einstiegsdateien, Code und Dateien Dritter folgen ihren Regeln."
+++

## Rule

Benenne neue Dateien und Ordner in kebab-case und ASCII, ohne Leerzeichen: `boat-bookings.md`,
Buchstaben wie ä als ae geschrieben. Großbuchstaben nur für Einstiegsdateien, die im Ordner
auffallen sollen, etwa README, AGENTS, CHANGELOG, CONTRIBUTING, LICENSE, SECURITY, SKILL und
VERSION.

Code-Dateien und -Ordner heißen englisch (DOC-1) und folgen der Konvention ihrer Sprache
(`build_tokens.py`, `BrandMark.tsx`). Seiten, die für Menschen geschrieben sind, dürfen in der
Sprache der Prosa nach DOC-1 heißen, in ASCII wie oben. Dateien von Dritten behalten ihren
Originalnamen, ebenso Namen, die ein Werkzeug oder eine Plattform vorgibt, etwa `.github` oder
`Dockerfile`. Bestehende Namen bleiben; benenne eine Datei nur aus einem eigenen Grund um, denn
Umbenennen bricht Links.

## Why

ASCII ohne Leerzeichen funktioniert in jeder Shell, jeder URL und auf jedem Dateisystem, und ein
Stil macht Dateien leicht zu finden und zu tippen.

## Example

Die Schule schreibt ihr Handbuch auf Deutsch und nennt seine Seiten `stundenplan-export.md` und
`pruefungsplan.md`, nicht `Stundenplan Export.md` oder `prüfungsplan.md`; ihr Skript heißt
`export_timetable.py`, und die mitgelieferte Schrift behält ihren Namen `Inter-Regular.ttf`.
