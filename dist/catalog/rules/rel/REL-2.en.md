+++
id = "REL-2"
pack = "release"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
title = "Release notes are the changelog section"
short = "The release notes of a version are its section of CHANGELOG.md, with what consumers must change first."
+++

## Rule

Take the release notes of a version from its section of `CHANGELOG.md`, `## [X.Y.Z] - <date>`,
instead of writing them separately (see DOC-5). Collect changes under `## [Unreleased]` as they are
made, and turn that section into the version's section when you release.

Start the section with one or two sentences of summary, then use these categories in this order,
Migration first and then those of [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
leaving out empty ones:

| Category | Content |
| --- | --- |
| `### Migration` | what consumers or operators must change, each with the way there |
| `### Added` | new capabilities, files, exports |
| `### Changed` | changed behaviour or appearance |
| `### Deprecated` | what will be removed later, with its replacement |
| `### Removed` | what is gone |
| `### Fixed` | bug fixes |
| `### Security` | fixes of vulnerabilities |

Every version that breaks something, a major version or a breaking minor version before 1.0, has
a section Migration. Changes without effect for consumers, such as build or test changes, stay
out or get one line. The handbook may translate the headings, and an amendment may set names of its
own; a tool that checks a changelog reads only `## [X.Y.Z]` and the migration heading, which it
also takes translated or after one emoji.

## Why

One source for changes means the notes on the release page and in the repository never disagree.
Whoever applies an update finds what they must change in the same place first, every time.

## Example

```markdown
## [2.0.0] - 2026-11-02

Logins move to the shared sign-on; the old password form is gone.

### Migration

- Set `AUTH_ISSUER` before the update; without it, the app does not start.

### Removed

- The password form at `/login/password`.
```
