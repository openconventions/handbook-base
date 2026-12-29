+++
rule = "DEP-2"
+++

- The kit's Renovate preset follows the table: `schedule:{{update_schedule}}` (weekly means Monday
  before 4 am in the preset's time zone), `"minimumReleaseAge": "{{min_release_days}} days"` for
  every source, routine updates grouped and merged by themselves.
- What Renovate cannot date comes in a pull request of its own, "updates without a release date",
  and is merged by hand: images outside Docker Hub, tags without a version such as `latest`,
  commits, and an action whose tag now points elsewhere. An action pinned with its full version,
  such as `# v4.2.1`, gets dated updates; one with
  `# v4` gets only such moved tags and majors. A tag on Docker Hub that is pushed again more often
  than the waiting time lasts gets no update of its digest, because each push starts the time anew.
- Renovate opens security pull requests for the packages of programming languages, not for container
  images and not for nixpkgs. A fixed image is a routine update for it and waits like one. For a
  moving tag without a digest, such as `postgres:18`, it proposes no fix at all: the host keeps the
  image it once pulled, with every flaw found since, and nothing shows it.
- Three remedies help, alone or together; none is required. The full version, such as `app:4.2.1`,
  brings the application's own releases, but not a rebuild of the same version on a repaired base. A
  digest behind the tag, such as `postgres:18@sha256:…`, brings rebuilds too, unless the tag is
  pushed again more often than the waiting time lasts. A fixed routine (`{{update_schedule}}`) pulls
  the images, compares them with those the containers run and replaces what is older. An urgent fix
  waits for none of them: the publisher's notice starts the update.
- A flake input that follows a branch, such as nixpkgs, moves only with the lockfile maintenance. It
  runs monthly, and weekly with the kit's `renovate.json` for the kind `infra`.
- A repository that steers live systems switches automatic merging off for everything, with a
  package rule for `"*"` that sets `"automerge": false`. The kit's `renovate.json` has it for the
  kind `infra`; a repository of another kind that steers one adds it. Where only one update needs
  work by hand, such as a `vendorHash` or `cargoHash` in `flake.nix`, it does so for that one only
  and keeps the CI run.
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
