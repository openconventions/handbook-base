+++
rule = "SEC-1"
+++

Secrets that belong into a repository, such as those of a host, are encrypted with SOPS: builds,
checks and CI read only the encrypted form, only the target holds the key, and agents never decrypt.

The kit's `.claude/settings.json` denies Claude Code's own tools `.env` files and keys, except
templates such as `.env.example`, the private keys in `~/.ssh/` and those of SOPS, and decrypting
with `sops` or `age`; the SSH configuration and public keys stay readable, except in `~/.ssh/` one
with a suffix in its name, such as `id_ed25519_work.pub`. It covers neither a shell nor other
programs or agents. In a repository of the kind `infra` it also asks before `ssh`, `scp` and
`rsync`: a guard rail against a slip, no boundary. The kit's `.gitignore` keeps `.env` files out of
Git. A repository that keeps a settings file of its own adds the kit's rules to it by hand.
