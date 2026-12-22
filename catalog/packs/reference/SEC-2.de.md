+++
rule = "SEC-2"
+++

Der Nix-Store zählt zu den Speichern, die andere Nutzer eines Rechners lesen können: Kein Secret,
keine Personendaten, kein Laufzeitzustand, keine Sicherung und kein Abzug kommen in eine Derivation
oder einen Flake-Input, auch nicht als lokaler Pfad.
