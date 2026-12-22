+++
rule = "SEC-2"
+++

The Nix store counts among the stores that other users of a machine can read: no secret, personal
data, runtime state, backup or dump goes into a derivation or a flake input, also not as a local
path.
