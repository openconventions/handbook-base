# 🌍 Translations of the catalogue

The catalogue is canonical in English; every other language is a translation of it
([rules](../spec/rules.md#translations)). This page records the choices of each translation, so
that new rules read like the existing ones and an organisation knows what to change in its own
translations (`translations/<lang>/` of its handbook repository) when its house style differs.

## 🌍 German (`de`)

- **People**: the generic masculine ("Nutzer", "Mitarbeiter", "der Operator"), without gender
  characters.
- **Address**: the rule texts address the reader informally ("du"), with the imperative without a
  final "-e" ("Prüf", "Schreib", "Halte … fest"). An organisation whose house style is the formal
  "Sie" translates the rules it shows to people in its own translations.
- **Short lines and titles** are descriptive statements, not instructions: "Das Ergebnis jedes
  Laufs wird geprüft", not "Prüf das Ergebnis".
- **Parameter values** in titles and short lines stand with their name, such as "nach
  `ci_runs = releases-and-updates`", because the values are English identifiers that do not fit
  into a German sentence.
- **Changelog categories** of REL-2 are those of Keep a Changelog in German: Migration,
  Hinzugefügt, Geändert, Veraltet, Entfernt, Behoben, Sicherheit; `### Migration` keeps its name,
  and the tools also take it after one emoji.

| English | German |
| --- | --- |
| agent | KI-Agent |
| amendment | Ergänzung |
| check gate | Prüftor |
| declaration (`repository.toml`) | Deklaration (`repository.toml`) |
| deviation | Abweichung |
| exception | Ausnahme |
| explanation | Erklärung, begründete Abweichung |
| instruction (of the operator) | Anweisung |
| operator | Operator |
| pull request | Pull-Request |
| repository, repositories | Repository, Repositorys |
| update service | Update-Dienst |
