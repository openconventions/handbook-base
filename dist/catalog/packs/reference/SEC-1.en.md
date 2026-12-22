+++
rule = "SEC-1"
+++

The kit's `.claude/settings.json` denies Claude Code's own tools `.env` files and keys, and
decrypting with `sops` or `age`; it covers neither a shell nor other programs or agents. A
repository that keeps a settings file of its own adds the kit's rules to it by hand.
