# handbook-base

The base for an organisation's handbook: a catalogue of general rules for people and AI agents,
the format to adopt, adjust and extend it, and the tooling that builds one handbook release that
every repository of the organisation follows.

**Comply or explain.** An organisation picks packs, sets parameters and adds its own rules. It may
deviate from any rule: from a `SHOULD` rule with a reason, from a `MUST` rule only through a
registered, time-limited exception.

> Status: draft 0.1.0. The specification and schemas exist; the catalogue and the build tool
> follow.

## Quick start for an organisation

1. Create a repository `handbook` and vendor this base into `external/handbook-base/`, pinned to a
   tag.
2. Write `handbook.toml`: language, packs, parameters
   ([profiles](spec/profiles.md)).
3. Record deviations in `exceptions.toml` ([deviations](spec/deviations.md)).
4. Build and release the handbook; every other repository vendors that release into
   `external/handbook/`.

## Documentation

| I want to … | Read |
| --- | --- |
| understand the terms and the structure | [spec/README.md](spec/README.md) |
| write or translate a rule | [spec/rules.md](spec/rules.md) |
| set up my organisation's handbook | [spec/profiles.md](spec/profiles.md) |
| deviate from a rule | [spec/deviations.md](spec/deviations.md) |
| publish a release or choose a version number | [spec/releases.md](spec/releases.md) |
| see the packs and areas | [catalog/catalog.toml](catalog/catalog.toml) |

## Licence

Code and schemas: Apache-2.0. Specification, catalogue and documentation: CC BY 4.0. See
[`REUSE.toml`](REUSE.toml) and [`LICENSES/`](LICENSES/).
