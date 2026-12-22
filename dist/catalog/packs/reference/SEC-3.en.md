+++
rule = "SEC-3"
+++

People read private repositories with an SSH key of their own, or after `gh auth setup-git`, so that
Git and vendir use the `gh` login over HTTPS; Renovate reads them as its GitHub App (DEP-3). A flake
input from a private repository counts as access that the build needs.
