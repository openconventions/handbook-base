+++
rule = "SEC-4"
+++

A folder outside the repository also stays out of the Nix store. If `{{private_dir}}` lies inside,
the source filter of the flake leaves it out.
