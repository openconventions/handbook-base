{
  description = "Development shell";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      # The systems the repository's tools are tested on (rule CODE-9); add the ones you use.
      systems = [
        "x86_64-linux"
        "aarch64-darwin"
      ];
      forAll = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAll (pkgs: {
        default = pkgs.mkShell {
          packages = [
            pkgs.git
            # Vendored releases: vendir sync, and their offline check (rule CODE-8).
            pkgs.vendir
            # jsonschema for handbook.py (apply, audit) and PyYAML for the checks of the kit that read
            # workflows (update-gate).
            (pkgs.python3.withPackages (ps: [
              ps.jsonschema
              ps.pyyaml
            ]))
            # The licence check: reuse lint, and reuse download for a missing text.
            pkgs.reuse
          ];
          # The Git hooks of the handbook release (rules GIT-1, GIT-2), once they are in this checkout.
          # Git shares the setting with every worktree of the repository, so a path that is set already
          # stays: another branch may still have its hooks elsewhere.
          shellHook = ''
            if [ -d .githooks ] && ! git config --local --get core.hooksPath >/dev/null; then
              git config core.hooksPath .githooks
            fi
          '';
        };
      });
    };
}
