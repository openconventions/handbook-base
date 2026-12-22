# Handbook (handbook-base)

The details are in the specification of handbook-base, which every release carries in `spec/`:
[profiles](../../../spec/profiles.md), [deviations](../../../spec/deviations.md) and
[kit](../../../spec/kit.md); once vendored, they are in `external/handbook-base/spec/`. The
findings and exit codes of every tool are defined in [tooling][common-tooling] of common, which
every release carries in `spec/common/`. The commands below use `example-co` and `2026 Example Co`
where the operator's answers go.

## Start the handbook repository

```sh
# A copy of handbook-base to run init from: the latest release tag in a temporary folder, or a dist/
# you have; the highest tag without a pre-release suffix
tag=$(git ls-remote --tags --refs https://github.com/openconventions/handbook-base 'v*' |
  sed 's|.*refs/tags/||' | grep -v -- - | sort -V | tail -n 1)
git clone --depth 1 --branch "$tag" https://github.com/openconventions/handbook-base "../handbook-base-$tag"
python3 "../handbook-base-$tag/dist/tools/handbook.py" init handbook \
  --name "Example Co" --language en --licence CC-BY-4.0 --copyright "2026 Example Co" \
  --packs core,software --release example-co/handbook --visibility private
cd handbook
vendir sync                    # vendors handbook-base into external/handbook-base/
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py build .    # writes dist/
```

- `init` pins handbook-base in `vendir.yml` to the tag of its own release; `--source <URL>
  --ref vX.Y.Z` names another tag, `--source <path to dist/>` a local folder, which vendir reads
  as a `directory:` source (`directory: { path: ../handbook-base-vX.Y.Z/dist }`).
- `init` takes the repository's name from `--repository`, else the Git remote `origin`, else the
  main working tree; check `repository.toml` when you run it in a worktree or a temporary folder.
- `init` writes `AGENTS.md`, `README.md` and `CHANGELOG.md` in the handbook's language, and
  `.gitattributes`, which keeps LF line endings so that releases verify on every system.
- `init` refuses a folder that is not empty; `--force` adds only the missing files.
- For a licence that handbook-base does not ship (any `LicenseRef-…`), `init` writes a
  placeholder into `LICENSES/`; `check` warns until the text the operator supplies replaces it.

### Without vendir

Copy the `dist/` folder of the tag unchanged into `external/handbook-base/`, keeping the
executable bits (`cp -R` on Linux and macOS keeps them; on Windows the bit does not exist and is
not checked), then verify it:

```sh
python3 external/handbook-base/tools/oc_release.py verify external/handbook-base
```

The same works for every release: the organisation's handbook in `external/handbook/`, the brand
in `external/brand/`. To update, delete the folder and copy the new release.

## Fill in the skeleton

Only with the operator's answers, running `check . --json` after each change:

- `[params]` in `handbook.toml`: `init` lists the parameters of the chosen packs as comments with
  their defaults; set `git_autonomy` and whatever else the operator chose.
- Own rules in `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, written in the handbook's language
  (`X-HW-1.de.md` for a German handbook), with `id`, `pack`, `level`, `revision`, `title` and
  `short`; `applies_to` and `status` are optional, and no field has a length limit. Own kit
  components go in `kit/x-<id>/`, also own checks of kind `check` that the audit runs in every
  repository; labels and translations in `locales/` and
  `translations/` (profiles, kit). Catalogue components the organisation does not want go into
  `[kit] deselect` of `handbook.toml`.
- The organisation's details on a catalogue rule, such as which preset or tracker it uses, go into
  an amendment `amend/<ID>.<lang>.md` in the handbook's language, not into an own rule: a `+++`
  front matter with `rule`, optionally `applies_to` (the repository kinds and visibility the text
  is for) and `widen` (the rule applies to more repositories), then the text without first- or
  second-level headings. Any catalogue rule can be amended; on a `MUST` rule an amendment only
  adds obligations, and loosening one needs an exception. An own rule is changed in its own file
  ("Amendments" in profiles).
- The agents' core, which every session loads, has the `MUST` rules and the catalogue's core rules
  and says when to read which area file; the other rules are followed only when the agent reads their
  file. Keep it short: ask the operator which rule agents broke or could not guess before adding one
  with `add` in `[settings.core]`, and mark an own rule with `core = true` only when it counts for
  every task. Give an own area its `when` in `[areas]`. An amendment's `short` shows only on a rule
  that is in the core; an amendment of a `MUST` rule needs one, or the core does not show it.
- How the build writes for agents and for people: `[settings.core]` (also a budget of the core in
  lines or words) and `[settings.docs]` (the emoji style and its legend, which the overview page
  `docs/handbook.md` shows); see "Two audiences" in profiles. Own titles of catalogue areas go
  into `[areas]` under the area key, and text that is no rule into `pages/<key>.md` ("Own pages"
  in profiles).
- Own checks of kind `check`: list the Python packages a check needs in `requirements` and install
  them into the Python that runs the audit (a virtual environment or `python3.withPackages`, not
  `PYTHONPATH`); a check that needs the network says `network = true` and runs only with `audit
  --network`; findings name their rule in `rule`, and an error about a `SHOULD` rule counts only
  with `level = "error"` in the component (checks in kit). A check whose errors the organisation
  wants to count also about `SHOULD` rules, from the catalogue such as `update-gate` or an own one,
  goes into `[kit] strict` of `handbook.toml`.
- Deviations of the whole organisation in `exceptions.toml`: an exception for a `MUST` rule, and
  for a `SHOULD` rule only a lasting departure as an explanation (with `checks` for the checks whose
  findings about it belong to it); an exception for a `SHOULD` rule counts as well. Each has `rule`,
  `scope` and a `reason`. An entry for a `MAY` rule or a rule outside the packs is only a warning,
  one for a retired rule a note that the build leaves out. An exception may add what the
  organisation's governance asks for: `approver` (a role the operator names), `risk`,
  `mitigation`, `granted`, `expires` (the audit warns 30 days before; there is no longest duration)
  and the rule's `revision`, so a later revision asks for a review.
- `CHANGELOG.md` with a section `## [<VERSION>]` per release is recommended; `check` warns about a
  missing one.

### Skills for every agent

Kit components of the kind `skill` are linked into `params.skills_dir`, by default
`.agents/skills/`. Agents that read another folder, such as Claude Code with `.claude/skills/`,
find them when the repository links that folder to it, which `apply` does with the pack `reference`
(`ln -s ../.agents/skills .claude/skills` does it by hand), or when the organisation sets
`skills_dir = ".claude/skills/"` for all repositories. Commit the link; on Windows it needs symbolic
links (below).

### The reference kit

The pack `reference`, the reference kit, adds optional kit components (kit, "Catalogue components"):
`scripts/check`, a check workflow for GitHub Actions, Git hooks in `.githooks/`, a Nix flake with
`.envrc`, a `.gitignore`, `CLAUDE.md` with `.claude/settings.json`, and a Renovate preset with the
`renovate.json` that extends it. Adopt it only where the organisation uses these tools; its
[texts](../../../spec/rules.md#texts-of-packs) below the rules also say how this setup follows them,
so write no amendment that repeats them; leave out single components with `[kit] deselect`, and with
a component also its check (`hooks-path` with `nix-flake` or `git-hooks`, `renovate-pin` with
`renovate-config`, `deny-rules` with `claude-settings`).

- The `renovate.json` it writes extends the preset of the handbook release on GitHub,
  `github>` plus the `[release]` name, at the tag `v<VERSION>`; so the handbook repository commits
  its `dist/` and tags each release `v<VERSION>`. On another platform, replace the component
  `renovate-config` with an own one, because Renovate raises the tag only of a `github>` preset.
- With `ci_runs = "releases-and-updates"`, set `check_on` to
  `{ push: { branches: ["renovate/**"], tags: ["v*"] }, workflow_dispatch: {} }` so the check
  workflow runs only for the update service's branches, version tags and on demand, and consider
  `rebase_when = "conflicted"`, so a red branch of the service is not rebuilt on every change of
  `main`.
- Runtimes whose version stands in several places, such as Node.js, go into `manual_runtimes`
  (`["node", "@types/node", "docker.io/library/node"]`), so the preset proposes no majors of them.
  Other rules of the organisation for the update service go into an own `fetched` component with a
  second preset that every `renovate.json` extends after the catalogue's (kit, "Catalogue
  components").
- After `apply`, run `nix flake lock` and commit `flake.lock`; replace the last two lines of
  `scripts/check` with the repository's real gate.

## The handbook repository follows its own release

After the first green build, remove the `#` of the `handbook` entry at the end of `vendir.yml`,
then:

```sh
vendir sync                    # vendors dist/ into external/handbook/
python3 external/handbook-base/tools/handbook.py apply .
python3 external/handbook-base/tools/handbook.py apply . --check
```

`apply` links `.agents/handbook.md` and the agent skills, copies scaffolds such as the decision
record template and the licence texts the repository lacks. Commit `dist/`, `external/` and the
links together. Tag the release `v<VERSION>` when the operator says so.

## Every other repository

From the handbook repository, for each repository the operator named:

```sh
python3 external/handbook-base/tools/handbook.py init-repository ../website \
  --kind code,docs --visibility public --source dist \
  --licence Apache-2.0 --copyright "2026 Example Co"
(cd ../website && vendir sync)
python3 external/handbook-base/tools/handbook.py apply ../website
```

- `--source dist` vendors the local build as a `directory:` source; once the handbook is
  published, use its Git URL and tag: `--source https://git.example.com/example-co/handbook --ref
  v1.0.0`.
- `--licence` and `--copyright` name the licence of the repository's own files; `init-repository`
  then writes `REUSE.toml` and the licence text. It always writes `repository.toml`,
  `.gitattributes` and an `AGENTS.md` with a section "Commands" and a line that says where the
  deviations are, in the handbook's language.
- An existing `vendir.yml`, `REUSE.toml` or `AGENTS.md` is kept: add the `handbook` entry, the
  annotation or the instruction to read `.agents/handbook.md` by hand where the output says so.
- `apply` copies the licence texts of every vendored release it finds (`external/*/`), so `reuse
  lint` passes.
- Deviations of a single repository from `SHOULD` rules are `[[explanation]]` entries in its
  `repository.toml`, each with `rule`, a `reason` that is not empty and optionally the rule's
  `revision`. An explanation silences no check by itself: name in `checks` the checks whose findings
  about the rule belong to the deviation (`checks = ["update-gate"]`), or only one aspect of a check
  (`checks = ["update-gate:gate"]` for a gate split into jobs on purpose, while the findings about
  secrets and write rights still count); the findings of every other check keep their level. A
  deviation from a `MUST` rule needs only an exception in the organisation's `exceptions.toml` whose
  scope covers the repository; `repository.toml` does not repeat it.
- A repository whose gate has another name than the handbook's `check_command`, such as `npm run
  check` or `nix flake check --print-build-logs`, sets `check_command` under `[params]` of its
  `repository.toml`: the parameter describes the repository, so that is no deviation, and
  `update-gate` checks the workflow against that command. `apply` then copies no `scripts/check`; the
  workflow of the kit keeps the handbook's value, so change its copy by hand.
- A repository that needs a stricter value of a parameter than the organisation, such as
  `git_autonomy = "propose"`, sets it under `[params]` of its `repository.toml` and names it in its
  `AGENTS.md`; that is no deviation. A looser value fails the audit only for a parameter that a
  `MUST` rule uses, such as `git_autonomy`, unless an exception covers it; otherwise it is a
  warning.
- The release ships `tools/handbook.py`, so the repository checks itself without the handbook
  repository: `python3 external/handbook/tools/handbook.py apply . --check` and
  `python3 external/handbook/tools/handbook.py audit external/handbook/ .`.

### Symbolic links on Windows

`reference` kit components are symbolic links. Git on Windows checks them out as small text
files unless symbolic links are on: turn on Developer Mode (or grant the right to create symbolic
links), run `git config core.symlinks true` and check the files out again; or work in WSL. `apply`
and the audit recognise a link that arrived as a text file and say so. A repository that cannot
use links deselects the component in `repository.toml` and keeps a file of its own.

## Audit

From the handbook repository, over itself and every repository:

```sh
mkdir -p audits
python3 external/handbook-base/tools/handbook.py audit . . ../website ../app \
  --json --markdown audits/conformance-1.0.0.md --report audits/conformance-1.0.0.json
```

The findings object goes to stdout. The conformance report, in the handbook's language, goes next to
the release it audits: commit `audits/conformance-<VERSION>.md` in the handbook repository with
every release; the JSON form only where a tool reads it. The report names repositories and
deviations, so it stays as private as the handbook repository. The audit advises: it fails only for
a `MUST` rule left without a valid exception (also an expired one, or a check error about a `MUST`
rule or of a check in `[kit] strict`), a vendored release that cannot be trusted, and a repository
parameter looser than a `MUST` rule allows; everything else is a warning or a note. `audit --strict`
turns the warnings that `spec/deviations.md` lists (such as an unknown rule ID or a broken kit link)
into errors, for a hard gate in CI, and `audit --all` says the repositories given are all of the
organisation's, so an entry of `exceptions.toml` that matches none of them is a warning instead of a
note. The audit also runs the checks of its own handbook release (built from the profile, or the
release it is given, if that lies outside the audited repositories) for each repository, never code
of the repository; `--no-checks` skips them, and so does a self-audit with the vendored release;
checks that need the network run only with `--network`. A check that fails to run is an error at the
repository, which you fix in `kit/x-<id>/` of the handbook repository (run it by hand: `python3
dist/kit/<id>/check.py ../website`), or, when its `requirements` are missing, in the Python that
runs the audit. The Markdown report shows the findings and their hints in the handbook's language.

## Update bots and the built release

`dist/` holds copies of `kit/`, so a bot that raises a pin inside `kit/`, such as the version of an
action in a workflow template, leaves `dist/` behind and `build --check` fails. Rebuild in the same
pull request:

- Renovate, self-hosted: a `postUpgradeTasks` entry with the command `python3
  external/handbook-base/tools/handbook.py build .` and `fileFilters: ["dist/**"]`; the command
  must match `allowedCommands` of the bot's global configuration, which only a self-hosted
  Renovate reads.
- Other bots, or the hosted Renovate: a CI job on the bot's branches that runs the build and
  commits `dist/` to that branch, or `build --check` as a required check, so that a person
  rebuilds before merging.

[common-tooling]: ../../../external/common/spec/tooling.md
