# Kit

A handbook release carries more than rules: files that help a repository follow them, such as an
agent skill, a hook, a configuration preset, a template or a workflow. The kit is the set of these
files, one component per folder, modelled on Dev Container Features and Agent Skills. Components
work in any field.

## Components

A component MUST be a folder `kit/<id>/` with a `component.toml`, valid against
[`component.schema.json`](../schemas/v1/component.schema.json), and the files it names. The
catalogue's components live in `kit/` of handbook-base; an organisation adds its own in `kit/` of
its handbook repository, with IDs that start with `x-`.

<!-- validate: component.schema.json -->
```toml
id = "review-deviations"
kind = "skill"
pack = "agents"
description = "An agent skill that checks the rules and deviations a change touches before it is made."
licence = "CC0-1.0"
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
| `licence` | for own files | The SPDX identifier of the licence of the component's own files, see [licences](#licences). A component whose targets are all `release` files needs none: those files carry the release's licence, and `check` warns that a licence named there is not used. |
| `applies_to` | yes | Repository kinds and visibility, as for [rules](rules.md#fields). |
| `implements` | no | IDs of the rules the component helps to follow. A component never replaces a rule: a repository that deselects it still follows the rule some other way. |
| `delivery` | yes, except for a check | `reference`, `scaffold` or `fetched`, see below; a check is always `reference`. |
| `replaces` | no | Own components only: the catalogue component this one takes the place of. |
| `options` | no | Parameters of the component, declared like [rule parameters](rules.md#parameters). |
| `targets` | yes, except for a check | Files to deliver: `source`, a file of the component, or `release`, a file the build writes for the rules (such as `agents/handbook.md`); and `path`, relative to the repository. With delivery `reference`, `link` may take their place: a folder of the repository itself that `path` links to, such as its skills folder. With delivery `fetched`, a target names only its `source`. |
| `run` | for a check | The file of the component that the audit runs for each repository. |
| `templated` | no | Sources whose `{{parameters}}` the build fills in. Other files are copied byte for byte. |
| `executable` | no | Sources that are executable, such as hooks and scripts. |
| `requirements` | no, only for a Python check | Python packages the check needs beyond the standard library, each a distribution name with an optional minimum version (`"pyyaml>=6"`), see [checks](#checks). |
| `network` | no, only for a check | `true` if the check needs the network; the audit runs it only with `audit --network`. |
| `git` | no, only for a check | `true` if the check needs a Git working tree; the audit skips it for a folder without one, such as a copy without `.git` or one in an ignored folder of a repository. |
| `level` | no, only for a check | `error` lets the check report errors also about `SHOULD` rules, `warning` never lets it report one; by default an error counts only about a `MUST` rule. |
| `aspects` | no, only for a check | The aspects its findings carry in `aspect`, such as `gate` and `safety`, which an explanation can name one by one (see [checks](#checks)). |

### Parameters

Options share one namespace with the parameters of rules: an option with the name of a rule
parameter MUST declare the same `default`, `enum`, `order` and, where both state it,
`per_repository`, and an organisation sets both in `[params]` of `handbook.toml`. An option that a
rule declares `per_repository`, such as `check_command`, takes the repository's value from its
declaration when the audit runs the check; every other option has the handbook's value. A target
path or a templated file MAY use the parameters of rules and the component's own options, not the
options of other components.

A value that is no text, such as the list of `manual_runtimes`, is written as JSON. Written in
quotes, `"{{manual_runtimes}}"`, the placeholder is replaced together with its quotes, so a JSON
template stays valid JSON: `"matchPackageNames": "{{manual_runtimes}}"` becomes
`"matchPackageNames": ["node"]`; a text value keeps its quotes.

An option MAY follow a parameter: `default_when` lists `{ param, value, default }`, and the first
entry whose parameter has that value gives the option its default, such as the triggers of the check
workflow, which follow from `ci_runs`. A value in `[params]` comes before it.

The build also fills in the [built-in parameters](rules.md#parameters), such as
`{{release_version}}`, in templated files and target paths as in rule texts.

Only a name of lower-case letters, digits and underscores in double braces, such as
`{{decisions_dir}}` or `{{ ci_image }}`, and not preceded by `$`, is a parameter; an undeclared
one is an error. Anything else in braces stays as it is: expressions such as
`${{ github.ref == 'refs/heads/main' }}` or `${{ runner }}` of a workflow, and Jinja expressions
with dots, filters or operators. A plain `{{ name }}` in a templated file is always a parameter,
so a templated file that needs Jinja-style variables of its own uses other names for them, or
the file is not templated.

Paths are joined as written and then normalised, so `{{decisions_dir}}/template.md` works with and
without a final slash in the value. A path MUST stay inside the repository and MUST NOT lie in
`.git/` or in the folder of the vendored handbook; two components with the same target path are an
error. A target MAY say `visibility = "private"` or `"public"` and then counts only for those
repositories; a component with one target for each delivers one path with two files, as
`renovate-config` does. A target MAY also say `kind = ["infra"]`, a list of repository kinds. It
then counts only for repositories of one of them, where it takes the place of the component's target
for the same path without `kind`; two targets with `kind` for one path need different visibilities.
A hook therefore goes to a folder such as `.githooks/` that the repository names in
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
  rule, since a `SHOULD` rule is a recommendation. The audit holds it to
  that: an error about a rule that is no `MUST` rule (the rule the finding names, else every rule in
  `implements`) becomes a warning, unless the organisation says `level = "error"` in the component;
  `level = "warning"` turns every error into a warning. The errors of a check that implements no
  rule are warnings, and errors only with `audit --strict`.
- A Python check SHOULD need only the standard library. One that needs more lists the packages in
  `requirements`. The auditor provides them in the environment of the Python that runs the audit;
  nothing is ever installed from or taken out of an audited repository. A check whose requirements
  are missing could not run, a finding that names them.
- A check uses no network unless it says `network = true`; the audit runs such a check only with
  `audit --network` and skips it otherwise. It runs like every other check, with the same small
  environment.
- A check that can say nothing without Git, such as one about what would be committed, says
  `git = true`. For a folder that is no Git working tree, the audit skips it and says so, a warning
  with `audit --strict`, instead of reporting it as passed. A copy in an ignored folder of a
  repository is none either, because Git lists none of its files. A `.git` of the folder that leads
  nowhere is no reason to skip: the check runs and says that it could not.

A check finds mistakes of people and agents who follow the handbook in good faith; it is no security
boundary against someone who controls the repository and wants to deceive it, which review of
changes and the permissions of the Git platform cover ([threat model](deviations.md#threat-model)).

A check is code of the organisation, and the audit runs it on the auditor's machine, so it runs
only checks of its own handbook release, which must verify against its manifest: the one it builds
from the profile into a temporary folder, a built release outside every audited repository, or the
release that the running tool itself belongs to, as when a repository audits itself with its
vendored release. Whoever starts that tool runs the code of that release anyway. A release vendored
in an audited repository that the running tool does not belong to runs no check, since a matching
manifest proves only that a folder is unchanged since someone wrote it; its checks are skipped with
that reason. The audited repository is input that the check reads; it only chooses
which checks apply to it, through its kinds, visibility and `kit.deselect`, and the options come
from the handbook, except those that describe the repository: the parameters a rule declares
`per_repository`, such as `check_command`, which take the repository's value from its declaration
as text, never as code.

The audit runs a check when it applies to the repository and the repository does not deselect it,
and skips it when no rule in `implements` applies to the repository, when it needs the network and
`audit --network` is not given, or when it needs a Git working tree and gets none; `audit
--no-checks` skips every check. A check also runs where the repository deviates from the rules it
checks. A finding about a rule (the rule it names, else every rule in `implements`) becomes a note
and does not count where an exception covers the rule for the repository, where the rule does not
apply to it, or where an explanation of the rule names the check in its `checks`; an explanation
without `checks` leaves the findings of every check at their level, and the finding says that the
rule is explained. A check that declares `aspects` marks its findings with one of them, and an
explanation that names `<check>:<aspect>` silences only the findings of that aspect; a finding
without an aspect, and a check that could not run, only for an explanation that names the whole
check. So an explanation of CI-3 does not silence what `update-gate` finds about secrets or write
rights unless it names `update-gate`: a repository that runs its gate in parts on purpose names
`update-gate:gate`, and the findings of the aspect `safety` keep their level. It starts the check as
[checks in tooling][common-tooling-checks] describe: with the repository as working directory, a
small environment without the auditor's secrets, a search path of only absolute folders outside the
repository, a Python check isolated from the repository's and the user's modules, and limits on the
time it runs and the output the audit reads. A check therefore never runs commands by a relative
path: its working directory is untrusted input. The environment and the limits of the reference tool
are in [its documentation](../docs/reference-tool.md#checks).

Each finding of a check names the check and starts its `where` with the repository. A check that
cannot be started, runs out of time, exits with 2, prints more than the audit reads or anything but
one valid findings object, names another `tool`, a `command` other than `check` or another `target`
than the repository's absolute path, names a rule in `rule` that it does not implement, lacks its
`requirements`, or whose exit code disagrees with `ok` becomes one finding at the repository, which
counts like an error the check would have reported: an error where it checks a `MUST` rule or says
`level = "error"`, a note where the repository explains every rule it checks, and otherwise a
warning (an error with `audit --strict`); the audit goes on. So a check that guards a `MUST` rule
cannot pass by flooding its output or running out of time. The conformance report lists every check
of the handbook per repository as passed, failed, could not run or skipped, with the reason of a
skip: deselected, does not apply, the rules it checks do not apply to the repository, it needs the
network without `--network`, it needs a Git working tree and the folder is none, `--no-checks`, the
release lies in an audited repository and the tool is not its own, or the release could not be
built.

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

On a system without symbolic links, a copy of the vendored file with the same content counts like
the link; it is copied again after an update of the release. A link that Git checked out as a small
text file is reported ([on Windows](../docs/reference-tool.md#symbolic-links-on-windows)).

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

`apply` reads `repository.toml`, verifies the vendored release and validates its `kit.json`. It
creates the links of the applicable `reference` components, copies missing `scaffold` targets and
copies the licence texts that the repository's `LICENSES/` lacks, of the handbook release and of
every other vendored release it finds next to it and in `external/` (a folder with a
`manifest.json`, such as the brand's), and of the repository's own sources: a licence that the
repository names (in `REUSE.toml`, `.license` files or headers) and keeps as `<licence>.txt`
elsewhere, such as `src/fonts/OFL-1.1.txt` of a brand. The repository's own files are, in a Git
working tree, those that Git tracks or would track, and otherwise the files outside the folders of
tools ([own files](../docs/reference-tool.md#-apply)). It never overwrites a file and
judges every path on its resolved form: nothing is written through a folder link that leads out of
the repository, into `.git/` or into the vendored handbook, whatever the spelling or case of the
path. A path that already exists is kept and, for a `reference` component, reported as a problem,
and a path that cannot be written is reported and the other targets are still handled. A target with
`link` is created last and only when the folder it names exists; whatever is at its path already
belongs to the repository and stays, without a problem. `apply` leaves out the scaffold of
`check-script` in a repository whose `check_command` names another gate.

`apply` cleans up only after earlier releases: it replaces a link to the source of a component that
is a `scaffold` today by a copy, and removes a link into the vendored handbook whose file the
release no longer ships, with the folder that this leaves empty. It removes nothing else, also no
licence text ([licences][common-releases-licences]). The handbook
repository applies the kit to itself like every other repository, once it has vendored its own
release: first `build`, then vendor, then `apply` ([consuming
repositories](profiles.md#consuming-repositories)). `--check` changes nothing and fails when a link
is missing or wrong. A deleted scaffold comes back with the next `apply`; to stop that, deselect the
component.

The [audit](deviations.md#audit-and-conformance-report) lists the components with their licences,
the rules they implement and what they replace. It reports missing and wrong links, links checked
out as text files, links into the vendored handbook whose file the release no longer ships (such as
those of a removed component), missing licence texts, a broken link and a target outside the
repository as warnings, which `audit --strict` makes errors. A scaffold copy that differs from the
original in the release is a note: the copy belongs to the repository, and the note says where to
compare it when the release changes.

## Licences

Each component names the licence of its files, and the build ships the licence text of every
component it ships ([licences][common-releases-licences]). The whole kit of Open Conventions is
CC0-1.0 (decision 0031 of the project): a file that a repository copies or links from it belongs
to that repository, without attribution, whether it is a template, a hook, a check or a skill.

An organisation names the licence of its own components; for files that become part of a
repository, a licence that lets them belong to it is the practical choice.

## Catalogue components

The components of the packs `core`, `agents` and `software` apply wherever their scope covers a repository;
the pack `reference`, the reference kit, holds optional components for Nix, Git hooks, GitHub
Actions, Renovate and Claude Code and applies only when an organisation adopts it. No rule requires
a component (decision 0005 of the project).

| Component | Kind | Delivery | Licence | Implements |
| --- | --- | --- | --- | --- |
| [`handbook-core`](../kit/handbook-core/) | config | reference, the agents' core to `.agents/handbook.md` | the release's | `AGT-3` |
| [`review-deviations`](../kit/review-deviations/) | skill in the [Agent Skills](https://agentskills.io/) format | reference, to `{{skills_dir}}/review-deviations/SKILL.md` | CC0-1.0 | `PRE-1` |
| [`editorconfig`](../kit/editorconfig/) | config, pack `software`, kind `code`: UTF-8, LF, final newline and space indentation, and every setting `unset` for `external/**` and `vendir.lock.yml`, so editors leave vendored releases as they are; the repository changes the rest as it needs | scaffold, to `.editorconfig` | CC0-1.0 | – |
| [`agents-entry`](../kit/agents-entry/) | check: `AGENTS.md` tells agents to read `.agents/handbook.md`, and that path resolves | runs in every repository | CC0-1.0 | `AGT-3` |
| [`no-secret-files`](../kit/no-secret-files/) | check: no `.env` file (but the [templates](#templates-of-env-files)), private key (`id_rsa`, `id_ed25519` and the like; `id_*`, `ssh_host_*_key`, `.pem`, `.key`, `.p8`, `.ppk` and `.agekey` files that hold one; and a file of any name that is nothing but one, below a test folder as a note) or key store (`.p12`, `.pfx`, `.jks`, `.keystore`) is tracked, also only in the index, or waiting to be committed; a working tree Git cannot read, also a `.git` that leads nowhere, makes the check fail to run, and a folder that is none is skipped | runs in every repository | CC0-1.0 | `SEC-1` |
| [`external-releases`](../kit/external-releases/) | check, pack `software`: every folder in `external/` or filled by `vendir.yml` that holds a `manifest.json` matches it, a release vendored in part (`includePaths`, `excludePaths`) as that part. A folder without a manifest is an error where its `SHA256SUMS` lists one, a warning where `vendir.yml` takes a whole Git source, or its `dist/`, at a release tag, and a note where it takes a part without the manifest, also through `excludePaths`; a folder that `vendir.yml` names and that is missing is a warning; the handbook release is left to the audit | runs in every repository | CC0-1.0 | `CODE-8` |

The pack `reference`:

| Component | Kind | Delivery | Licence | Implements |
| --- | --- | --- | --- | --- |
| [`check-script`](../kit/check-script/) | script `scripts/check`: verifies the vendored releases, a release that `vendir.yml` takes in part as that part, runs `apply --check` and the audit, and fails until the real gate is added | scaffold | CC0-1.0 | `CODE-1`, `CODE-8` |
| [`check-workflow`](../kit/check-workflow/) | workflow for GitHub Actions: the whole gate as one step in the Nix dev shell; its triggers follow from `ci_runs`, or from the option `check_on` | scaffold, every kind | CC0-1.0 | `CI-1` to `CI-3` |
| [`claude-skills`](../kit/claude-skills/) | config: the link `.claude/skills` to `{{skills_dir}}`, so that Claude Code finds the same skills as other agents | reference, a link inside the repository | the release's | `AGT-5` |
| [`git-hooks`](../kit/git-hooks/) | hooks `commit-msg` (Conventional Commits, own types from `git config handbook.commitTypes`) and `pre-commit` (no commits on `main` with `git config handbook.protectMain true`) | reference, to `.githooks/` | CC0-1.0 | `GIT-1`, `GIT-2` |
| [`nix-flake`](../kit/nix-flake/) | config: a flake with a dev shell that has Git, vendir, REUSE and Python with `jsonschema` (for `handbook.py`) and PyYAML (the requirement of `update-gate`), and sets `core.hooksPath`, which every worktree shares, to `.githooks` unless it names a folder that a worktree still has | scaffold | CC0-1.0 | `CODE-9`, `CODE-2` |
| [`envrc`](../kit/envrc/) | config for direnv: `use flake` | scaffold | CC0-1.0 | `CODE-9` |
| [`gitignore`](../kit/gitignore/) | config: `.env` files except the templates, editor files, Nix results, agents' worktrees | scaffold | CC0-1.0 | `SEC-1`, `AGT-8` |
| [`renovate-preset`](../kit/renovate-preset/) | config: the Renovate preset of the handbook release, filled with `update_schedule`, `min_release_days` and its options `update_timezone`, `rebase_when` (`auto`, `conflicted`, `behind-base-branch`, `never`) and `manual_runtimes` (package names whose majors the service does not propose) | fetched, from `kit/renovate-preset/default.json` | CC0-1.0 | `DEP-1`, `DEP-2`, `GIT-3` |
| [`renovate-config`](../kit/renovate-config/) | config: `renovate.json` that extends that preset on GitHub at the release's tag, `github>{{release_name}}//{{release_dir}}kit/renovate-preset/default#v{{release_version}}`, where the option `release_dir` is the folder of the built release in the handbook's repository, `dist/` or, with that `handbook_dir`, `dist/handbook/`; for the kind `infra` with a rule that switches automatic merging off and a weekly lock file maintenance; in a public repository also `"fetchChangeLogs": "off"`, since Renovate would copy the release notes of private repositories into public pull requests | scaffold | CC0-1.0 | `DEP-1`, `DEP-2` |
| [`dependency-maintenance`](../kit/dependency-maintenance/) | skill in the [Agent Skills](https://agentskills.io/) format: the run over the update pull requests that Renovate does not merge by itself | reference, to `{{skills_dir}}/dependency-maintenance/SKILL.md` | CC0-1.0 | `DEP-2` |
| [`claude-md`](../kit/claude-md/) | config: `CLAUDE.md` with `@AGENTS.md` | scaffold | CC0-1.0 | `AGT-1` |
| [`claude-settings`](../kit/claude-settings/) | config: `.claude/settings.json` that denies Claude Code reading and editing `.env` files and keys, also the private keys of SSH and SOPS in the home folder, and decrypting with `sops` or `age`; for the kind `infra`, it also asks before `ssh`, `scp` and `rsync` | scaffold | CC0-1.0 | `SEC-1` |
| [`renovate-pin`](../kit/renovate-pin/) | check: the configuration of Renovate extends the preset at its place (`release_dir`) and at the version of the vendored handbook release, in a public repository sets `fetchChangeLogs`, and for the kind `infra` lets no update merge itself | runs in every repository | CC0-1.0 | `DEP-1`, `DEP-2` |
| [`hooks-path`](../kit/hooks-path/) | check: `flake.nix` points Git at `.githooks`, the `commit-msg` hook is there, and `core.hooksPath` names no missing folder; a note where there is no `.git` to ask | runs in every repository | CC0-1.0 | `GIT-1` |
| [`workflow-pins`](../kit/workflow-pins/) | check: every workflow sets its token's permissions, not `write-all`, and `concurrency`, does not run on `pull_request_target`, and pins actions by full commit SHA and `docker://` images by digest, as do the actions in `.github/actions/`, every job with steps sets `timeout-minutes` (a job that calls another workflow is excepted), and every `actions/checkout` step sets `persist-credentials: false`; an unpinned action or image, a token without permissions or with all, and `pull_request_target` are errors, the rest warnings | runs in every repository | CC0-1.0 | `CI-2` |
| [`deny-rules`](../kit/deny-rules/) | check: `.claude/settings.json` denies reading `.env` files and keys (warnings), also with broader rules; a note lists the other rules of `claude-settings` that nothing covers, never the exemptions with `!`, and a warning those against decrypting where the repository has a `.sops.yaml` | runs in every repository | CC0-1.0 | `SEC-1` |
| [`update-gate`](../kit/update-gate/) | check: every workflow for the update service's branches runs the whole gate as one unconditional step (aspect `gate`), without path filter (`gate`), secrets, write rights or `pull_request_target` (`safety`); a defect is an error; the gate command is `check_command`, the repository's own where it sets one; needs PyYAML | runs in every repository | CC0-1.0 | `CI-3` |

The preset stays in the organisation's handbook release, which its handbook repository commits and
tags; every repository's `renovate.json` extends it at that tag, for example
`github>example-co/handbook//dist/kit/renovate-preset/default#v1.4.0`, and Renovate raises the tag
together with the vendored handbook (its managers `renovate-config` and `vendir`). Renovate raises
the tag of a `github>` preset only, not of a `local>` one; an organisation on another platform
replaces `renovate-config` with a `renovate.json` of its own.

Rules of its own for the update service, such as one more group, go into an own component of
delivery `fetched` with a second preset, such as `kit/x-renovate-rules/default.json`, which every
`renovate.json` extends after the catalogue's preset at the same tag; `renovate-pin` accepts every
preset of the handbook release at the release's tag. An organisation replaces `renovate-config`
with its own `renovate.json` that extends both, so new repositories get both. The common case, the
majors of a runtime by hand, is the option `manual_runtimes`.

### Templates of `.env` files

`no-secret-files`, `claude-settings` and `gitignore` share one list of templates with placeholders,
which are no secrets (rule SEC-1): `.env.example`, `.env.*.example` (one per stage, such as
`.env.production.example`), `.env.sample` and `.env.template`. Every other `.env.*` file counts as
one that holds a secret, also `.env.example.local`. In the Claude Code settings, an exemption such
as `Read(!**/.env.example)` exempts a file from the rules before it in the same file only, not
from rules of other settings files, so a repository that adds the kit's rules to its own settings
by hand keeps each exemption after the rule it exempts from.

[common-releases-licences]: ../external/common/spec/releases.md#licences
[common-tooling-checks]: ../external/common/spec/tooling.md#checks
