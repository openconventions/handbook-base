# 🚀 Quick start by hand

This page sets up a handbook without an agent. Everything is plain text (TOML, Markdown, JSON) that
you can edit in any editor. With an agent, use the skill
[`adopt-open-conventions`](../skills/adopt-open-conventions/SKILL.md) instead; it runs the same
commands.

## 📥 What you need

- Git, and Python 3.11 or later with two packages (`pyyaml` only for the pack `reference`), best in
  a virtual environment:

  ```sh
  python3 -m venv ~/.venvs/handbook && . ~/.venvs/handbook/bin/activate
  pip install "jsonschema>=4.18" "pyyaml>=6"
  ```

- [vendir](https://carvel.dev/vendir/), which copies a release unchanged into your repository. You
  can also [do that by hand](#without-vendir).

A brand or a design system needs more; the quick start of its base says what.

## 📚 Your handbook

1. Get handbook-base. Take the latest release tag in place of `vX.Y.Z`:

   ```sh
   git clone --depth 1 --branch vX.Y.Z https://github.com/openconventions/handbook-base ../handbook-base-vX.Y.Z
   ```

2. Start your handbook repository with its name, language, licence and copyright holder. Choose the
   packs that fit:

   | Pack | For |
   | --- | --- |
   | `core` | everyone; it is always there |
   | `agents` | work with AI agents such as Claude Code or Codex |
   | `governance`, `publishing` | clubs, companies and teams that decide and publish together |
   | `software`, `release` | repositories with code |
   | `reference` | a finished setup with Nix, GitHub Actions, Renovate and Claude Code |

   [`catalog.toml`](../catalog/catalog.toml) lists all of them.

   ```sh
   python3 ../handbook-base-vX.Y.Z/dist/tools/handbook.py init handbook --name "Example Co" \
     --language en --licence CC-BY-4.0 --copyright "2026 Example Co" --packs core,agents
   cd handbook
   git init
   vendir sync --lazy=false     # copies handbook-base into external/handbook-base/
   ```

3. In `handbook.toml`, remove the `#` of every parameter you want to set. [Your own
   rules](#-your-own-rules) can come now or later.
4. Check and build. Every error has a line `hint:` that says what to change.

   ```sh
   python3 external/handbook-base/tools/handbook.py check .
   python3 external/handbook-base/tools/handbook.py build .    # the release in dist/
   ```

You never need to open or edit anything in `external/`: it holds the copies of releases.

### Without vendir

Copy the `dist/` folder of the release yourself, here from inside `handbook`:

```sh
mkdir -p external
cp -R ../../handbook-base-vX.Y.Z/dist external/handbook-base
```

Do the same wherever a guide says `vendir sync`: the `dist/` of your own handbook goes into
`external/handbook/` of every repository. Always delete the old folder first, or `cp` puts the new
one inside it.

```sh
rm -rf external/handbook && cp -R dist external/handbook       # the handbook repository itself
mkdir -p ../website/external                                   # every other repository
rm -rf ../website/external/handbook && cp -R dist ../website/external/handbook
```

## 🧩 Your own rules

Every kind of text has its file, next to `handbook.toml`. The headings stay English in every
language; the text is yours.

| You want to | File |
| --- | --- |
| add a rule of your own | `rules/money/X-MONEY-1.en.md` |
| add a detail to a rule | `amend/GOV-1.en.md` ([format](../spec/profiles.md#amendments)) |
| depart from a rule | `exceptions.toml`, which `init` wrote with examples |

```markdown
+++
id = "X-MONEY-1"
pack = "core"
level = "SHOULD"
revision = 1
title = "Two people decide on spending"
short = "Two people of the board agree before anyone orders for more than 100 euros."
+++

## Rule

Two people of the board agree in writing before anyone orders for more than 100 euros.

## Why

Whoever pays should not have to ask afterwards what for.
```

`check` names what is missing. [Rules](../spec/rules.md) explains every field.

## 🔄 Your other repositories

First let the handbook repository follow its own release
([how](../skills/adopt-open-conventions/references/handbook.md#the-handbook-repository-follows-its-own-release)).
Then do the same for every other repository, and audit them all:

```sh
git init ../website            # unless it is a Git repository already
python3 external/handbook-base/tools/handbook.py init-repository ../website --kind code,docs \
  --visibility private --source dist --licence Apache-2.0 --copyright "2026 Example Co"
(cd ../website && vendir sync --lazy=false)
python3 external/handbook-base/tools/handbook.py apply ../website
python3 external/handbook-base/tools/handbook.py audit . . ../website --markdown conformance.md
```

- `init-repository` declares the repository in `repository.toml`.
- A public repository shows everyone the handbook it copies, with its deviations. So copy a private
  handbook only into private repositories; in a public one, `AGENTS.md` says in its own words what
  counts there
  ([how](../skills/adopt-open-conventions/references/handbook.md#a-public-repository-beside-a-private-handbook)).
- `apply` links the agents' core and delivers the kit.
- `audit` takes the handbook profile (`.`), then the repositories: the handbook repository itself
  (`.` again) and `../website`. It fails only where a `MUST` rule is unmet or a pinned release
  cannot be trusted; `--strict` makes it a hard gate
  ([audit](../spec/deviations.md#audit-and-conformance-report)).

## 🆙 Updating

Once a month is enough; take a release that fixes a security flaw at once. You need not stop at every
release: go straight to the newest one, after the migration notes of all releases between.

1. Read what the [changelog](../CHANGELOG.md) says under Migration.
2. With vendir, `python3 external/handbook-base/tools/handbook.py update .` gets the latest release,
   checks, builds and names what changed; it runs the tool of that release. [Without
   vendir](#without-vendir), replace `external/handbook-base/`, write the new tag as `ref` into
   `vendir.yml` and run `check`.
3. Raise the number in `VERSION`, the middle one when rules changed, and write a section for it in
   `CHANGELOG.md`. Then `build`.
4. Bring your new release to your repositories, the handbook repository first: `vendir sync` or the
   copy above, then `apply`, and `audit` at the end.

## 📖 Read on

- [Profiles](../spec/profiles.md): everything you can set in your handbook.
- [`handbook.py`](reference-tool.md): every command and option.
