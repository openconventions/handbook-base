+++
rule = "SEC-1"
+++

Die `.claude/settings.json` des Kits sperrt den eigenen Werkzeugen von Claude Code `.env`-Dateien
und Schlüssel und das Entschlüsseln mit `sops` oder `age`; für eine Shell, andere Programme oder
KI-Agenten gilt sie nicht. Ein Repository mit eigener Einstellungsdatei ergänzt die Regeln des Kits
dort von Hand.
