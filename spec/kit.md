# Kit

A handbook release carries more than rules: files that help a repository follow them, such as an
agent skill, a hook, a configuration preset, a template or a workflow. The kit is the set of these
files, one component per folder, modelled on Dev Container Features and Agent Skills. Components
work in any field; a template for decision records helps a school as much as a software team.

## Components

A component MUST be a folder `kit/<id>/` with a `component.toml`, valid against
[`component.schema.json`](../schemas/v1/component.schema.json), and the files it names. The
catalogue's components live in `kit/` of handbook-base; an organisation adds its own in `kit/` of
its handbook repository, with IDs that start with `x-`.

<!-- validate: component.schema.json -->
```toml
id = "review-deviations"
kind = "skill"
pack = "core"
description = "An agent skill that checks the rules and deviations a change touches before it is made."
licence = "CC-BY-4.0"
applies_to = { kind = ["all"], visibility = ["all"] }
implements = ["PRE-1"]
delivery = "reference"
templated = ["SKILL.md"]

[options.skills_dir]
description = "Folder of a repository from which agents load skills in the Agent Skills format."
default = ".agents/skills/"

[[targets]]
source = "SKILL.md"
path = "{{skills_dir}}/review-deviations/SKILL.md"
```

| Field | Required | Meaning |
| --- | --- | --- |
| `id` | yes | Equals the folder name; own components start with `x-`. |
| `kind` | yes | `skill`, `hook`, `config`, `template`, `workflow`, `script`, `check` (see [checks](#checks)), or an own kind starting with `x-`. |
| `pack` | yes | The pack the component belongs to; only components of adopted packs are part of a handbook. |
| `description` | yes | One line that says what the component is for. |
| `licence` | for own files | The SPDX identifier of the licence of the component's own files, see [licences](#licences). A component whose targets are all `release` files leaves it out: those files carry the release's licence. |
| `applies_to` | yes | Repository kinds and visibility, as for [rules](rules.md#fields). |
| `implements` | no | IDs of the rules the component helps to follow. A component never replaces a rule: a repository that deselects it still follows the rule some other way. |
| `delivery` | yes, except for a check | `reference`, `scaffold` or `fetched`, see below; a check is always `reference`. |
| `replaces` | no | Own components only: the catalogue component this one takes the place of. |
| `options` | no | Parameters of the component, declared like [rule parameters](rules.md#parameters). |
| `targets` | yes, except for a check | Files to deliver: `source`, a file of the component, or `release`, a file the build writes for the rules (such as `agents/handbook.md`); and `path`, relative to the repository. With delivery `fetched`, a target names only its `source`. |
| `run` | for a check | The file of the component that the audit runs for each repository. |
| `templated` | no | Sources whose `{{parameters}}` the build fills in. Other files are copied byte for byte. |
| `executable` | no | Sources that are executable, such as hooks and scripts. |
| `requirements` | no, only for a Python check | Python packages the check needs beyond the standard library, each a distribution name with an optional minimum version (`"pyyaml>=6"`), see [checks](#checks). |
| `network` | no, only for a check | `true` if the check needs the network; the audit runs it only with `audit --network`. |
| `level` | no, only for a check | `error` lets the check report errors also about `SHOULD` rules, `warning` never lets it report one; by default an error counts only about a `MUST` rule. |

### Parameters

Options share one namespace with the parameters of rules: an option with the name of a rule
parameter MUST declare the same `default` and `enum`, and an organisation sets both in `[params]`
of `handbook.toml`. A target path or a templated file MAY use the parameters of rules and the
component's own options, not the options of other components.

The build also fills in the built-in parameters `{{release_version}}`, the version of the handbook
release from `VERSION`, and `{{release_name}}`, its name from `[release]`, in templated files and
target paths as in rule texts; nothing declares them and `[params]` cannot set them.

Only a name of lower-case letters, digits and underscores in double braces, such as
`{{decisions_dir}}` or `{{ ci_image }}`, and not preceded by `$`, is a parameter; an undeclared
one is an error. Anything else in braces stays as it is: expressions such as
`${{ github.ref == 'refs/heads/main' }}` or `${{ runner }}` of a workflow, and Jinja expressions
with dots, filters or operators. A plain `{{ name }}` in a templated file is always a parameter,
so a templated file that needs Jinja-style variables of its own uses other names for them, or
the file is not templated.

Paths are joined as written and then normalised, so `{{decisions_dir}}/template.md` works with and
without a final slash in the value. A path MUST stay inside the repository and MUST NOT lie in
`.git/` or in the folder of the vendored handbook; two components with the same target path are
an error. A hook therefore goes to a folder such as `.githooks/` that the repository names in
`core.hooksPath`.

### Languages

A text file MAY come in other languages next to the English one: `template.de.md` next to
`template.md`. The build ships the file in the handbook's language under the English name, falling
back like rules to the primary subtag and then to English, and reports the fallback when a
component has other languages but not this one.

### Replacing a catalogue component

An organisation that needs a different file replaces a catalogue component with an own one that
names it in `replaces` and delivers exactly the same target paths. The catalogue component is then
left out of the handbook, `check` reports the replacement, and `kit.json` and the audit name it.
Replacing is not a deviation; deselecting in a single repository works through its
[declaration](profiles.md#repository-declaration), and for the whole organisation through
`kit.deselect` in `handbook.toml` ([profile file](profiles.md#profile-file)).

## Checks

A component of kind `check` is a [check][common-tooling-checks] that the audit runs for every
repository it applies to, so that an organisation's own automated checks, such as the shape of its
workflow files, its repository settings or a required section of its minutes template, join the
findings of the audit. Its `implements` names the rules it checks; the rule field `checks` stays
for checks outside the kit, such as a job of a build server.

<!-- validate: component.schema.json -->
```toml
id = "x-minutes-template"
kind = "check"
pack = "core"
description = "Checks that the minutes template has the sections the board agreed on."
licence = "Apache-2.0"
applies_to = { kind = ["docs"], visibility = ["all"] }
implements = ["X-DOC-3"]
run = "check.py"
requirements = ["markdown-it-py>=3"]   # installed by the auditor, never taken from a repository

[options.sections]
description = "Sections that the minutes template must have."
default = ["Attendees", "Decisions", "Tasks"]
```

- `run` names the program: a Python file (`.py`), which the audit starts with its own Python
  interpreter, or any other file listed in `executable`. A check stays in the vendored release and
  has no targets of its own.
- It follows the interface of [checks in tooling][common-tooling-checks]: it gets the absolute path
  of the repository and `--options` with the values of its options, prints exactly one findings
  object with `where` relative to the repository, exits with 0, 1 or 2 and writes nothing. A
  finding about one rule names it in `rule`, one of the rules in `implements`.
- It reports an error where the rule it checks is a `MUST` rule and a warning where it is a `SHOULD`
  rule, since a deviation from a `SHOULD` rule needs only an explanation. The audit holds it to
  that: an error about a rule that is no `MUST` rule (the rule the finding names, else every rule in
  `implements`) becomes a warning, unless the organisation says `level = "error"` in the component;
  `level = "warning"` turns every error into a warning. The errors of a check that implements no
  rule are warnings, and errors only with `audit --strict`. For a catalogue check, the organisation
  says the same with `strict = ["<component id>", …]` under `[kit]` of its `handbook.toml`: the
  build writes `"level": "error"` into the component's entry in `kit.json`, also over a `level` of
  the component.
- A Python check SHOULD need only the standard library. One that needs more lists the packages in
  `requirements`. The auditor installs them into the environment of the Python that runs the
  audit, such as a virtual environment or a Nix `python3.withPackages`, never through
  `PYTHONPATH`, which the isolated check ignores; nothing is ever installed from or taken out of an
  audited repository. Before it starts the check, the audit asks that interpreter, isolated like
  the check, whether it has them; a check whose requirements are missing could not run, a finding
  that names them.
- A check uses no network unless it says `network = true`; the audit runs such a check only with
  `audit --network` and skips it otherwise. It runs like every other check, with the same small
  environment, which passes no proxy settings.

A check finds mistakes of people and agents who follow the handbook in good faith; it is no security
boundary against someone who controls the repository and wants to deceive it, which review of
changes and the permissions of the Git platform cover ([threat model](deviations.md#threat-model)).

A check is code of the organisation, and the audit runs it on the auditor's machine, so it runs
only checks of its own handbook release: when it audits from the profile, the release it builds
from the profile into a temporary folder; when it is given a built release, that release, which
must verify against its manifest and lie outside every audited repository. It never runs a file of
an audited repository, also not of the release vendored there, since a matching manifest proves
only that a folder is unchanged since someone wrote it, and a release holds no symbolic links
([releases][common-releases]). A release given to `audit` that lies inside an audited repository,
as when a repository audits itself with its vendored release, runs no check; every check is then
skipped with that reason. The audited repository is input that the check reads; it only chooses
which checks apply to it, through its kinds, visibility and `kit.deselect`, and the options come
from the handbook.

The audit runs a check when it applies to the repository and the repository does not deselect it,
and skips it when no rule in `implements` applies to the repository, or when it needs the network
and `audit --network` is not given; `audit --no-checks` skips every check. A check also runs where
the repository deviates from the rules it checks. A finding about a rule (the rule it names, else
every rule in `implements`) becomes a note and does not count where an exception covers the rule for
the repository, where the rule does not apply to it, or where an explanation of the rule names the
check in its `checks`; an explanation without `checks` leaves the findings of every check at their
level, and the finding says that the rule is explained. So an explanation of CI-3 does not silence
what `update-gate` finds about secrets or write rights unless it names `update-gate`. It starts the
check with the repository as working directory and a small environment: a search path of only the
absolute folders outside the repository, the home and temporary folders, the language settings,
`PYTHONUTF8=1` and, on Windows, `NoDefaultCurrentDirectoryInExePath=1`, none of its other variables,
such as tokens. A Python check runs isolated in UTF-8 mode (`python3 -I -B -X utf8`), so neither the
folder of the check nor `PYTHONPATH` or the user's modules come before the standard library. The
audit reads at most 1 MiB of each output stream while it is written, stops a check after 60 seconds
or once it prints more, and then ends it with every process it started: on POSIX the check leads a
process group of its own, which the audit kills; on Windows it gets a process group of its own, but
the standard library ends only the check itself, not processes it started. A check therefore never
runs commands by a relative path: its working directory is untrusted input.

Each finding of a check names the check and starts its `where` with the repository. A check that
cannot be started, runs out of time, exits with 2, prints more than 1 MiB or anything but one valid
findings object, names another `tool`, a `command` other than `check` or another `target` than the
repository's absolute path, names a rule in `rule` that it does not implement, lacks its
`requirements`, or whose exit code disagrees with `ok` becomes one finding at the repository, which
counts like an error the check would have reported: an error where it checks a `MUST` rule or says
`level = "error"` (also through `[kit] strict`), a note where the repository explains every rule it
checks, and otherwise a warning (an error with `audit --strict`); the audit goes on. So a check that
guards a `MUST` rule cannot pass by flooding its output or running out of time. The conformance
report lists every check of the handbook per repository as passed, failed, could not run or skipped,
with the reason of a skip: deselected, does not apply, the rules it checks do not apply to the
repository, it needs the network without `--network`, `--no-checks`, the release lies in an audited
repository, or the release could not be built.

## Delivery

- **`reference`**: the file stays in the vendored handbook release and stays current with it. The
  repository points to it with a relative symbolic link from the target path to the vendored file.
  A repository that needs a different file deselects the component.
- **`scaffold`**: the file is copied into the repository once, if the target path does not exist,
  and from then on belongs to the repository. A later release never changes it.
- **`fetched`**: the file stays only in the handbook release, at `kit/<id>/<source>`, for tools
  that fetch it from the organisation's tagged handbook release, such as the preset of an update
  service that every repository extends at the release's tag. Its targets name only their
  `source`; `apply` and the audit leave it out of repositories. Such a component cannot be
  replaced, because tools find its file under the catalogue component's ID; an organisation that
  needs another file deselects it with the components that point to it.

On a system without symbolic links, a link becomes a small text file that holds the link's
target. Git on Windows does this unless symbolic links are turned on: Developer Mode (or the right
to create symbolic links) and `git config core.symlinks true` before the checkout, or work in WSL,
where links work as on Linux. `apply` and the audit recognise such a file and name the cause in
their hint; check the file out again once links work, or deselect the component and keep a file
of your own.

## In the build and in repositories

The build copies the files of every component of the handbook into `kit/<id>/` of the release,
fills in the templated ones, marks executable ones in the manifest and lists every component with
its resolved target paths in `kit.json`, valid against
[`kit.schema.json`](../schemas/v1/kit.schema.json). `kit.json` also names the `handbook_dir` the
release was built for, and `apply` refuses a repository whose `handbook_dir` differs, because the
generated files name that folder.

A repository chooses through its [declaration](profiles.md#repository-declaration): a component
applies when its `applies_to` covers the repository's kind and visibility and its ID is not in
`kit.deselect`. Deselecting a component is not a deviation. Deselecting a check that implements a
`MUST` rule which applies to the repository, in `repository.toml` or in `kit.deselect` of
`handbook.toml`, is a warning of the audit or of `check`: the rule still holds, but nothing checks
it then.

The reference implementation:

```sh
python3 external/handbook-base/tools/handbook.py apply ../website
python3 external/handbook-base/tools/handbook.py apply ../website --check
```

`apply` reads `repository.toml`, verifies the vendored release and validates its `kit.json`. It
creates the links of the applicable `reference` components, copies missing `scaffold` targets and
copies the licence texts that the repository's `LICENSES/` lacks, of the handbook release and of
every other vendored release it finds next to it and in `external/` (a folder with a
`manifest.json`, such as the brand's), and of the repository's own sources: a licence that the
repository names (in `REUSE.toml`, `.license` files or headers) and keeps as `<licence>.txt`
elsewhere, such as `src/fonts/OFL-1.1.txt` of a brand. The repository's own files are, in a Git
working tree, those that Git tracks or would track (`.gitignore` applies; `git ls-files` runs with
`core.fsmonitor` turned off, so the repository's configuration starts no program), and otherwise
the files outside tool folders such as `.venv/`, `.direnv/`, `.claude/` and `node_modules/`. It never
overwrites a file or a link, creates new files exclusively, and judges every path on its resolved
form: nothing is written through a folder link that leads out of the repository, into `.git/` or
into the vendored handbook, whatever the spelling or case of the path. A path that already exists
is kept and, for a `reference` component, reported as a problem, and a path that cannot be
written is reported and the other targets are still handled. `apply` never removes anything,
also no licence text ([licences][common-releases-licences]). The handbook repository applies the kit
to itself like every other repository, once it has vendored its own release: first `build`, then
vendor, then `apply` ([consuming repositories](profiles.md#consuming-repositories)). `--check` changes
nothing and fails when a link is missing or wrong. A deleted scaffold comes back with the next
`apply`; to stop that, deselect the component.

The [audit](deviations.md#audit-and-conformance-report) lists the components with their licences,
the rules they implement and what they replace. It reports missing and wrong links, links checked
out as text files, links into the vendored handbook whose file the release no longer ships (such as
those of a removed component), missing licence texts, a broken link and a target outside the
repository as warnings, which `audit --strict` makes errors. A scaffold copy that differs from the
original in the release is a note: the copy belongs to the repository, and the note says where to
compare it when the release changes.

## Licences

Each component names the licence of its files, and the build ships the licence text of every
component it ships ([licences][common-releases-licences]). The kit of Open Conventions follows
decision 0023 of the project:

- templates delivered as `scaffold` are CC0-1.0: a copied file belongs to the repository and takes
  its licence, without attribution;
- hooks, scripts, workflows and configuration are Apache-2.0, like all code;
- agent skills and other texts are CC BY 4.0, like the catalogue.

An organisation names the licence of its own components the same way; for scaffolds, a licence
that lets the copy belong to the repository is the practical choice.

## Catalogue components

The components of the packs `core` and `software` apply wherever their scope covers a repository;
the pack `reference` holds the reference implementation and applies only when an organisation adopts
it. No rule requires a component (decision 0005 of the project).

| Component | Kind | Delivery | Licence | Implements |
| --- | --- | --- | --- | --- |
| [`decision-record`](../kit/decision-record/) | template, in English and German | scaffold, to `{{decisions_dir}}/template.md` | CC0-1.0 | `DOC-7` |
| [`handbook-core`](../kit/handbook-core/) | config | reference, the agents' core to `.agents/handbook.md` | the release's | `AGT-3` |
| [`review-deviations`](../kit/review-deviations/) | skill in the [Agent Skills](https://agentskills.io/) format | reference, to `{{skills_dir}}/review-deviations/SKILL.md` | CC-BY-4.0 | `PRE-1` |
| [`editorconfig`](../kit/editorconfig/) | config, pack `software`, kind `code` | reference, to `.editorconfig` | Apache-2.0 | – |
| [`agents-entry`](../kit/agents-entry/) | check: `AGENTS.md` tells agents to read `.agents/handbook.md`, and that path resolves | runs in every repository | Apache-2.0 | `AGT-3` |
| [`no-secret-files`](../kit/no-secret-files/) | check: no `.env` file (but `.env.example`), private key (`id_*`, and `.pem` or `.key` files that hold one) or key store (`.p12`, `.pfx`, `.jks`, `.keystore`) is tracked or waiting to be committed; Git runs with `core.fsmonitor` off, and a working tree Git cannot read makes the check fail to run | runs in every repository | Apache-2.0 | `SEC-1` |

The pack `reference`:

| Component | Kind | Delivery | Licence | Implements |
| --- | --- | --- | --- | --- |
| [`check-script`](../kit/check-script/) | script `scripts/check`: verifies the vendored releases and fails until the real gate is added | scaffold | CC0-1.0 | `CODE-1`, `CODE-8` |
| [`check-workflow`](../kit/check-workflow/) | workflow for GitHub Actions: the whole gate as one step in the Nix dev shell; option `check_on` for its triggers | scaffold, kind `code` | CC0-1.0 | `CI-1` to `CI-3` |
| [`git-hooks`](../kit/git-hooks/) | hooks `commit-msg` (Conventional Commits, own types from `git config handbook.commitTypes`) and `pre-commit` (no commits on `main` with `git config handbook.protectMain true`) | reference, to `.githooks/` | Apache-2.0 | `GIT-1`, `GIT-2` |
| [`nix-flake`](../kit/nix-flake/) | config: a flake with a dev shell that has Git, vendir and Python with PyYAML (the requirement of `update-gate`) and sets `core.hooksPath` to `.githooks` | scaffold | CC0-1.0 | `CODE-9`, `CODE-2` |
| [`envrc`](../kit/envrc/) | config for direnv: `use flake` | scaffold | CC0-1.0 | `CODE-9` |
| [`gitignore`](../kit/gitignore/) | config: `.env` files except `.env.example`, editor files, Nix results, agents' worktrees | scaffold | CC0-1.0 | `SEC-1`, `AGT-8` |
| [`renovate-preset`](../kit/renovate-preset/) | config: the Renovate preset of the handbook release, filled with `update_schedule`, `min_release_days` and its option `update_timezone` | fetched, from `kit/renovate-preset/default.json` | Apache-2.0 | `DEP-1`, `DEP-2`, `GIT-3` |
| [`renovate-config`](../kit/renovate-config/) | config: `renovate.json` that extends that preset on GitHub at the release's tag, `github>{{release_name}}//dist/kit/renovate-preset/default#v{{release_version}}` | scaffold | CC0-1.0 | `DEP-1` |
| [`claude-md`](../kit/claude-md/) | config: `CLAUDE.md` with `@AGENTS.md` | scaffold | CC0-1.0 | `AGT-1` |
| [`claude-settings`](../kit/claude-settings/) | config: `.claude/settings.json` that denies Claude Code reading and editing `.env` files and keys | scaffold | CC0-1.0 | `SEC-1` |
| [`renovate-pin`](../kit/renovate-pin/) | check: `renovate.json` extends the preset at the version of the vendored handbook release | runs in every repository | Apache-2.0 | `DEP-1` |
| [`hooks-path`](../kit/hooks-path/) | check: `flake.nix` points Git at `.githooks`, and the `commit-msg` hook is there | runs in every repository | Apache-2.0 | `GIT-1` |
| [`workflow-pins`](../kit/workflow-pins/) | check: every workflow sets its token's permissions and `concurrency` and pins actions by full commit SHA, every job with steps sets `timeout-minutes` (a job that calls another workflow is excepted), and every `actions/checkout` step sets `persist-credentials: false`; warnings, read line by line | runs in every repository | Apache-2.0 | `CI-2` |
| [`deny-rules`](../kit/deny-rules/) | check: `.claude/settings.json` denies reading `.env` files and keys; warnings only | runs in every repository | Apache-2.0 | `SEC-1` |
| [`update-gate`](../kit/update-gate/) | check: every workflow for the update service's branches runs the whole gate as one unconditional step, without path filter, secrets or write rights; a defect is an error, which counts while `CI-3` is a `SHOULD` rule only with `[kit] strict`; needs PyYAML | runs in every repository | Apache-2.0 | `CI-3` |

The preset stays in the organisation's handbook release, which its handbook repository commits and
tags; every repository's `renovate.json` extends it at that tag, for example
`github>example-co/handbook//dist/kit/renovate-preset/default#v1.4.0`, and Renovate raises the tag
together with the vendored handbook (its managers `renovate-config` and `vendir`). Renovate raises
the tag of a `github>` preset only, not of a `local>` one; an organisation on another platform
replaces `renovate-config` with a `renovate.json` of its own.

[common-releases]: ../external/common/spec/releases.md
[common-releases-licences]: ../external/common/spec/releases.md#licences
[common-tooling-checks]: ../external/common/spec/tooling.md#checks
