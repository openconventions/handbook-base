# Handbook (handbook-base)

The details are in the specification of handbook-base:
[profiles](https://github.com/openconventions/handbook-base/blob/main/spec/profiles.md),
[deviations](https://github.com/openconventions/handbook-base/blob/main/spec/deviations.md),
[kit](https://github.com/openconventions/handbook-base/blob/main/spec/kit.md) and
[tooling](https://github.com/openconventions/handbook-base/blob/main/spec/tooling.md). The
commands below use `example-co` and `2026 Example Co` where the people's answers go.

## Start the handbook repository

```sh
# A copy of handbook-base to run init from: a release tag, or a folder you already have
git clone --depth 1 --branch v0.1.0 https://github.com/openconventions/handbook-base /tmp/handbook-base
python3 /tmp/handbook-base/dist/tools/handbook.py init handbook \
  --name "Example Co" --language en --licence CC-BY-4.0 --copyright "2026 Example Co" \
  --packs core,software --release example-co/handbook
cd handbook
vendir sync                    # vendors handbook-base into external/handbook-base/
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py build .    # writes dist/
```

- `init` pins handbook-base in `vendir.yml` to the tag of its own release; `--source <URL>
  --ref vX.Y.Z` names another tag, `--source <path to dist/>` a local folder.
- Without vendir (it is in nixpkgs as `vendir`), copy the `dist/` folder of the tag unchanged into
  `external/handbook-base/`; `check` verifies it against its manifest.
- `init` refuses a folder that is not empty; `--force` adds only the missing files.
- For a licence that handbook-base does not ship (any `LicenseRef-…`), `init` writes a
  placeholder into `LICENSES/`; `check` warns until the people's text replaces it.

## Fill in the skeleton

Only with the people's answers, running `check . --json` after each change:

- `[params]` in `handbook.toml`: `init` lists the parameters of the chosen packs as comments with
  their defaults; set `git_autonomy` and whatever else the people chose.
- Own rules in `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, own kit components in `kit/x-<id>/`,
  labels and translations in `locales/` and `translations/` (profiles, kit).
- Deviations of the whole organisation in `exceptions.toml`: an explanation for a `SHOULD` rule,
  an exception with approver and expiry for a `MUST` rule (deviations). The approver is a role
  the people name.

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
links together. Tag the release `v<VERSION>` when the people say so.

## Every other repository

From the handbook repository, for each repository the people named:

```sh
python3 external/handbook-base/tools/handbook.py init-repository ../website \
  --kind code,docs --visibility public --source dist
(cd ../website && vendir sync)
python3 external/handbook-base/tools/handbook.py apply ../website
```

- `--source dist` vendors the local build; once the handbook is published, use its Git URL and
  tag: `--source https://git.example.com/example-co/handbook --ref v1.0.0`.
- An existing `vendir.yml` or `AGENTS.md` is kept: add the `handbook` entry or the instruction to
  read `.agents/handbook.md` by hand where the output says so.
- Deviations of a single repository go under "Deviations from the handbook" in its `AGENTS.md`,
  one line `- ID: reason` each; a `MUST` rule also needs an exception in `exceptions.toml`.

## Audit

From the handbook repository, over itself and every repository:

```sh
python3 external/handbook-base/tools/handbook.py audit . . ../website ../app \
  --json --markdown conformance.md --report audit.json
```

The findings object goes to stdout, the conformance report for people to `conformance.md` and as
data to `audit.json`. Expired exceptions, unknown rule IDs, `MUST` deviations without an
exception and unpinned or modified releases are errors.
