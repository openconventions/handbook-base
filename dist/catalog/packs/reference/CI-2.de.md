+++
rule = "CI-2"
+++

Workflows laufen auf Ubuntu-Runnern und holen ihre Werkzeuge über `nix develop` aus der Flake des
Repositorys, wo es eine hat. Kein Workflow nutzt `pull_request_target`, das fremden Code mit den
Rechten des Repositorys ausführt. Ein späterer Schritt, der Zugriff auf Git oder GitHub braucht,
etwa `git fetch --tags` im Release, bekommt das Token und `gh` als Credential-Helper nur über sein
eigenes `env:`; `GH_TOKEN` allein wertet Git nicht aus:

```yaml
env:
  GH_TOKEN: ${{ github.token }}
  GIT_CONFIG_COUNT: "1"
  GIT_CONFIG_KEY_0: credential.helper
  GIT_CONFIG_VALUE_0: "!gh auth git-credential"
```
