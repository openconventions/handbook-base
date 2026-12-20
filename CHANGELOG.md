# Changelog

All notable changes to this repository are documented here. The format follows
[Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Repository scaffold: dev shell, check gate, licences (REUSE), agent instructions.
- Specification 0.1.0 (draft): rules, profiles, deviations, releases. It states what the build
  and the audit do: languages and fallbacks, generated headers, determinism, rule status, one
  parameter namespace, own rule folders and reserved areas, what counts as a sentence, translated
  deviation headings, when an exception counts, and which audit findings are errors.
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
  (`AGT-3`), automated dependency updates (`DEP-1`, extensible) and Conventional Commits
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
