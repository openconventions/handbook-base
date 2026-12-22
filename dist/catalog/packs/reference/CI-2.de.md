+++
rule = "CI-2"
+++

In GitHub Actions setzt ein Workflow oben `permissions: contents: read`, an jedem Job
`timeout-minutes`, `concurrency` mit `cancel-in-progress: true` (bei Releases `false`) und am
Checkout `persist-credentials: false`, und er pinnt Actions auf den 40-stelligen SHA, mit der
Version im Kommentar dahinter. Seine Werkzeuge holt er über `nix develop` aus der Flake des
Repositorys. Kein Workflow nutzt `pull_request_target`, das fremden Code mit den Rechten des
Repositorys ausführt.

Ein späterer Schritt, der Zugriff auf Git braucht, etwa `git fetch --tags` im Release, bekommt das
Token und `gh` als Credential-Helper nur über sein eigenes `env:`; `GH_TOKEN` allein wertet Git
nicht aus:

```yaml
env:
  GH_TOKEN: ${{ github.token }}
  GIT_CONFIG_COUNT: "1"
  GIT_CONFIG_KEY_0: credential.helper
  GIT_CONFIG_VALUE_0: "!gh auth git-credential"
```
