+++
id = "GIT-1"
pack = "software"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
status = "active"
title = "Commit messages follow Conventional Commits"
short = "Commits and pull request titles follow Conventional Commits 1.0.0; the text is in `{{commit_language}}`."

[params.prose_language]
description = "The language of prose as a BCP 47 tag: documentation and agent files."
default = "en"

[params.commit_language]
description = "The language of commit messages and the texts of pull requests as a BCP 47 tag; by default that of prose."
default = "{{prose_language}}"
+++

## Rule

Write commit messages in the format of [Conventional Commits
1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): `<type>(<scope>): <summary>`. The scope is
optional. Type and scope stay in English, because tools read them; the summary, the body and the
texts of pull requests are in `{{commit_language}}`, the language of commits of DOC-1, which is that
of prose unless the handbook sets `commit_language`. The summary says briefly what changes, without
a full stop at the end; in English it uses the imperative mood and starts in lower case.

| Type | For |
| --- | --- |
| `feat` | a new capability |
| `fix` | a bug fix |
| `docs` | documentation only |
| `style` | formatting, no change in behaviour |
| `refactor` | restructuring without a change in behaviour |
| `perf` | speed |
| `test` | tests only |
| `build` | build, dependencies, toolchain |
| `ci` | CI configuration |
| `chore` | upkeep that fits no other type |
| `revert` | reverting a commit |

A repository may add types of its own and names them in `AGENTS.md`. Mark a breaking change with
`!` directly before the colon and a footer `BREAKING CHANGE:` that says what users must change.

A pull request title has the same form, because it becomes the commit line when the pull request
is squashed (GIT-3). Its description says why and with which consequences; test results,
checklists and open points go into a comment. The update service writes its commits and pull
requests in the same form; its texts stay in its own language.

## Why

A shared format keeps the history readable, shows at a glance what a change is, and lets tools
derive changelogs and version numbers from it. Prose in the organisation's language is easier to
write and to read; types in English keep the tools working.

## Example

```text
fix(parser): accept an empty front matter block
feat(api)!: return events only in pages

BREAKING CHANGE: clients must follow the field `next` to get further events.
```

A `commit-msg` hook can check the first line: a known type, an optional scope, `!` directly
before the colon, a space after it and a text without a full stop. Mood and length are left to
review.
