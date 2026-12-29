+++
rule = "SEC-1"
+++

Geheimnisse, die in ein Repository gehören, etwa die eines Hosts, sind mit SOPS verschlüsselt:
Builds, Prüfungen und CI lesen nur die verschlüsselte Form, den Schlüssel hat nur das Ziel, und
KI-Agenten entschlüsseln nie.

Die `.claude/settings.json` des Kits sperrt den eigenen Werkzeugen von Claude Code `.env`-Dateien
und Schlüssel, außer Vorlagen wie `.env.example`, die privaten Schlüssel in `~/.ssh/` und die von
SOPS sowie das Entschlüsseln mit `sops` oder `age`; die SSH-Konfiguration und öffentliche Schlüssel
bleiben lesbar, außer in `~/.ssh/` einem mit Zusatz im Namen, etwa `id_ed25519_work.pub`. Für eine
Shell, andere Programme oder KI-Agenten gilt sie nicht. In einem Repository der Art `infra` fragt
sie außerdem vor `ssh`, `scp` und `rsync` nach: eine Leitplanke gegen Versehen, keine Grenze. Die
`.gitignore` des Kits hält `.env`-Dateien aus Git heraus. Ein Repository mit eigener
Einstellungsdatei ergänzt die Regeln des Kits dort von Hand.
