+++
rule = "CODE-9"
+++

Wo das Handbuch die Flake des Kits behält, ist die Umgebung eine Nix-Flake, auch für ein Repository,
das nur eine Sprache braucht: eine `devShell` für `x86_64-linux` und `aarch64-darwin`, beide in
`flake.nix` genannt, nixpkgs als `github:NixOS/nixpkgs/<branch>`, nie als Kanal-Tarball, und
`flake.lock` committet. Ein Repository, das nur unter Linux Sinn ergibt, nennt nur `x86_64-linux`.

- Die Dev-Shell enthält Python mit `jsonschema` und `pyyaml`, die `handbook.py` und die Prüfungen
  des Kits brauchen, und ihre `shellHook` schaltet die Hooks in `.githooks/` ein (GIT-1).
- Betreten wird sie mit `nix develop` oder mit direnv und einer committeten `.envrc` mit
  `use flake`; die CI ruft das Prüftor über `nix develop --command` auf. Außer Git, Nix und, für
  Dienste und ausgelieferte Images, Docker wird auf dem Rechner nichts vorausgesetzt.
- Skripte beginnen mit `#!/usr/bin/env bash` und nutzen GNU-Eigenheiten, etwa `sed -i` ohne Suffix,
  nur, wenn sie in der Dev-Shell laufen.
- Ein Image nennt seine Zielplattform, etwa `docker build --platform linux/amd64`, und
  `.gitattributes` enthält `* text=auto eol=lf`.
