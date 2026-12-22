# 🚀 Quick start by hand

This page sets up a handbook without an agent. Everything is plain text (TOML, Markdown, JSON) that
you can edit in any editor. With an agent, use the skill
[`adopt-open-conventions`](../skills/adopt-open-conventions/SKILL.md) instead; it runs the same
commands.

## 📥 What you need

- Git, and Python 3.11 or later with two packages: `pip install "jsonschema>=4.18" "pyyaml>=6"`, best
  in a virtual environment.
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

3. In `handbook.toml`, remove the `#` of every parameter you want to set.
4. Check and build. Every error has a line `hint:` that says what to change.

   ```sh
   python3 external/handbook-base/tools/handbook.py check .
   python3 external/handbook-base/tools/handbook.py build .    # the release in dist/
   ```

You never need to open or edit anything in `external/`: it holds the copies of releases.

### Without vendir

Copy the `dist/` folder of the release yourself:

```sh
mkdir -p external
cp -R ../handbook-base-vX.Y.Z/dist external/handbook-base
```

To update, delete the folder, copy that of the new release and write its tag as `ref` into
`vendir.yml`. Then check and build again.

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
  counts there.
- `apply` links the agents' core and delivers the kit.
- `audit` takes the handbook profile (`.`), then the repositories: the handbook repository itself
  (`.` again) and `../website`. It fails only where a `MUST` rule is unmet or a pinned release
  cannot be trusted; `--strict` makes it a hard gate
  ([audit](../spec/deviations.md#audit-and-conformance-report)).

## 📖 Read on

- [Profiles](../spec/profiles.md): everything you can set in your handbook.
- [`handbook.py`](reference-tool.md): every command and option.
