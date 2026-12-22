+++
rule = "CI-2"
+++

In GitHub Actions, a workflow sets `permissions: contents: read` at the top, `timeout-minutes` on
each job, `concurrency` with `cancel-in-progress: true` (`false` for releases), and
`persist-credentials: false` on the checkout, and it pins actions to the 40-character SHA, with the
version in the comment behind it. It takes its tools from the repository's flake through
`nix develop`. No workflow uses `pull_request_target`, which runs foreign code with the rights of
the repository.

A later step that needs Git access, such as `git fetch --tags` in a release, gets the token and `gh`
as Git's credential helper through `env:` on that step only; Git does not read `GH_TOKEN` by itself:

```yaml
env:
  GH_TOKEN: ${{ github.token }}
  GIT_CONFIG_COUNT: "1"
  GIT_CONFIG_KEY_0: credential.helper
  GIT_CONFIG_VALUE_0: "!gh auth git-credential"
```
