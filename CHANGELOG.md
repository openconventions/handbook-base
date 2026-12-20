# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Repository scaffold: dev shell, check gate, licences (REUSE), agent instructions.
- Specification 0.1.0 (draft): rules, profiles, deviations, releases. It states what the build
  and the audit do: languages and fallbacks, generated headers, determinism, rule status, one
  parameter namespace, own rule folders and reserved areas, when an exception counts, and which
  audit findings are errors.
- JSON Schemas v1 for rules, profiles (with the `[release]` name of the built release, whose
  version comes from `VERSION` next to `handbook.toml`), deviations, release manifests, repository
  declarations and kit components; the pack catalogue. Every specification example is validated
  against its schema offline.
- `tools/oc_release.py`, shared by every base: manifest, `SHA256SUMS`, deterministic ZIP, offline
  verification that reports broken manifests, sizes, executable bits and `SHA256SUMS`, and
  `replace_problem`, which lets a build refuse to replace a file, a link, a foreign release or a
  folder of other files.
- Seed catalogue in English and German: precedence (`PRE-1`), agent permissions with the parameter
  `git_autonomy` (`AGT-4`; deploying, production and publishing only on the operator's explicit
  order), no secrets or real personal data (`SEC-2`), material from live systems in
  `private_dir` (`SEC-4`), one authoritative place (`DOC-5`), decision records in
  `decisions_dir` (`DOC-7`), a pinned handbook release with the parameter `handbook_dir`
  (`AGT-3`), automated dependency updates (`DEP-1`) and Conventional Commits
  (`GIT-1`).
- `locales/en.toml` and `locales/de.toml`: the labels of a built handbook.
- `tools/handbook.py`: `check` validates a profile, its deviations, own rules, labels, translations
  and kit components and the catalogue; `build` produces the handbook release deterministically, by
  default into `dist/` next to `handbook.toml`, validates its manifest, replaces only an earlier
  release of the same name and compares with `--check`; `audit` lists deviations, audits
  repositories with their declarations, pinned releases and kit links and writes the conformance
  report in Markdown and JSON; `apply` links and copies the kit components into a repository and
  checks them with `--check`.
- `scripts/build` and `dist/`: the release of handbook-base for vendoring, with `VERSION` (the
  catalogue's version, its only source), its licence texts and `REUSE.toml`, checked for
  freshness by the gate.
- `spec/extension-model.md`: the six steps in which every base is specialised, with a table of how
  handbook-base, brand-base and design-system-base implement them, and the rule that an extension
  point needs a plausible use.
- Own languages: an organisation's `locales/<lang>.toml` overrides or adds labels, and
  `translations/<lang>/<family>/<ID>.<lang>.md` translates catalogue rules; an outdated
  translation falls back with a warning. Own areas take one title per language.
- The repository declaration `repository.toml` (name, kind, visibility, handbook folder,
  deselected kit components): the audit takes the name from it and evaluates `applies_to` of rules
  and components against it.
- The kit (`spec/kit.md`): components in `kit/<id>/component.toml` with kind, pack, licence,
  `applies_to`, options, implemented rules, delivery `reference` or `scaffold`, targets from the
  component or from the release (which carry the release's licence), and text files per language;
  own components in `kit/x-<id>/` of an organisation's handbook repository, which may replace a
  catalogue component; the build ships them in `kit/` with `kit.json` (`kit.schema.json`). Only
  identifier-like `{{name}}` not preceded by `$` are parameters, so workflow expressions such as
  `${{ … }}` stay as they are. `apply` never writes outside the repository, into `.git/` or into the
  vendored handbook (judged on resolved paths, without regard to case), creates files exclusively,
  never removes anything and reports what it cannot write; `kit.json` names the `handbook_dir` it
  was built for. Seed components: a decision record template in English and German (`DOC-7`,
  CC0-1.0), the link of the agents' core to `.agents/handbook.md` (`AGT-3`), an agent skill that
  reviews deviations before a change (`PRE-1`) and a base EditorConfig (pack `software`).
- Licences travel with releases: a handbook release carries the licence texts of the catalogue, of
  the organisation's own texts (`organisation.licence` and `organisation.copyright`, both required)
  and of every kit component, and a `REUSE.toml` with the attribution of the catalogue and its
  version; `apply` copies the licence texts into the repository's `LICENSES/`, where REUSE reads
  them, and the audit warns about missing and stale licence texts and about a root `REUSE.toml` that
  covers the vendored release with `aggregate` or `override`.
- The audit checks that a repository's `handbook_dir` matches the handbook's.
- The handbook repository follows its own handbook like every other repository: build, vendor the
  release into `handbook_dir`, `apply`, audit (`spec/profiles.md`).
- An example organisation in `tests/fixtures/example-co/` (with `VERSION`, repository
  declarations, French labels and a translation, and an own kit component) and tests of the
  handbook tool and the release library.
- The adoption layer for agents (decision 0024 of the project handbook):
  - `spec/tooling.md` and `schemas/v1/findings.schema.json`, shared by the tools of every base:
    with `--json` a command prints exactly one findings object (`tool`, `version`, `command`,
    `target`, `ok`, `findings` with `level`, `where`, `message` and `hint`) to stdout; exit code
    0 means no errors, 1 errors found, 2 a usage error or a tool that could not run.
  - `handbook.py`: `--json` for `check`, `build`, `apply`, `audit`, `init` and
    `init-repository`; a hint naming the file and the field for every error an adopter can fix,
    also in the text output (an indented line `hint: …`); exit code 2 for usage errors, missing
    folders and a missing `jsonschema`.
  - `handbook.py init <dir>` writes a minimal handbook repository that `check` and `build` pass
    once handbook-base is vendored: `handbook.toml` with the parameters of the packs as comments,
    `VERSION`, a commented `exceptions.toml`, `repository.toml`, `AGENTS.md`, `README.md`,
    `REUSE.toml` (`precedence = "closest"`), the licence texts and a `vendir.yml` for a Git tag or
    a folder. A licence text the base does not ship is a placeholder, which `check` warns about.
    It refuses a folder that is not empty and with `--force` adds only missing files.
  - `handbook.py init-repository <repo>` writes `repository.toml`, `AGENTS.md` and, with
    `--source`, a `vendir.yml` for the handbook release.
  - The agent skill `skills/adopt-open-conventions/` (Agent Skills format, CC-BY-4.0), shipped in
    `dist/skills/`: the decision tree, the questions for the people, the steps per base, reading
    findings, updating a vendored release and the definition of done.
  - The README starts with the minimal path and lists the extension points as optional.

- The fixes of the overall review of 2026-12-20 (decision 0025 of the project handbook):
  - `spec/glossary.md`: the terms of every base, one meaning per word (placement, repository,
    component, asset and collection kind, kit and UI component, mode, modifier, context,
    permutation, surface, variant); the other documents link to it.
  - Own rules are canonical in the handbook's language (the one file with the full front
    matter); `init` and `init-repository` write `AGENTS.md`, `README.md` and `CHANGELOG.md`, and
    the audit its Markdown conformance report, in the handbook's language through new labels of
    `locales/`.
  - `check` requires `CHANGELOG.md` next to `handbook.toml` with a section for `VERSION`; `init`
    writes it. `check --since` and `build --since <previous dist>` report rule IDs, areas and kit
    components gone without a major version, a major version without `### Migration`, and new
    rules.
  - `retired` in `catalog.toml` is read (`{ id, reason }`); the rule field `must_from` announces a
    rise to `MUST` one minor version ahead; an explanation may record the rule's `revision`.
  - A handbook release ships `tools/handbook.py`, `tools/oc_release.py`, the schemas and its
    resolved labels, so a repository runs `apply --check` and `audit <release> .` with its
    vendored release; `audit` takes a built release instead of the profile.
  - The audit notes scaffold copies that differ from the release and warns about links into the
    handbook release whose file it no longer ships, and about links checked out as text files.
  - `init-repository` writes `.gitattributes`, an `AGENTS.md` section "Commands" and, with
    `--licence` and `--copyright`, `REUSE.toml` with the licence text; `init` writes
    `.gitattributes` and `CHANGELOG.md`; `apply` copies the licence texts of every vendored
    release.
  - `dist/` carries `spec/` and `CHANGELOG.md`, and the hints of the tool point into the vendored
    release instead of the main branch.
  - `oc_release.SEMVER`; `oc_release.verify` checks executable bits only where the file system
    has them.
- The gaps of the pilot of 2026-12-20 (roadmap step 8 of the project handbook):
  - Checks in the kit: a component of kind `check` names in `run` a Python or executable file
    (`kit/agents-entry/check.py` as the seed, rule `AGT-3`) and in `implements` the rules it checks.
    The audit runs the applicable checks of its own handbook release (built from the profile into a
    temporary folder, or the release it is given), never code of an audited repository, with the
    interface of checks in tooling of common: `--options` with the values of its options, the
    repository as working directory, a small environment, Python isolated (`-I -B`), at most 1 MiB
    per output stream and 60 seconds. Their findings join the audit with the check's name and the
    repository in front of `where`; a check that cannot run or misbehaves (also another `tool`,
    `command` or `target`) becomes one error; a check is skipped when the repository deviates from
    every rule it implements, and every check with `audit --no-checks` or when the release given to
    `audit` lies inside an audited repository; the conformance report lists every check of the
    handbook per repository, also deselected and non-applicable ones, with the reason of a skip. The
    search path holds only absolute folders outside the repository (on Windows also
    `NoDefaultCurrentDirectoryInExePath=1`), Python checks run with `-X utf8`, output is cut off
    while it is written, and the check ends with its whole process group (on Windows only the check
    itself, a limit of the standard library). The build reads no linked file of a kit component.
    `kit.json` names the file a check runs.
  - Moving an own handbook onto the bases: `references/migrate.md` of the adoption skill (inventory,
    ID policy, mapping table, levels and scope, texts, the first major with migration notes, what
    consumers change); `check` and `build` take `--since <file>` with one old ID per line,
    optionally followed by its new IDs, and report every old ID that is neither kept (as itself or
    `X-<old ID>`; an own `X-<old ID>` beside a catalogue rule counts as kept), mapped nor retired, a
    first release without `### Migration` and one that is no major version.
  - "Levels and scope" in `spec/rules.md`, linked from the skill: `SHOULD` and `all` by default,
    `MUST` only where harm is clear.
  - `[settings.core]`: an optional budget `max_lines` or `max_words` of the agents' core that
    `check` and `build` enforce.
  - Two audiences from one text: `[settings.docs]` with `emoji_style = "guided"` and a legend
    `emoji` (areas, deviations, exceptions, explanations, levels, rule IDs) puts one emoji into the
    title and every second-level heading of the generated pages for people only; `check` accepts
    exactly one emoji per legend entry (one grapheme), reports an emoji in an own text that reaches
    the files for agents (rules, translations, amendments, explanations, area titles, labels) as an
    error and one in a Why section as a warning. Every rule on a page for people has a stable
    anchor, its ID in lower case.
  - Rules that the organisation explains are marked in the core and the area files.
  - `[kit] deselect` in `handbook.toml` leaves catalogue components out for the whole organisation.
  - `[[retired]]` in `handbook.toml` retires an own ID with its reason, without a rule file.
  - The built-in parameter `{{release_version}}`.
  - `init --repository`; `init` and `init-repository` take the repository's name from the Git
    remote `origin` or the main working tree, never from the folder of a linked worktree.
  - `init-repository` writes with the labels of the handbook release in `--source` (or of its own
    release), so an own `agents_read` gives `AGENTS.md` the line an own rule requires, and leaves
    `AGENTS.md`, `.gitattributes` and `REUSE.toml` to an applicable scaffold of that release.
- After the second pilot (work list in the project handbook, decision 0027):
  - Parameters per repository: a rule parameter MAY declare `order`, its values from the loosest
    to the strictest (`git_autonomy`: `merge`, `branch`, `local`, `edit`, `propose`); a repository sets
    `[params]` in `repository.toml`, where a stricter value needs no deviation and a looser one, or
    another value of a parameter without an order, is a deviation from the rules that use it. The
    audit reports unknown, disallowed and undeclared looser values, `rules.json` lists the
    parameters with their order, and the conformance report lists the repository's values.
  - Checks of the kit: `requirements` (Python packages, installed by the auditor into the Python
    that runs the audit and probed in it, isolated, before the check starts), `network = true`
    (run only with the new `audit --network`), `level` (`error` lets a check report errors about
    `SHOULD` rules; by default such an error becomes a warning), and the optional `rule` of a
    finding: findings of a rule the repository deviates from become notes, and a rule the check
    does not implement makes it misbehave. The runner's isolation is unchanged.
  - The audit's findings and hints are labels (`audit_<key>` in `locales/`),
    shown in the handbook's language in the Markdown report with a column for the hint, while the
    findings object and the JSON report stay English.
  - `docs/handbook.md`, an overview page for people with the areas, the deviations, the own pages
    and, under `emoji_style = "guided"`, the legend of the emojis (legend key `handbook` for its
    title).
  - Own pages `pages/<key>.md` for text that is no rule, built into `agents/` and `docs/` and
    listed in the agents' core and the overview.
  - Own titles of catalogue areas: `[areas]` takes an area key with `title`, and the title of an own
    family mapped to a catalogue area is used instead of the catalogue's.
  - `apply` copies, and the audit asks for, the licence texts that a repository names and keeps in
    its own sources (`src/fonts/OFL-1.1.txt`), not only those of vendored releases. Own files are
    those Git tracks or does not ignore (`git ls-files` with `core.fsmonitor` off), else those
    outside tool folders (`.venv/`, `.direnv/`, `.claude/`, `node_modules/` …); a licence text is
    `<identifier>.txt` of a known SPDX licence or a `LicenseRef-…`.
  - The adoption skill: rebuilding `dist/` when an update bot raises pins inside `kit/` (Renovate
    `postUpgradeTasks`, or a CI job), the mapping table inside the handbook repository and
    amendments in place of `X-<ID>` in `migrate.md`, and the
    new steps of brand-base and design-system-base in their references.
- Catalogue v0 (decision 0029 of the project): 73 rules in English and German, worded for every
  field where the subject allows it, with dense IDs (decision 0019). New rules in `core` (AGT-1,
  AGT-2, AGT-5 to AGT-9, WORK-1 to WORK-3, SEC-1, SEC-3, SEC-5, DOC-1 to DOC-4, DOC-6, DOC-8,
  DOC-9, REPO-1 to REPO-5), `software` (CODE-1 to CODE-11, GIT-2, GIT-3, DEP-2 to DEP-4),
  `release` (REL-1 to REL-3, CI-1 to CI-3), `ops` (ENV-1 to ENV-4), `ui` (UI-1, UI-2), `brand`
  (BRAND-1), `oss` (OSS-1, OSS-2), `data` (DATA-1, DATA-2) and the new packs `governance`
  (GOV-1 to GOV-3) and `publishing` (PUB-1 to PUB-3). `MUST` rules: AGT-4, SEC-1, SEC-2. New
  parameters: `agents_md_lines`, `skills_dir`, `prose_language` (a BCP 47
  tag), `emoji_style` (decision 0020), `check_command`, `update_schedule`, `min_release_days`,
  `ci_runs`, `staging`, `wcag_level`. The IDs of the seed catalogue keep their meaning.
- The pack `reference`, without rules: the reference implementation as optional kit components
  (`check-script`, `check-workflow`, `git-hooks`, `nix-flake`, `envrc`, `gitignore`,
  `renovate-preset`, `renovate-config`, `claude-md`, `claude-settings`) and the checks that go with
  them (`renovate-pin`, `hooks-path`, `workflow-pins`, `deny-rules`).
- The reference check `update-gate` (CI-3); the Renovate preset handles the organisation's own
  releases outside the PR limit, skips lock file maintenance for vendir and takes the option
  `update_timezone`.
- `check --since` with a mapping file reads `<old ID> -> retired` and notes an old ID that counts as
  kept because the catalogue has a rule of that ID; an own page takes its emoji from
  `settings.docs.emoji`; `init-repository` copies the licence text of the organisation's own terms
  from the handbook release; the Nix flake of the kit sets the hooks path only when `.githooks`
  exists; the skill describes a move before the first tags.
- The check `no-secret-files` in `core`: no `.env` file, private key or key store is tracked or
  waiting to be committed (SEC-1).
- The delivery `fetched` of kit components: a file that stays in the handbook release for tools
  that fetch it from the tagged release, such as the Renovate preset; `apply` and the audit leave it
  out of repositories.

### Changed

- Documentation: `README.md` follows the shared outline of the Open Conventions READMEs, with the
  facts of catalogue v0 (73 rules in English and German), the reference kit and one quick start
  for agents and by hand; its licence section says that the kit is CC0-1.0, and the table of
  extensions moves to `spec/README.md` ("Where to add what"), the shared parts of common to
  `AGENTS.md`. `spec/README.md` has the sections Principles, Documents, Extension model and
  Reference tool, like the other bases. The handbook tool is called the reference tool and the pack
  `reference` the reference kit everywhere; `spec/profiles.md` names its section on tools "Tools"
  (anchor `#tools`). `audit --strict` is described by what it does, without history. The adoption
  skill maps its four jobs to its sections, calls the person who instructs the agent the operator,
  as the glossary does, and leaves the renderer versions of the brand to `references/brand.md`.
  `docs/reference-tool.md` lists the files `init` writes.

- `tools/handbook.py` reports a release without its package `handbook_tool/`, or without
  `oc_tools.py` or `oc_release.py`, as a finding with exit code 2 and a hint to vendor it again.

- The handbook tool is a package of modules (decision 0031 of the project handbook):
  `tools/handbook.py` stays the entry point with the same command line, also from a vendored
  release, and the code is in `tools/handbook_tool/` (`base`, `text`, `files`, `labels`, `model`,
  `profile`, `check`, `build`, `repository`, `runner`, `audit`, `report`, `apply`, `init`, `cli`).
  Every release of handbook-base and every handbook release built from it ships the package and
  `oc_tools.py` of common next to `handbook.py` and `oc_release.py`; only `handbook.py` is
  executable. Commands, options, outputs, findings and exit codes are unchanged.
- The tool uses the shared code of common, `oc_tools.py`: its findings are the shared findings
  model with an adapter that keeps `add(level, …)`, `count`, `print` and `items`; the JSON output,
  the parser that reports a wrong command line, `REUSE.toml` and TOML strings, the section of a
  version in the changelog, the SemVer comparison of `--since` and the licence placeholders come
  from it. `scripts/build` writes `REUSE.toml` with it.
- The name of a repository and where it comes from is a structured value (`NameSource`) instead of
  a text that the audit compared with "the Git remote origin".
- workflow-pins reports an unpinned action and a token without permissions as errors, which the
  audit lowers to warnings for CI-2 unless the organisation lists the check in `[kit] strict`.

- The whole kit is CC0-1.0 (decision 0031 of the project): a file a repository copies or links
  from it belongs to that repository without attribution. The catalogue stays CC BY 4.0 and the
  tools Apache-2.0.

- The audit notes every release that `vendir.yml` fills from a folder of this machine, in both
  common layouts (`external` + `handbook`, `external/handbook` + `.`), and the conformance report
  lists notes in a section of their own; a licence text that differs from the vendored release's
  is a warning.

- Revision 2 of seed rules: SEC-2 keeps personal data, runtime state, backups and dumps (secrets
  moved to SEC-1); SEC-4 allows `private_dir` inside the repository when it is ignored and kept out
  of builds; DOC-5 describes the current state; DOC-7 allows other places for decisions when the
  README or `AGENTS.md` names them; GIT-1 covers pull request titles, prose in `prose_language`
  and breaking changes.
- `settings.docs.emoji_style` follows the parameter `emoji_style` unless it is set itself, so one
  value governs the pages people write and those the build writes.
- The agents' core has one line per rule. PRE-1 is a `SHOULD` rule now.
- The built-in parameter `{{release_name}}`, the name of the handbook release from `[release]`.
- The agents' core names the area file in the heading of each area (`### Title (Full text: …)`), so
  an area costs three lines besides its rules; a short core of 60 rules in 12 areas has about 105.
- Emojis: one in a code span or code block is content and never a finding; under
  `emoji_style = "guided"`, the emoji that leads a list item and a table cell of one emoji stay on
  the pages for people and the build drops them, at the level of graphemes (keycaps, flags,
  sequences, characters with a variation selector such as `©️`), from the files for agents; every
  other emoji stays an error, and the build refuses a file for agents with an emoji outside code.
- `AGT-4` has a fifth level `edit` between `propose` and `local` (changes files in the working
  tree, commits nothing; the operator reviews and takes the changes over), says that `propose`
  changes no files and declares the order of `git_autonomy` (`merge`, `branch`, `local`, `edit`,
  `propose`); still revision 1, as nothing is published. The adoption skill recommends `edit` to
  organisations without Git experience.
- Only valid deviations let a check's findings pass as notes or a looser parameter pass: a
  repository's explanations of `SHOULD` rules, the organisation's explanations and its valid
  exceptions, not expired or not yet granted ones and not explanations with an empty reason.
- `init-repository` takes the language of the release vendored in the repository or of the profile
  in the current folder when neither `--language` nor `--source` names one, gives a folder with a
  licence text of its own (`src/fonts/OFL-1.1.txt`) that licence in `REUSE.toml` with a warning to
  add its copyright line, and marks a source folder in a linked Git worktree as one of this machine.
- The vendored release of common has the optional `rule` of a finding and the requirements and
  network opt-in of checks.
- `handbook.py audit`: `--json FILE` is now `--report FILE` (the conformance report as JSON), and
  `--markdown FILE` writes the Markdown report; `--json` prints the findings object like every
  other command. A `.json` file given where a repository folder belongs is a usage error whose
  hint names `--report`. The report's `findings` carry `hint` instead of the internal `code`.
- The README starts with who handbook-base is for and what one gets, then a manual path, the agent
  path and the extension points; it names the requirements.
- Versions follow SemVer without leading zeros in `VERSION`, release tags and the schemas
  (`manifest`, `handbook`, `findings`).
- Every text file is written with `\n` line endings, and output is UTF-8 on every system.
- Paths in findings are relative to the profile folder, also for the vendored catalogue; a
  vendored catalogue without `manifest.json` is an error.
- The seed rules are worded for every field, with examples from clubs (members, minutes, fees)
  besides software; `AGT-4` speaks of the operator's explicit instruction throughout; the German
  texts use "Repository", "KI-Agenten", "Entscheidungsnotiz" and "Minor-Updates", and the German
  area titles fewer anglicisms.
- The adoption skill after the dry runs: requirements, placement (separate always means a
  repository of its own), a complete one-repository path, the options of `brand.py init`,
  `directory:` sources, visibility, fonts and skill folders in the questions, where audit reports
  go, Renovate's `vendir` manager instead of Dependabot, a recipe without vendir and the steps of
  an update (raise `VERSION` first, `parent.version`, every minor before
  the next major, review new rules per repository); it links into the vendored releases.
- The parts shared by every base moved to the repository `common` (decision 0026 of the project
  handbook): `tools/oc_release.py` with its tests, `schemas/v1/manifest.schema.json`,
  `schemas/v1/findings.schema.json` (their `$id`s are now
  `https://openconventions.github.io/common/schemas/v1/<name>`), `spec/releases.md`,
  `spec/tooling.md`, `spec/extension-model.md` and `spec/glossary.md`. This repository vendors the
  release of common with vendir into `external/common/` (`vendir.yml`, `vendir.lock.yml`; a
  directory source `../common/dist` until common is published), and `scripts/check-local` verifies
  it against its manifest and against `../common/dist`. `handbook.py`, `scripts/build` and the tests
  import `oc_release` from there; the release of handbook-base and every handbook release built from
  it ship `tools/oc_release.py` and the schemas of common in `schemas/common/v1/`; the release of
  handbook-base also ships the specification of common in `spec/common/` (its links to the schemas
  go to `schemas/common/v1/`). Hints to the moved documents point to `spec/common/` of the release
  (`external/common/spec/` in this repository) and the adoption skill links there relatively; the
  other documentation links to common. The table of how handbook-base implements the extension model
  is now in `spec/README.md`. The dev shell has vendir. Each copy in `spec/common/` of the release
  starts with a note that it is a copy of common in its version, and the specification of the
  release links the documents of common there (`external/common/spec/` in this repository, rewritten
  by `scripts/build`). The comparison of `external/common/` with `../common/dist` runs only while
  `vendir.yml` names that directory.
- `init` writes the folder source of `vendir.yml` relative to the repository, or, when both share
  only the root or the home folder, as an absolute path marked as one of this machine; the
  placeholder of a `LicenseRef-…` licence asks for the organisation's terms without an spdx.org
  link, and `init` warns about a placeholder only while the file is one.
- A deviation reason that continues on unindented lines is one item; other text in the section
  gives one finding per paragraph.
- The hint of a missing changelog section and `spec/profiles.md` say that own category names below
  a version are allowed; only `## [VERSION]` and, for a major version, `### Migration` are checked.
- `AGT-4` says what its meaning always was for tags: creating a tag locally is Git work, while a
  version tag marks a release, so pushing it is publishing and needs the operator's explicit
  instruction at every level, like pushing any tag that publishes or deploys by itself (still
  revision 1).
- `delivery` and `targets` are optional for a kit component of kind `check`, which is always
  `reference`.
- The vendored release of common has the interface of checks with its trust model,
  `oc_release.py --help`, `verify` of several folders and `verify` reporting symbolic links in a
  release.
- Contracts before the first release (decision 0031 of the project). Amendments are files
  `amend/<ID>.<lang>.md` in the handbook repository: canonical in the handbook's language and
  falling back like own rules, with a front matter of `rule`, optionally `applies_to` (the
  repository kinds and visibility the text is for, within the rule's) and `widen` (a wider scope of
  the rule for the whole organisation, never a narrower one), valid
  against the new `schemas/v1/amendment.schema.json`, and a Markdown text without first- or
  second-level headings. Every catalogue rule can be amended; `check` notes every amendment of a
  `MUST` rule, which may only add obligations, and an amendment of an own rule is an error. The
  build appends the text below the rule's Rule section with the organisation's label and the kinds
  it is for (labels `amendment`, `amendment_for`), marks the rule's one-line entry in the agents'
  core (`amended_mark`, `amended_mark_for`), and `rules.json` lists each amendment with its text,
  language and `applies_to`.
- A repository's explanations of `SHOULD` rules are `[[explanation]]` entries in its
  `repository.toml` (`rule`, `reason`, optionally `revision`, in `repository.schema.json`); a
  deviation from a `MUST` rule needs only an exception in `exceptions.toml` of the organisation
  whose scope covers the repository. The audit reports at `<repository>/repository.toml: explanation
  <ID>` an unknown rule, a rule that does not apply, a `MUST` rule without an exception (an error)
  or already covered by one, a `MAY` rule, a rule announced to become `MUST`, an empty reason, and
  an explanation given for another revision of its rule. An invalid `repository.toml` still gives
  the audit its name, parameters and explanations. `init` and `init-repository` write a line in
  `AGENTS.md` that says where the deviations are (label `agents_deviations`) and a commented example
  in `repository.toml`, and leave an existing `AGENTS.md` as it is; the agents' core says where a
  repository's deviations are; the skill `review-deviations` reads them there; `AGT-2`, `AGT-3` and
  `REPO-4` say so.
- `[kit] strict` in `handbook.toml` names catalogue checks whose errors count like `level =
  "error"` of the component, also about `SHOULD` rules; the build writes `"level": "error"` into
  their entries in `kit.json`. `update-gate` reports a defect of the gate as an error, which the
  audit turns into a warning while `CI-3` is a `SHOULD` rule unless the check is strict; a
  workflow that cannot be read stays a warning.
- A neutral catalogue: `REPO-1` asks for one shared layout of the clones and shows the workspace
  of side-by-side repositories as the reference setup; `SEC-4` no longer depends on the layout of
  its default `private_dir`; `AGT-8` names the folder of hand-made worktrees in the new parameter
  `worktrees_dir` (default `../<repo>.worktrees/`) and the folder of agents' worktrees only in its
  example; `REPO-5` and `DOC-9` follow (all without a new revision, since nothing is released).
- The audit advises instead of auditing paperwork: by default it fails only for a `MUST` rule left
  without a valid exception (an explanation of a `MUST` rule that no valid exception covers, an
  expired exception), an error of a check about a `MUST` rule or of a check with `level = "error"`
  or in `[kit] strict`, a vendored release that does not verify, a repository parameter looser than
  the handbook's without a deviation, and errors of the profile itself. Everything else it reported
  as an error is a warning: unknown rules or empty reasons in `repository.toml`, a missing, foreign
  or differing release, an invalid `repository.toml`, another `handbook_dir`, unknown or disallowed
  parameters, broken links and unsafe kit targets, checks that could not run or misbehaved, and the
  errors of a check that implements no rule. A check that guards a `MUST` rule (or is strict) and
  cannot run, runs out of time or floods its output is an error, and a folder at `handbook_dir`
  with files but no `manifest.json` does not verify. An expired exception is an error where its scope
  covers an audited repository, else a warning. `audit --strict` restores the errors of the earlier
  audit, for a hard gate. An entry of `exceptions.toml` that matches none of the audited
  repositories is a note, a warning only with the new `audit --all`.
- Light exceptions: only `rule`, `scope` and `reason` are required; `revision`, `risk`,
  `mitigation`, `approver`, `granted`, `expires` and `target` are optional. The audit warns from 30
  days before `expires`; once expired, the exception no longer counts and the `MUST` rule is unmet,
  and the report no longer lists an expired exception among the ones that count for a repository. A
  newer revision of the rule makes an exception or explanation a warning to review it (labels
  `audit_deviation_review`, `review_revision`); it still counts.
- Reasons of explanations and exceptions only must not be empty (labels `audit_reason_empty`,
  `status_reason_empty`).
- `handbook.toml` no longer repeats the catalogue's version: the version comes from `VERSION` of the
  vendored base. `handbook_dir` in `repository.toml` is optional: `apply` finds the vendored release
  at `external/handbook/` or in the one folder up to two levels deep whose `kit.json` names it, so
  the one-repository layout states `dist/handbook/` once, in `handbook.toml`; `init-repository`
  writes `handbook_dir` for any other folder, and `apply` names it in its hint when it finds no
  release.
- A check runs also where the repository explains the rules it checks; only its findings about an
  explained rule become notes. It is skipped only where none of its rules applies.
- The README starts with what an organisation gets and names the one-repository layout near the top.
- Defences against honest mistakes, with a threat model in `spec/deviations.md`: the audit and its
  checks find the mistakes of people and agents who follow the handbook in good faith and are no
  security boundary against a repository built to deceive them. `no-secret-files` cannot run, instead
  of passing, where Git refuses the working tree (such as "dubious ownership"); deselecting the check
  of a `MUST` rule is a warning; two audited repositories with the same `name` are an error and a
  `name` that differs from the Git remote or the folder a warning; a value outside the `enum` of a
  parameter with `order` and a `repository.toml` that does not parse are errors; a vendored release
  of another name, one whose files differ from the auditor's own release of the same name and
  version, and a handbook folder that is a symbolic link or lies outside the repository are errors;
  `init-repository` writes `handbook_dir` whenever it is not `external/handbook/`.
- From the organisations that moved: the marker of an amendment with `applies_to` names the kind and
  visibility as such ("for repositories of kind infra", labels `amendment_scope_kind`,
  `amendment_scope_visibility`, `amendment_scope_both`); an amendment may carry a `short` of at
  most 120 characters, which the agents' core shows after the rule's short text (label
  `amendment_short`), so a stricter `MUST` rule is visible there; the audit notes a handbook release
  that `vendir.yml` vendors from a folder of this machine ("switch to a Git tag before merging"),
  which needs no explanation of CODE-8; a `name` that differs only from the folder's name, without
  a Git remote, is a note.
- An explanation silences no check by itself: its optional `checks` (in `repository.toml` and in
  `exceptions.toml`) names the checks whose findings about the explained rule become notes; without
  it, every finding keeps its level, a strict check stays an error, and the finding says that the
  rule is explained (label `audit_check_finding_explained`). An exception and a rule that does not
  apply still make every check's findings about the rule notes; `check` and the audit report a name
  in `checks` that is no check implementing the rule.
- `workflow-pins` also checks CI-2's time limits, cancellation and credentials: every job with steps
  sets `timeout-minutes` (a job that calls another workflow is excepted), the workflow sets
  `concurrency`, and every `actions/checkout` step sets `persist-credentials: false`; warnings, read
  line by line without a YAML library.
- The specification keeps formats, meaning and interfaces; how `handbook.py` behaves moves to
  `docs/reference-tool.md`, shipped in `dist/docs/` and linked from `spec/README.md` and the README
  (decision 0031 of the project handbook): the command lines and options, what `init` and
  `init-repository` write, the details of `--since` with a list of old IDs, how the build lays out
  the agents' core and amended rules, how `apply` finds the vendored release and the repository's
  own files, symbolic links on Windows, the translated conformance report, and the environment,
  interpreter flags, limits (60 seconds, 1 MiB) and process handling with which the audit runs
  checks. `spec/profiles.md#reference-implementation` now says what any tool for handbooks offers
  and reports, and points to that document. The behaviour of the tool is unchanged.
