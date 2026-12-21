# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

[Unreleased]: https://github.com/openconventions/handbook-base/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/openconventions/handbook-base/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/openconventions/handbook-base/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/openconventions/handbook-base/releases/tag/v0.1.0
