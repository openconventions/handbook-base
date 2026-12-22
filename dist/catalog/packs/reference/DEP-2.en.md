+++
rule = "DEP-2"
+++

- The preset never proposes majors of the runtimes in `manual_runtimes`, such as Node.js, not even
  after a tick in the Dependency Dashboard: the version in Dockerfiles, `engines` and `@types/node`
  moves by hand together with the one in the flake (CODE-9).
- Where an update needs work by hand, such as a `vendorHash` or `cargoHash` in `flake.nix`, the
  repository sets `"automerge": false` for it in its `renovate.json` and keeps the CI run.
- With `rebase_when = "conflicted"`, a branch was checked against the main branch of its last push,
  not of the merge; that is accepted to save CI runs, because the next run of the gate shows a
  break.
- The organisation's own releases come before all other pull requests, also when the limit of open
  ones is reached.
