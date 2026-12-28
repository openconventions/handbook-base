<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)"
    srcset="external/brand/logo/svg/open-conventions-logo-horizontal-color-on-dark.svg">
  <img alt="Open Conventions" width="340"
    src="external/brand/logo/svg/open-conventions-logo-horizontal-color-on-light.svg">
</picture>

# handbook-base

**One handbook of rules for people and AI&nbsp;agents.**<br>
For any organisation that works in Git: a company, a club, a school, a research group.

[Quick start](#-quick-start) ·
[Documentation](#-documentation) ·
[Example][examples] ·
[Open&nbsp;Conventions][open-conventions]

<sub>Pre-release: formats can still change before 1.0.</sub>

</div>

## 🌱 What you get

- **Rules with reasons.** 70 rules in English and German, grouped in packs. Take the packs that
  fit.
- **A short core for agents.** Every repository gets one file with the rules that always count. It
  says when to read more.
- **A kit that helps.** Skills, templates, configuration and checks. The optional pack `reference`
  adds a setup with Nix, Git hooks, GitHub Actions, Renovate and Claude Code.
- **Comply or explain.** You can depart from any rule with a reason. An audit shows where each
  repository stands.

The rules are good practice, not legal advice: the law that applies to you comes first.

## 🚀 Quick start

Give your agent the skill [`adopt-open-conventions`](skills/adopt-open-conventions/SKILL.md) and
say:

> Adopt Open Conventions for our organisation with the skill adopt-open-conventions.

It asks for the decisions that are yours, sets up the rest and proves the result.

You would rather do it yourself? Follow the [quick start by hand](docs/quick-start.md).

## 🧭 How it works

1. Your handbook repository keeps an unchanged, checked copy of a release of this base.
2. You choose packs, set parameters and add your own rules in plain text files.
3. The tool `handbook.py` checks your choices and builds your handbook.
4. Every other repository keeps a copy of your handbook, so people and agents read the same rules.

## 🔧 Make it yours

- **Set** packs and parameters. One repository can be stricter than the others.
- **Add** details to a rule, own rules, areas, pages, translations and kit components.
- **Depart** from a `SHOULD` rule with an explanation, from a `MUST` rule with an exception.

[Where to add what](spec/README.md#where-to-add-what) names the file for each.

## 📖 Documentation

| I want to … | Read |
| --- | --- |
| find every document | [Specification](spec/README.md) |
| set up our handbook | [Profiles](spec/profiles.md) |
| move an existing handbook | [Migration](skills/adopt-open-conventions/references/migrate.md) |
| keep everything in one repository | [One repository](skills/adopt-open-conventions/references/one-repository.md) |
| write or translate a rule | [Rules](spec/rules.md) |
| depart from a rule, read the audit | [Deviations](spec/deviations.md) |
| ship skills, templates or checks | [Kit](spec/kit.md) |
| look up a command | [`handbook.py`](docs/reference-tool.md) |
| look up a term | [Glossary][glossary] |

The tests contain an [example handbook](tests/fixtures/example-co/).

## 🤝 Contribute

`scripts/check` is the gate and `scripts/build` rebuilds `dist/`, both in the Nix dev shell. Start
with [how to contribute][contributing] and [AGENTS.md](AGENTS.md).

`scripts/release` makes the release of the version in `VERSION`: `--dry-run` tries it, and only
`--publish` pushes the tag and publishes.

## 📜 Licence

Code and schemas: Apache-2.0. Rules, skill and documentation: CC BY 4.0. The kit: CC0-1.0, so its
files belong to the repository that uses them. The logo keeps
[its own terms](LICENSES/LicenseRef-OpenConventions-Brand.txt). Details: [`REUSE.toml`](REUSE.toml).

[open-conventions]: https://github.com/openconventions
[examples]: https://github.com/openconventions/examples
[contributing]: https://github.com/openconventions/.github/blob/main/CONTRIBUTING.md
[glossary]: external/common/spec/glossary.md
