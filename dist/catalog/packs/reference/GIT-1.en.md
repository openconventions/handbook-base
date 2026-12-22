+++
rule = "GIT-1"
+++

The hook `commit-msg` of the kit, linked into `.githooks/`, checks the first line. It learns a
repository's own types from a line in the `shellHook` of the flake, such as `git config
handbook.commitTypes "content design"`, and lets the lines through that Git writes itself for
merges, reverts and fixups. Renovate writes its commits and pull requests in the same form through
`:semanticCommits` of the preset.
