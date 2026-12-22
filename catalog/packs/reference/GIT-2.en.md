+++
rule = "GIT-2"
+++

A repository that takes no commits directly on `main` sets `git config handbook.protectMain true` in
the `shellHook` of its flake; the hook `pre-commit` of the kit then refuses them.
