+++
rule = "CI-2"
+++

Workflows run on Ubuntu runners and take their tools from the repository's flake, where it has one,
through `nix develop`. No workflow uses `pull_request_target`, which runs foreign code with the
rights of the repository. A later step that needs Git or GitHub access, such as `git fetch --tags`
in a release, gets the token and `gh` as Git's credential helper through `env:` on that step only;
Git does not read `GH_TOKEN` by itself:

```yaml
env:
  GH_TOKEN: ${{ github.token }}
  GIT_CONFIG_COUNT: "1"
  GIT_CONFIG_KEY_0: credential.helper
  GIT_CONFIG_VALUE_0: "!gh auth git-credential"
```
