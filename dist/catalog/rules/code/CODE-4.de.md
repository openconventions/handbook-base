+++
id = "CODE-4"
revision = 1
title = "Fehler werden nie verschluckt"
short = "Fehler werden behandelt oder mit Kontext weitergegeben, nie verschluckt; ein Fehlschlag ist nie ein Erfolg."
+++

## Rule

Behandle einen Fehler oder gib ihn mit Kontext weiter; verschluck ihn nie. Schreib kein leeres
`catch` und übergeh kein Fehlerergebnis, das etwas bedeutet. Melde eine fehlgeschlagene Aktion nie
als Erfolg, weder in der Oberfläche noch im Log, im Exit-Code oder in einer Übergabe.

## Why

Ein verschluckter Fehler taucht später an einer Stelle auf, die nichts mit seiner Ursache zu tun
hat. Eine falsche Erfolgsmeldung kostet genau das Vertrauen, für das sie da ist, und Menschen
arbeiten mit einem Ergebnis weiter, das es nicht gibt.

## Example

```go
data, err := os.ReadFile(path)
if err != nil {
    return fmt.Errorf("read config %s: %w", path, err)
}
```

Ein Backup-Job, dessen Upload fehlschlägt, endet mit einem Exit-Code ungleich null und nennt die
Datei, die fehlschlug, statt „fertig“ zu loggen.
