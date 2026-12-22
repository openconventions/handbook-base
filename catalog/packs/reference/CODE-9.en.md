+++
rule = "CODE-9"
+++

Where the handbook keeps the kit's flake, the environment is a Nix flake, also for a repository that
needs only one language: a `devShell` for `x86_64-linux` and `aarch64-darwin`, both named in
`flake.nix`, with nixpkgs as `github:NixOS/nixpkgs/<branch>`, never a channel tarball, and
`flake.lock` committed. A repository that only makes sense on Linux names `x86_64-linux` alone.

- The dev shell has Python with `jsonschema` and `pyyaml`, which `handbook.py` and the checks of the
  kit need, and its `shellHook` turns on the hooks in `.githooks/` (GIT-1).
- Enter it with `nix develop`, or with direnv and a committed `.envrc` with `use flake`; CI runs the
  gate through `nix develop --command`. Besides Git, Nix and, for services and delivered images,
  Docker, nothing is expected on the machine.
- Scripts start with `#!/usr/bin/env bash` and use GNU-only options, such as `sed -i` without a
  suffix, only when they run in the dev shell.
- An image names its target platform, such as `docker build --platform linux/amd64`, and
  `.gitattributes` holds `* text=auto eol=lf`.
