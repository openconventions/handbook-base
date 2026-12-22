+++
rule = "DEP-2"
+++

- The kit's Renovate preset follows the table: `schedule:{{update_schedule}}` (weekly means Monday
  before 4 am in the preset's time zone), `"minimumReleaseAge": "{{min_release_days}} days"`,
  routine updates grouped and merged by themselves.
- A repository that steers live systems switches automatic merging off for everything, with a
  package rule for `"*"` that sets `"automerge": false`. Where only one update needs work by hand,
  such as a `vendorHash` or `cargoHash` in `flake.nix`, it does so for that one only and keeps the
  CI run.
- The preset never proposes majors of the runtimes in `manual_runtimes`, such as Node.js, not even
  after a tick in the Dependency Dashboard: the version in Dockerfiles, `engines` and `@types/node`
  moves by hand together with the one in the flake (CODE-9).
- With `rebase_when = "conflicted"`, a branch was checked against the main branch of its last push,
  not of the merge; that is accepted to save CI runs, because the next run of the gate shows a
  break.
- The organisation's own releases come before all other pull requests, also when the limit of open
  ones is reached.
- The skill `dependency-maintenance` of the kit describes the run in which someone works through
  what Renovate does not merge.
