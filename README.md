# handbook-base

The base for an organisation's handbook: a catalogue of general rules for people and AI agents,
the format to adopt, adjust and extend it, a kit of components besides rules (agent skills,
templates, configuration), and the tooling that builds one handbook release that every repository
of the organisation follows.

**Comply or explain.** An organisation picks packs, sets parameters and adds its own rules. It may
deviate from any rule: from a `SHOULD` rule with a reason, from a `MUST` rule only through a
registered, time-limited exception.

> Status: draft 0.1.0. The specification, the schemas, a seed catalogue of general rules and the
> build tool exist; the catalogue grows towards the first release.

## Quick start for an organisation

1. Create a repository `handbook` and vendor the `dist/` folder of a tag of this base into
   `external/handbook-base/`.
2. Write `handbook.toml` (language, packs, parameters, the licence of your own texts, the
   release name) and `VERSION` with the version of the next release
   ([profiles](spec/profiles.md)). Own rules go to
   `rules/<family>/X-<FAMILY>-<n>.<lang>.md`, own labels and translations to `locales/` and
   `translations/`, own kit components to `kit/x-<id>/` ([kit](spec/kit.md)).
3. Record deviations in `exceptions.toml` ([deviations](spec/deviations.md)).
4. Check and build the handbook release, and commit `dist/`:

   ```sh
   python3 external/handbook-base/tools/handbook.py check .
   python3 external/handbook-base/tools/handbook.py build .   # writes dist/; --out for elsewhere
   ```

5. Tag the release. Every repository, the handbook repository itself included
   ([order](spec/profiles.md#consuming-repositories)), declares itself in `repository.toml`
   ([repository declaration](spec/profiles.md#repository-declaration)), vendors the release's
   `dist/` into `external/handbook/` and lists its deviations in `AGENTS.md`. `apply` links the
   agents' core to `.agents/handbook.md` and links and copies the other kit components that apply
   to it:

   ```sh
   python3 external/handbook-base/tools/handbook.py apply ../website
   ```

6. Audit the organisation with every release:

   ```sh
   python3 external/handbook-base/tools/handbook.py audit . ../website ../deploy-bot > conformance.md
   ```

The tool needs Python 3.11 or later with `jsonschema`. A complete example organisation lives in
[`tests/fixtures/example-co/`](tests/fixtures/example-co/).

## Documentation

| I want to … | Read |
| --- | --- |
| understand the terms and the structure | [spec/README.md](spec/README.md) |
| write or translate a rule | [spec/rules.md](spec/rules.md) |
| set up my organisation's handbook | [spec/profiles.md](spec/profiles.md) |
| deviate from a rule | [spec/deviations.md](spec/deviations.md) |
| publish a release or choose a version number | [spec/releases.md](spec/releases.md) |
| see how every base is extended | [spec/extension-model.md](spec/extension-model.md) |
| ship skills, templates or configuration with the handbook | [spec/kit.md](spec/kit.md) |
| see the packs and areas | [catalog/catalog.toml](catalog/catalog.toml) |
| read the rules | [catalog/rules/](catalog/rules/) |
| see the kit components | [kit/](kit/) |
| work on this repository | [AGENTS.md](AGENTS.md) |

## Licence

Code and schemas: Apache-2.0. Specification, catalogue and documentation: CC BY 4.0. Kit
components by what they are: scaffold templates CC0-1.0, configuration and code Apache-2.0, skills
and other texts CC BY 4.0. See [`REUSE.toml`](REUSE.toml) and [`LICENSES/`](LICENSES/); every
release carries its licence texts and a `REUSE.toml` of its own.
