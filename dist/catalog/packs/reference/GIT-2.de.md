+++
rule = "GIT-2"
+++

Ein Repository, das Commits direkt auf `main` verbietet, setzt in der `shellHook` seiner Flake `git
config handbook.protectMain true`; der Hook `pre-commit` des Kits lehnt sie dann ab.
