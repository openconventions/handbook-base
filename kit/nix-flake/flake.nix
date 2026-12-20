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
            # PyYAML for the checks of the kit that read workflows (update-gate).
            (pkgs.python3.withPackages (ps: [ ps.pyyaml ]))
          ];
          # The Git hooks of the handbook release (rules GIT-1, GIT-2), once they are in this checkout;
          # Git shares the setting with every worktree of the repository.
          shellHook = ''
            if [ -d .githooks ]; then git config core.hooksPath .githooks; fi
          '';
        };
      });
    };
}
