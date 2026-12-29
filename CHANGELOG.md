# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.11.0] - 2026-12-29

Security in daily operation: updates that nobody proposes, backups that count, and what to do when a
host or a key is compromised. It follows 0.10.0 so soon because a check of the kit reported as
passed what it had not looked at.

### Migration

- **Gates that audit a copy without `.git`.** `no-secret-files` never looked at anything there, nor
  in a copy in an ignored folder, and the audit reported it as passed. It is now skipped, and
  `audit --strict` warns; the gate still passes. Let it audit the repository itself
  ([how](https://github.com/openconventions/handbook-base/blob/v0.11.0/docs/reference-tool.md#gates-that-check-a-copy)).
- **A `.git` that leads to no repository**, such as an empty one or the file of a linked worktree in
  a container, is now always an error of `no-secret-files`; before, some passed. Repair it, or leave
  it out of the copy.
- **Repositories of the kind `infra`.** `apply` changes no file that exists. Add
  `"lockFileMaintenance": {"schedule": ["* 0-3 * * 1"]}` to `renovate.json`, and to the
  `permissions` of `.claude/settings.json`
  `"ask": ["Bash(ssh *)", "Bash(scp *)", "Bash(rsync *)"]`. No check asks for either.
- **Security fixes (DEP-2).** Look for images with a moving tag and no digest, such as
  `postgres:18`: no pull request ever comes for their fixes. The full version brings the releases of
  the application, a digest behind the tag (`postgres:18@sha256:…`) also rebuilds, and a fixed
  routine that pulls and compares does without either. None of them is required.
- **Backups (ENV-4).** Check that one copy is out of reach of the host, when a restore was last
  rehearsed, and that a missing backup raises an alert.
- **Repositories `infra` (ENV-2, pack `reference`).** Compare `docs/security.md`, the user IDs of
  login accounts and the sockets without a login with the text. An account that shares its ID with a
  container's user can get another one, or the container runs as another user; a repository that
  does neither says why.
- **Renovate that you run yourself** should be 44.61.3 or later (the command-line tool and the image
  `renovate/renovate`), Mend Renovate CE and EE 15.5.0, not 44.20 as the notes of 0.10.0 say: in an
  older one, the box that rebases a pull request also skips the waiting time for new releases
  ([GHSA-2frq-pm48-6j4h](https://github.com/renovatebot/renovate/security/advisories/GHSA-2frq-pm48-6j4h)).
- Only an explanation or exception of DEP-2 or ENV-4 that records a `revision` asks for a review.

### Added

- A check of the kit may say `git = true`: the audit skips it for a folder that is no Git working
  tree, or that a repository above ignores, and says so.
- `renovate-config` runs the lock file maintenance weekly instead of monthly for the kind `infra`,
  because a flake input that follows a branch, such as nixpkgs, gets its security fixes only there.
- `claude-settings` asks before `ssh`, `scp` and `rsync` in a repository of the kind `infra`.
- ENV-2 has a text of the pack `reference`: the layout of a repository `infra` with NixOS hosts and
  Compose projects, and the names of its containers and data folders. An organisation that does it
  another way says so in its amendment.
- ENV-2, pack `reference`: what `docs/security.md` of a repository `infra` covers (a compromised
  host, a compromised key, an operator who leaves), user IDs of people and containers, and sockets
  that take commands without a login.

### Changed

- DEP-2 (revision 2): the fix of a flaw that is critical or already exploited, in something
  reachable from the internet, runs in production within three days, every other one with the next
  routine updates. Someone subscribes to the security notices of what the update service has no
  database for, such as images. The text of the pack `reference` says what Renovate does not see.
- ENV-4 (revision 4): one copy of a backup is out of reach of its host, restoring is rehearsed once
  a year, and a backup that does not happen raises an alert.
- `hooks-path` notes when there is no Git repository to ask for `core.hooksPath`.

### Security

- `no-secret-files` read as passed where it could not look at anything, so a gate on a copy without
  `.git` seemed to check for committed keys and did not.

## [0.10.0] - 2026-12-28

What a review of the whole repository found.

### Migration

- **Workflows.** `workflow-pins` now reports as errors what it passed before: the trigger
  `pull_request_target`, `permissions: write-all`, a `docker://` image without its digest, and
  unpinned actions in `.github/actions/`. `update-gate` no longer takes a `pull_request` trigger for
  the gate that updates do not start, such as one for `release/**` or for labels.
- **Private keys.** `no-secret-files` finds keys under more names, also those that only the index
  still holds. Treat each one as leaked. A key made up for a test is only a note when it lies below
  a test folder and its name does not say that it is a key.
- **Updates without a release date.** The Renovate preset merges only what it can date. Images
  outside Docker Hub, tags such as `latest`, commits and moved tags of actions come in a pull request
  of their own and wait for someone. Write the full version behind the commit of an action, such as
  `# v4.2.1`, so that its updates have a date. Renovate that you run yourself should be 44.20 or
  later; an older one does not let a new digest wait.
- **Repositories of the kind `infra`.** `apply` changes no `renovate.json` that exists. Add
  `{"matchPackageNames": ["*"], "automerge": false}` to its `packageRules`; `renovate-pin` warns
  until then. Deselecting the check, or explaining DEP-2 with `checks = ["renovate-pin"]`, ends the
  warning.
- **Handbook in one repository.** Where the release lies in `dist/handbook/`, correct the path in
  `renovate.json` to `//dist/handbook/kit/renovate-preset/default`. Until now Renovate found no preset
  there and proposed nothing. `renovate-pin` names the right line.
- **Claude Code.** `apply` changes no `.claude/settings.json` that exists. The audit names the rules
  it lacks; add them by hand.
- **Vendored releases.** `external-releases` warns about a Git source at a release tag without a
  `manifest.json`, and about a folder that `vendir.yml` names and that is missing. If the source makes
  no such releases, name `manifest.json` in its `excludePaths`.

### Added

- A target of a kit component may say `kind = ["infra"]` and then takes the place of the target for
  every kind.
- The option `release_dir`: the folder of the built handbook release in its repository, where the
  update service fetches the preset.
- `renovate-config` switches automatic merging off for the kind `infra`, whose repositories steer live
  systems, and `renovate-pin` warns when it is on there.

### Changed

- The Renovate preset waits `min_release_days` for the releases of every source, not only of five
  package registries. Security fixes still do not wait.
- The scaffold `scripts/check` also runs `apply --check` and the audit, so the checks of the kit are
  part of the gate. Repositories that have a `scripts/check` keep theirs.
- The settings for Claude Code deny the private keys in `~/.ssh/`, those of SOPS in
  `~/Library/Application Support/`, more key files, and decrypting with options before the command.
  Rules such as `Read(**/*.pem)` reach only the folder where Claude Code starts. The SSH
  configuration and public keys such as `id_ed25519.pub` stay readable.
- `renovate-pin` and `update-gate` find the configuration of Renovate in every place that Renovate
  reads, such as `.github/renovate.json`.
- `update` names the source, and the commit before it runs the tool of the new release; the
  documentation says that it does.
- The skill `dependency-maintenance` merges only the commit that was checked.

### Fixed

- `renovate.json` named a preset that does not exist where the handbook is built into
  `dist/handbook/`.
- A vendored release that lost its `manifest.json` passed the scaffold `scripts/check` and
  `external-releases`.
- `kit.json` listed the default of an option that follows a parameter without following it.
- The hook `commit-msg` refused `Reapply "…"`, which Git writes when a revert is reverted.
- A vendored `manifest.json` that is not UTF-8 ended the whole audit, and so did any file that is
  nested too deeply.
- `build --check` passed a lost executable bit and a file that is a link.
- The specification said that an amendment can widen the scope of a rule.

### Security

- `update-gate` took a workflow on `pull_request_target` for the gate. It tests the main branch, not
  the update, so every update would have merged itself.
- A link to a pipe or a device in an audited repository no longer stops the audit.
- `update` passes the address of the source to Git so that it can never be read as an option.

## [0.9.0] - 2026-12-23

What two trial adoptions, an invented garden club by hand and an invented studio with an agent, and
two reviews before the publication found.

### Migration

- **Packs.** DOC-4 belongs to the pack `agents` now, and SEC-3, DOC-9 and REPO-5 to `software`. A
  handbook with these packs keeps them all; one without loses rules that did not concern it. An own
  amendment or deviation of a rule that goes has to go too.
- **Check of vendored releases.** `external-releases` came with the pack `reference` and now comes
  with `software`. A changed file in `external/` is then a finding of the audit.
- **Placeholders.** The audit warns about a licence text that `init` left as a placeholder.

### Added

- The page of a rule and the agents' core show an exception and when it counts, as they show an
  explanation. Before, a member read a ban that the organisation had lifted for a repository.
- The overview of the built handbook explains `MUST`, `SHOULD` and `MAY`.
- `init-repository` warns when a public repository would get a private handbook, and the skill says
  what to do instead.
- The quick start shows an own rule, the way without vendir to the end and a whole update; the skill
  shows a check gate and Claude Code without the pack `reference`.

### Changed

- An own rule of a family from the catalogue, such as `X-SEC-1`, may belong to any adopted pack.
- The packs for everyone name only rules that are in the handbook, never one of a pack left out.
- The skill `dependency-maintenance` takes only pull requests of the organisation's own update
  service, never one from a fork that is named like them.
- The whole kit is under CC0-1.0, as its documentation says; the built release named Apache-2.0 for
  two components.

### Fixed

- The quick start copied handbook-base from a path that did not exist, and the skill called
  `ds.py init` with a wrong option.
- A name such as "Chess Club e. V." no longer ends a sentence with two full stops.
- The finding of an explained check names the rule instead of "None".

### Security

- `apply` copies no licence text through a symbolic link of a vendored release, `init-repository`
  neither, `build` reads none that points out of the handbook, and `init-repository` writes nothing
  through a linked folder.
- A pattern of many `*` in a `REUSE.toml` and a nested `if` in a workflow no longer stall the audit.

## [0.8.0] - 2026-12-23

A last check before the publication: does every sentence hold, and can the project stand behind it?

### Migration

- **User data.** `agent_user_data` is now `never` unless the handbook sets it. To allow an agent to
  read real user data on an explicit instruction, set `agent_user_data = "on-instruction"`.
- **Agents' rights.** The audit now reports an error where a repository gives agents a right that the
  handbook sets to `never`, also with an exception. The rule has said so since 0.7.2.
- **Research data.** The pack `research-data` is gone; remove it from `packs`. Entries about its
  rules, and about REPO-4, become notes. A handbook from 1.0 on that had the pack needs a new major
  version, because its area `data` goes.

### Added

- AGT-4 (revision 6): the value `outside-production` of `agent_deploys`. An agent deploys on an
  explicit instruction, but never in production, also not with an exception.
- AGT-4: the parameter `agent_exceptions`. With `none`, no exception gives agents more rights in a
  single repository than the handbook does, and `check` warns about one for AGT-4.
- WORK-3 (revision 4): a person stays responsible for what is taken over, also where an agent wrote
  or reviewed it.
- OSS-2 (revision 3): the contributing guide says whether changes written with AI are welcome and
  what is expected of them.
- UI-1 names alternative texts and the accessible names of links, buttons and fields.
- PUB-2, PUB-3, the README and the specification say that the rules are no legal advice.

### Changed

- PUB-1 (revision 5): a person releases what is published; an agent may then carry out the step on
  their instruction. The text could be read as forbidding what AGT-4 allows.
- The pack `governance` says that no organisation has tried it yet.
- Reasons that claimed more than we can show are worded more carefully (AGT-4, SEC-1, DOC-4, ENV-3,
  UI-1), such as which accessibility problems are the most frequent and that everything an agent
  reads goes to a provider, which is not so for a model on own machines.

### Removed

- The pack `research-data` with DATA-1 and DATA-2: no organisation had tried it.
- The text of REPO-4, which was retired in 0.4.0.

## [0.7.2] - 2026-12-22

### Changed

- AGT-4 (revision 5): where the organisation set `never` for deployments or user data, no repository
  loosens it, not even with an exception. The text said both before.

## [0.7.1] - 2026-12-22

### Fixed

- `apply` removes links into the vendored handbook whose file the release no longer ships, such as a
  skill with a new name. Until now only the audit named them.
- `apply` also replaces an old link `.editorconfig` by a copy where the component does not apply to
  the kind of the repository.
- The check `no-secret-files` no longer fails in a build sandbox without Git, such as the one of
  `nix flake check`: a copy without `.git` holds nothing that would be committed.
- The skill `dependency-maintenance` ticks a box on Renovate's dashboard only when the task asks for
  it.

## [0.7.0] - 2026-12-22

The last larger change before the publication: clearer names, a pack of its own for work with AI
agents, ready pages, and a self-audit that really runs the checks.

### Migration

- **`handbook.toml`.** Replace the table `[release]` by one line above the first table,
  `release = "<owner>/<repository>"`. Remove `strict` from `[kit]`: `update-gate` and
  `workflow-pins` report errors by themselves now. Remove `max_words` from `[settings.core]`. The
  tool names each of these places.
- **Packs.** The rules PRE and AGT moved from `core` into the pack `agents`; add it to `packs`. The
  pack `data` is now `research-data`. The IDs stay as they are.
- **Own rules and amendments.** Remove `must_from`, `review_by` and `mappings` from rules, and
  `widen` from amendments; a rule for further repositories is an own rule. Nobody used them.
- **Check workflow.** Remove `check_on` from `[params]` where it only repeats what follows from
  `ci_runs`.
- **Kit.** The component `decision-record` is gone; remove it from `kit.deselect`. A template that
  `apply` copied stays yours. `editorconfig` is now a scaffold: `apply` replaces the link
  `.editorconfig` by a copy of the file it leads to, remove `editorconfig` from `kit.deselect` and
  the parameter `markdown_max_line_length` from `[params]`.
- **Private handbooks.** `audit` now warns when a public repository holds a copy of a private handbook.
  Everyone can read it there.
- **Self-audit.** `audit external/handbook .` in a repository now runs the checks of the kit. Fix
  what it finds, or explain the rule in `repository.toml`.
- **Legend and pages.** The catalogue has a legend for `emoji_style = "guided"` and pages. Delete
  own entries, pages and amendments that say the same.

### Added

- The pack `agents` with the rules for work with AI agents. Organisations that only want rules for
  people leave it out.
- Pages in the catalogue: they come with their pack, and an own page of the same name replaces them.
- The parameters `agent_deploys` and `agent_user_data` (AGT-4): whether agents may deploy or read
  real data of users on an explicit instruction, which is the default, or never.
- The skill `dependency-maintenance` in the pack `reference`, for the pull requests that Renovate
  does not merge by itself.
- Pages about creating a repository, and a legend of emojis for the pages for people.
- Built-in parameters `{{organisation}}`, `{{repositories}}`, `{{licence}}` and `{{copyright}}`.
- `default_when` gives an option of a kit component a default that follows from a parameter.
- `init` writes `scripts/release`, and the release ships `oc_publish.py` for it.
- `audit` warns about a private handbook in a public repository, `update` about rules that leave the
  handbook because their pack is not adopted, and `check` about parameters without effect.
- `audit --verbose` prints the whole conformance report.

### Changed

- **The self-audit runs the checks.** A repository that audits itself with the tool of its vendored
  release skipped every check of the kit and still said "0 errors", even with a private key in the
  repository. The checks now run when the tool belongs to that release.
- The rules name no products any more; the texts of the pack `reference` do. Many rules are shorter.
- New revisions, which existing exceptions and explanations should be checked against: PRE-1, AGT-4,
  AGT-6, SEC-2, SEC-4, WORK-3, DOC-3, REPO-2, CODE-5, ENV-3, ENV-4, GOV-1, GOV-2 and PUB-1. PUB-1
  asks for a second reader only where a mistake is costly; REPO-2 has no limit of length.
- `audit` prints only errors, warnings and one line with their number.
- `apply` copies a file where the system allows no symbolic links; such a copy counts like the link.
- `update` names a sentence of an amendment only when the rule says the same since the new release,
  and says how to update by hand when vendir is missing.
- `init --language de` sets the language of prose to German.
- Hints name `vendir sync --lazy=false`, which also works after a change of the tag.

### Removed

- `kit.strict`, `max_words`, `markdown_max_line_length`, `must_from`, `review_by`, `mappings`,
  `widen` and the kit component `decision-record`.

### Fixed

- A file that is not UTF-8 is a finding, no longer a crash.
- The quick start works as written, also without vendir and without an agent.

## [0.6.0] - 2026-12-22

Release notes of private repositories stay private, Git hooks run again, and an update shows which
duties a shorter text may lose.

### Migration

- **The tool for this update.** Start it with the tool of this release, `python3
  <handbook-base>/dist/tools/handbook.py update .` in the handbook repository. The vendored tool of
  0.5.0 would do the comparison, and it advises deleting amendments that are stricter than the rule.
- **Public repositories.** Add `"fetchChangeLogs": "off"` to every `renovate.json` in a public
  repository, also in those that do not follow the handbook, such as the organisation's profile.
  Renovate copies the release notes of its sources into pull requests, so notes of a private handbook
  or brand became public there. Look at the open and closed pull requests of these repositories, too:
  what stands there stays until someone removes it. New repositories get the setting from the kit,
  and `renovate-pin` warns about a public repository without it.
- **Git hooks.** Copy the `shellHook` of `kit/nix-flake/flake.nix` into the `flake.nix` of every
  repository; `apply` never changes it. The old one left a `core.hooksPath` whose folder is gone, as
  after an update that moved the hooks, and then Git runs no hook and says nothing.
  `git config core.hooksPath .githooks` repairs one repository at once.
- **Shorter amendments.** Before you delete a sentence that `update` names, check that a `MUST` rule
  still asks for the same. A duty gets lost when the text that remains is milder ("only on
  instruction" instead of "not even on instruction") or belongs to a `SHOULD` rule. This happened in
  every handbook moved so far, and only a review found it: let someone compare the `MUST` duties
  before and after in a table.
- DOC-3 and REPO-2 let public repositories follow the emoji style; an organisation with
  `emoji_style = "guided"` that wants them plain says so in its amendment of DOC-3, or sets
  `emoji_style = "none"` in `repository.toml` of such a repository. An amendment that already allowed
  emojis there goes.
- DEP-1, DOC-3 and REPO-2 have a new revision; review the exceptions and explanations that name an
  older one. None of them is a `MUST` rule.

### Added

- `renovate-config` delivers a `renovate.json` with `"fetchChangeLogs": "off"` into public
  repositories; DEP-1 and its text of the pack `reference` say so. `renovate-pin` warns when a public
  repository does not set `fetchChangeLogs`; where every source is public, `"pr"` says that this is
  intended.
- A target of a kit component may name a `visibility`, so that public and private repositories get
  another file at the same path (`spec/kit.md`).
- `update` prints the sentences of an amendment that the rule or a text of a pack now seems to say,
  no longer only their number, and says how many are too short to compare. For a `MUST` rule this is
  a warning, because the same words may ask for less.
- The audit says in its summary and in a note how many checks of the kit did not run, as in every
  self-audit with the vendored release (`checks_not_run` in the JSON report).
- `hooks-path` warns about a `core.hooksPath` that names a missing folder.
- `init` and `init-repository` write `lazy: true` for a Git source in `vendir.yml`, and CODE-8 and its
  text of the pack `reference` say so: an update no longer fails on another source that the update
  service cannot read. An existing repository adds the line to its Git sources and runs `vendir sync`
  once with access to all of them. An edited copy, which the checks find as before, needs `vendir sync
  --lazy=false`.

### Changed

- DOC-3 (revision 2): the emoji style covers public repositories too; agent files, the texts of rules
  and legal texts stay without emojis. An emoji in a heading changes its anchor. REPO-2 (revision 3):
  the description of a public repository may start with an emoji as well.
- The example of AGT-4 no longer has an agent run the deploy script on instruction, which
  contradicted an organisation that never allows it.
- The dev shell of the kit sets `core.hooksPath` to `.githooks` also when it names a folder that no
  worktree has any more. While another worktree still has it, the setting stays, and the shell says
  that the hooks do not run here. It acts only in the root of a worktree.
- `deny-rules` accepts a broader rule in place of a narrower one, such as `Read(**/.env*)`, and no
  longer lists the exemptions with `!` as missing. An exemption that takes a required rule back, such
  as `Read(!**/.env)`, gives a warning.
- Only a major version after an earlier release needs `### Migration`.
- The adoption skill first asks about unfinished work and a planned redesign, says when no design
  system is needed, names what a new brand breaks unnoticed (theme, print, Android notifications,
  fixed addresses of a logo), and leaves out checks that never found anything. It did not get longer.
- The README is shorter and starts with the logo, what this repository is, for whom and how to
  start; its sections follow the order of every repository of the project (decision 0034 of the
  project handbook). The way without an agent moved to
  `docs/quick-start.md`, which the release
  ships.
- The pages in `docs/` have one emoji in the title and in every second-level heading, each with one
  meaning. The links of their headings change, for example `#audit` to `#-audit`; the links in the
  specification follow.
- The logo is vendored from the release of `brand` into `external/brand/`, only for the README; it
  is no part of the release.

### Fixed

- `init` run from the repository of handbook-base copied every text of its `LICENSES/`, also that of
  the project's own logo; it now copies the texts of the release only.
- The audit no longer asks to replace a licence text that equals the one of another vendored release,
  such as the brand's and the design system's text of the same font licence.

### Texts of 0.5.0 that its changelog did not name

The texts of the pack `reference` came with these recommendations. They are advice; an organisation
that works another way says so in its amendment.

- REL-1: a container image carries the OCI labels `org.opencontainers.image.version`, `.revision` and
  `.source`.
- CODE-8: the gate verifies vendored releases with `oc_release.py verify --vendir`.
- CODE-9: the dev shell has Python with `jsonschema` and `pyyaml`; scripts start with
  `#!/usr/bin/env bash`.
- CI-2: no workflow uses `pull_request_target`.
- AGT-5: shared MCP servers live in `.mcp.json`, pinned to a version, with secrets from the
  environment.

## [0.5.0] - 2026-12-22

A short agents' core, texts of the reference setup in the catalogue, and one command for updates
(decision 0033 of the project handbook).

### Migration

- Update with the tool of this release: `python3 <handbook-base>/dist/tools/handbook.py update .` in
  the handbook repository. It names the amendments that the rules now say themselves; delete those,
  and keep the facts of the organisation. No amendment has to go for the update to work. Then raise
  `VERSION`, build, vendor the handbook's own release and run `apply`.
- The agents' core now has only the core rules and says when to read which area file. Read the built
  `agents/handbook.md` once and add a rule that agents of the organisation need in every session with
  `add` in `[settings.core]`; `rules = "all"` keeps a line for every rule. Lower `max_lines`: with the
  packs of a software organisation, the core has about 55 lines.
- The core no longer says that a rule is amended. Give every amendment of a `MUST` rule a `short`:
  without one, a stricter rule shows only in the area file, and `check` warns. On other rules, `short`
  shows only where the rule is in the core; `check --verbose` notes the rest.
- Own rules (`X-…`) below `MUST` leave the core too. `update` names them and the amended `MUST` rules
  that no longer show; mark an own rule that every session needs with `core = true`.
- The texts of the pack `reference` are part of the rules for an organisation that adopted it. Where
  it works another way, its amendment says so. The table of languages with their formatters and
  linters moved from the example of CODE-3 into this pack; an organisation without the pack that
  relied on it takes it over into its amendment of CODE-3.
- Set `manual_runtimes` instead of a rule in every `renovate.json` where Node.js majors move by hand.
- AGT-4, CODE-3, CODE-8, CODE-10, DOC-5, PUB-3, SEC-4 and WORK-1 to WORK-3 have a new revision; review
  the exceptions and explanations that name an older one. None of them asks for more of a `MUST` rule.
- Repositories run `apply` once: it links `.claude/skills`. In `.gitattributes`, add the lines of
  `spec/common/releases.md` (line endings) and run `git add --renormalize .`.
- Own `locales/`: `all_rules` is now `core_rules`; `full_text`, `amended_mark` and `amended_mark_for`
  are gone.

### Added

- The rule field `core` and `[settings.core]` with `rules`, `add` and `remove`: the agents' core has
  a line for every `MUST` rule and every core rule, at most 30 with the packs of a software
  organisation, and first says before which work agents read each area file (`when` in
  `catalog.toml`, for own areas in `[areas]`). A line marks only `MUST`, and no longer repeats that
  a rule is amended.
- Texts of packs, `catalog/packs/<pack>/<ID>.<lang>.md`: what a pack adds to a rule, shown below the
  rule before the organisation's amendment. The pack `reference` says for 17 rules how the setup
  with Nix, vendir, Renovate, GitHub and Claude Code follows them (AGT-3, AGT-5, AGT-8, CI-2, CODE-3,
  CODE-8, CODE-9, DEP-1, DEP-2, GIT-1 to GIT-3, PUB-3, REL-1, SEC-1 to SEC-3).
- `handbook.py update <profile> [<version>]` moves a handbook to another release of handbook-base, with
  `vendir sync` for that release alone, `check` and `build`, and says what changed; it never commits
  and puts the vendored files back when it is aborted.
- `check` warns about an amendment of a `MUST` rule that has a text but no `short`.
- The kit component `claude-skills`: `apply` links `.claude/skills` to the skills folder (AGT-5). A
  target may name a folder of the repository with `link`.
- The audit reports a vendored release whose version is not the one of its tag in `vendir.yml` as an
  error: an update service that cannot read one source changes only the tag, and the old release still
  matches its own manifest. Run `vendir sync`.

### Changed

- AGT-4 revision 3 says what already held: a repository only tightens the level without an exception,
  and an update service is no agent.
- WORK-1 revision 2 (a planning procedure of the repository takes the place of the plan in the chat),
  WORK-2 revision 2 (legal texts and prices are decisions to ask about), WORK-3 revision 2 (the gate
  covers routine updates of the update service).
- SEC-4 revision 3: unless the operator instructs otherwise, an agent diagnoses a live system with
  output without content, and it stops when personal data shows up.
- CODE-3 revision 2 (an own message names the way to fix the cause; the table of languages moved to
  the pack `reference`), CODE-8 revision 3 (files at a fixed address, derived files, never a private
  handbook in a public repository), CODE-10 revision 2 (records kept by law), DOC-5 revision 3
  (intended, observed and planned stay apart), PUB-3 revision 3 (unclear rights wait).
- `check` and `build` print the number of notes; `--verbose` prints them.
- `apply` copies no `scripts/check` where the repository's `check_command` names another gate.
- `external-releases` warns about a release whose manifest has no list `executable`, as before the
  release contract, instead of failing; every hash is still checked.
- The kit's flake has `jsonschema` and `reuse`, which `handbook.py` and the licence check need.

### Fixed

- The kit's flake sets `core.hooksPath` only when the repository has none, since every worktree shares
  it; an existing repository copies the new `shellHook`.
- No warning about another owner for a release named with an npm scope, such as `@example-co/brand`.
- `check --since <old IDs>` no longer calls a later release the first one on the bases.
- `init` and `init-repository` write a `.gitattributes` that keeps the bytes of releases and licence
  texts (common 0.3.0).

## [0.4.0] - 2026-12-21

Less ceremony: MUST rules and errors only where something breaks or harm follows; SHOULD rules are
recommendations with good defaults; REPO-4 retired; BRAND-1 has a place for motion.

### Migration

- An organisation that amended REPO-4 can delete `amend/REPO-4.<lang>.md`, or move its text to the
  rule that now carries the subject: `AGENTS.md` to AGT-1, `repository.toml` and the pinned
  release to AGT-3, the README to DOC-6, licences of public repositories to OSS-1. The amendment,
  explanations, exceptions and `--since` mappings of REPO-4 are notes, never errors, so the update
  needs no major version.

### Changed

- BRAND-1 revision 2: an animated form of the logo drawn in a product's own code, such as a splash
  screen, is allowed where the brand's guidelines allow it, with its shapes from the brand's SVG
  and every colour from the brand's tokens.
- The adoption skill covers an existing brand (old files out of the way before `init --force`, a
  generator of sources, the token split, a name map, every consumer including public partial
  copies, trying a release from `git archive` before the tag) and an existing token set (a name
  map with `null` for names that move into a product), an embedded design system on a separate,
  vendored brand with `out`, Terrazzo built with Nix, and the colours of the web app manifest.
  The placement counts every consumer of a brand (products, an organisation profile, a website,
  documents) and the products with an interface for a design system.
- The skill follows the loosened bases (decision 0032 of the project handbook): only the primary
  logo is required, black and white variants and `deviations` are optional, and missing core
  contents of a design system are warnings.
- The skill's commands take the latest release tag instead of a fixed `v0.1.0`.
- The skill follows the strictness pass of handbook-base: `CHANGELOG.md` and a major version with
  `### Migration` for the first release are recommended, explanations are for lasting departures
  only, a looser parameter fails the audit only for a `MUST` rule, `audit --strict` turns the
  listed warnings into errors, `[kit] strict` takes own checks, a retired rule such as REPO-4 needs
  no major version, and own rules need no `applies_to` or `status`.
- Strictness pass (decision 0032 of the project handbook, applying decision 0017): `MUST` and
  errors stay where something breaks or harm follows; everything else is a recommendation, a
  warning or a note. The specification says so as a principle (`spec/README.md`).
- Deviations: a `SHOULD` rule is a recommendation with a good default; an explanation is
  recommended for a lasting departure, not for every choice (`spec/deviations.md`, AGT-3 revision
  2). In `exceptions.toml`, an exception of a `SHOULD` rule counts (a note), an entry about a `MAY`
  rule or a rule outside the adopted packs is a warning; an explanation of a `MUST` rule stays an
  error.
- A retired rule breaks nothing: its amendments, explanations and exceptions (also expired ones)
  and `--since` mappings to it are notes, which the build and the audit leave out, with the rules
  that replace it in the hint.
- `check` and `build` warn instead of failing about: a missing `CHANGELOG.md` or section for
  `VERSION`; a rule without `## Why`; a title over 80 or a short text over 120 characters, also of
  an amendment; a core over its budget; emojis in own texts that reach the files for agents, in
  those files and in the legend; `kit.deselect` and `[areas]` entries that change nothing, and a
  `kit.strict` entry for a component that is no check or not part of the handbook (a misspelt
  `kit.strict` entry stays an error, since it would silently switch off a gate); a licence on a
  component without own files (`kit.json` lists none for it); a translation of an own rule of
  another revision, which the build skips for the canonical file.
  `--since` warns about missing migration notes and a first release on the bases that is no major
  version, and notes a rule that is gone because it was retired.
- `kit.strict` also takes an own check.
- The reason of a retired own ID needs no full sentence, only text.
- The audit reports a looser parameter as an error only where a `MUST` rule uses it (today
  `git_autonomy` of AGT-4), otherwise as a warning (an error with `--strict`), and an explanation
  of a retired rule as a note.
- Schemas v1, loosened: `applies_to` (default every repository) and `status` (default `active`) of
  a rule are optional; the length limits of a rule's `title` and `short`, an amendment's `short`,
  a component's `description` and an area's title are gone; `check` warns about a long title or
  short text.
- Rules, loosened: CI-1 revision 3 (more triggers need no deviation), CODE-9 revision 2 (a
  repository for one platform names it, no deviation), CODE-11 revision 2 (a correlation ID where
  entries belong together), DOC-2 revision 2 (the navigation line is optional), GIT-2 revision 2
  (`<type>/<short-name>` is the default name of a branch), OSS-1 revision 2 (answer time and
  supported versions only where the project can promise them), OSS-2 revision 2 (a contributing
  guide where contributions are taken, a code of conduct where a community takes part, the issue
  tracker as the default place for questions), PUB-1 revision 3 (re-reading after a pause counts
  as the second reading, no explanation), REL-1 revision 2 (`sha-<commit>` image tags optional),
  REL-2 revision 2 (the summary is optional), REPO-2 revision 2 (about 60 characters is a guide,
  the emoji optional), SEC-1 revision 3 (still `MUST`: agents never read or change files with real
  secrets, and secrets never enter a repository, a log or an agent's context; only the block in an
  agent's tool is now the recommended safeguard instead of part of the `MUST`, and the example
  names `.gitignore` for `.env` files), SEC-3 revision 2 (an account-wide token where the registry
  offers no narrower one needs no deviation).

### Added

- `rules.json` lists the retired IDs (`retired`), so that a repository auditing itself with its
  release notes an explanation of a retired rule; labels `audit_rule_retired` and
  `status_retired_rule`.

### Removed

- REPO-4 is retired, replaced by AGT-1, AGT-3, DOC-6 and OSS-1, which say the same: its base files
  repeated their rules, and a rights notice in every private repository was ceremony. Its ignore
  file follows from SEC-1 and SEC-2, which keep secrets and local data out of version control;
  SEC-1's example names `.gitignore` for `.env` files. In a minor version: a retired rule breaks
  nothing (`spec/releases.md` of common 0.2.1).

## [0.3.0] - 2026-12-21

What the moves of the first organisations asked for: commits in another language than prose,
the gate command per repository, explanations of one aspect of a check, templates of `.env` files,
releases vendored in part, options of the Renovate preset and hosting by a provider.

### Added

- The parameter `commit_language` (DOC-1 revision 2, GIT-1 revision 3), the language of commit
  messages and pull request texts; its default is the value of `prose_language`, so nothing changes
  until a handbook sets it. A parameter's `default` can be another parameter in braces
  (`spec/rules.md`).
- Parameters that describe a repository: a rule declares `per_repository = true`, a repository then
  sets its own value in `repository.toml` without a deviation (a note of the audit), and the audit
  passes it to the checks. `check_command` of CODE-1 and CI-3 is the first, so `update-gate` checks
  a workflow against the repository's own gate command, such as `npm run check` or `nix flake check
  --print-build-logs`; a parameter with `order` cannot be one.
- Aspects of a check: a check declares `aspects` in `component.toml`, marks its findings with
  `aspect`, and an explanation that names `<check>:<aspect>` silences only those findings.
  `update-gate` has the aspects `gate` and `safety`, so `checks = ["update-gate:gate"]` explains a
  gate split into jobs while the findings about secrets and write rights keep their level.
- The check `external-releases` (pack `reference`, CODE-8): every folder in `external/` or filled by
  `vendir.yml` that holds a `manifest.json` matches it, a release vendored in part through
  `includePaths` or `excludePaths` as that part; a folder filled in part without its manifest is a
  note. The successor of own verifiers of vendored releases.
- Options of `renovate-preset`: `rebase_when` (Renovate's `rebaseWhen`, default `auto`) and
  `manual_runtimes` (package names whose majors the service does not propose, default none). A
  templated JSON file takes a list value as JSON in place of `"{{name}}"` (`spec/kit.md`).
- The option `markdown_max_line_length` of `editorconfig` (default `off`).
- The audit warns when the Git source of a vendored release in `vendir.yml` names another owner than
  the release's manifest, such as the old name of a renamed organisation; with `--network` also when
  the platform forwards the source elsewhere.
- `docs/translations.md`: the choices of the German translation and its terms.

### Changed

- PRE-1 (revision 3): a repository records why it leaves a `SHOULD` rule as an explanation in its
  `repository.toml`, as AGT-3 and the audit have it, no longer in `AGENTS.md`.
- SEC-1 (revision 2) and the components `no-secret-files`, `claude-settings` and `gitignore` share
  one list of templates with placeholders: `.env.example`, `.env.*.example`, `.env.sample` and
  `.env.template`.
- ENV-2, ENV-3, ENV-4 and DEP-3 (revision 2): where a provider runs the hosts or the update service,
  its records take the place of the organisation's repository, and the repository that deploys the
  service names the provider, what it runs and how changes are asked for.
- CI-1 (revision 2): a repository that deploys from its main branch may run its deployment jobs on
  every push to it, also with `ci_runs = "releases-and-updates"`.
- PUB-1 and PUB-3 (revision 2): an organisation of one person reads again after a pause or asks
  someone outside and records that as an explanation; for work on behalf of a client, the client's
  acceptance can be the second reading, and the client is responsible for its legal notices and
  supplies its material.
- CODE-1 and CI-3 (revision 2): a repository whose gate has another name sets `check_command` in
  its declaration. CODE-8 (revision 2): a repository may vendor a selection of a release that the
  record of its origin names.
- AGT-4 (revision 2) says that an explicit instruction allows a further Git step for that task,
  such as a commit at level `edit`, and that pushing a version tag is publishing also when its
  release reaches nobody by itself. Exceptions of AGT-4 given for revision 1 are marked for review.
- GIT-1 also says that the update service's texts stay in its own language.
- `check-workflow` applies to repositories of every kind, since `update-gate` asks every repository
  with a `renovate.json` for a workflow.
- `editorconfig` sets every setting `unset` for `external/**` and `vendir.lock.yml`, so editors
  leave vendored releases as they are.
- The Renovate preset waits the minimum age also for `packagist`.
- `deny-rules` notes the rules of `claude-settings` that an existing settings file lacks, and warns
  about missing rules against decrypting where the repository has a `.sops.yaml`; `apply` says when
  a kept scaffold differs from the release's copy and that it merges nothing into it.
- `check-script` verifies a release that `vendir.yml` takes in part as that part
  (`oc_release.py verify --vendir`).
- `check --since` and `build --since` also find `### Migration` translated (label
  `changelog_migration`) and after one emoji.
- German: REL-2 names the German categories of Keep a Changelog; titles and short lines show
  parameter values as `name = value` (CI-1, ENV-1, DEP-2); the short lines of WORK-3 and CODE-7 are
  descriptive; REPO-4 names `repository.toml`; AGT-4 says "Anweisung" throughout.
- REPO-5 says why an old name that still forwards is a risk for vendored releases.

## [0.2.0] - 2026-12-21

Safer Claude Code settings and a sturdier `update-gate` check in the kit.

### Changed

- The check `update-gate` reads only regular workflow files of at most 1 MiB, so a link to a device
  or an endless file makes a warning instead of filling the memory; its hint names the way out for
  a further check, a job in the workflow that runs the gate.
- `[organisation]` of a profile can also be one person's account with its repositories.
- The kit component `claude-settings` also denies reading and editing SSH host keys (in the
  repository and in `/etc/ssh/`), age keys and `~/.config/sops/`, and decrypting with `sops` or
  `age` in the shell, also behind a runner such as `nix shell`. Repositories that have the
  file already add the rules by hand; the check `deny-rules` still requires only its four rules.

## [0.1.0] - 2026-12-20

### Added

- The handbook format (`spec/`): rules in Markdown with TOML front matter, profiles
  (`handbook.toml`) with packs and parameters, amendments that add an organisation's details to a
  catalogue rule, own rules, areas, pages and translations, and comply or explain: explanations for
  `SHOULD` rules and registered exceptions for `MUST` rules.
- Catalogue v0: 73 rules in English and German in 11 packs, three of them `MUST` (AGT-4, SEC-1,
  SEC-2), with 15 parameters.
- The kit (`spec/kit.md`, CC0-1.0): agent skills, templates, configuration and checks, delivered
  as a link into the vendored release, as a copy, or fetched from the release; the reference kit
  (the pack `reference`) for a Nix dev shell, Git hooks, a GitHub Actions workflow, Renovate and
  Claude Code settings.
- JSON Schemas v1 for rules, amendments, profiles, exceptions, repository declarations, kits and
  kit components.
- `tools/handbook.py`, the reference tool: `init`, `init-repository`, `check`, `build`, `audit`
  with a conformance report in Markdown and JSON, and `apply`; documented in
  `docs/reference-tool.md`. The audit advises by default and is a hard gate with `--strict`.
- The skill `adopt-open-conventions`, which lets an agent adopt the bases, move an existing
  handbook onto them, update a vendored release and check the result.

[Unreleased]: https://github.com/openconventions/handbook-base/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/openconventions/handbook-base/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/openconventions/handbook-base/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/openconventions/handbook-base/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/openconventions/handbook-base/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/openconventions/handbook-base/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/openconventions/handbook-base/releases/tag/v0.1.0
