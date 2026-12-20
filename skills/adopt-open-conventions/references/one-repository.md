# One repository instead of several

A small organisation, or one with a single product, can keep the handbook, the brand and the
design system in one repository with the same files and tools. Nothing is vendored between
repositories, and the audit covers that one repository.

## Layout

- The handbook profile at the root: `handbook.toml`, `VERSION`, `exceptions.toml`, `rules/`,
  built into `dist/handbook/`.
- `repository.toml` with `handbook_dir = "dist/handbook/"`, and the parameter
  `handbook_dir = "dist/handbook/"` in `[params]` of `handbook.toml`, so that the generated files
  and `apply` use the built release in place.
- The brand embedded in `design/brand/` and the design system in `design/`, with one
  `design/VERSION`, built into `dist/brand/` and `dist/design-system/`
  ([brand](brand.md#an-embedded-brand), [design system](design-system.md#an-embedded-design-system)).
- The bases vendored into `external/` with one `vendir.yml` (handbook-base, and brand-base and
  design-system-base if used).

## Steps

```sh
python3 /tmp/handbook-base/dist/tools/handbook.py init . --force \
  --name "Example Co" --licence CC-BY-4.0 --copyright "2026 Example Co"
```

Then, before the first build:

1. Set `handbook_dir = "dist/handbook/"` in `[params]` of `handbook.toml` and in
   `repository.toml`, and set the kind of `repository.toml` to what the repository holds, such as
   `["code", "docs", "assets"]`.
2. Delete the commented `handbook` entry at the end of `vendir.yml`: the release is used where it
   is built. Add brand-base and design-system-base as in [brand](brand.md) and
   [design system](design-system.md), then run `vendir sync`.
3. Check, build and apply:

```sh
python3 external/handbook-base/tools/handbook.py check . --json
python3 external/handbook-base/tools/handbook.py build . --out dist/handbook
python3 external/handbook-base/tools/handbook.py apply .
python3 external/handbook-base/tools/handbook.py audit . . --json --markdown conformance.md
```

A design system moves out into its own repository when a second product needs it; the brand
follows when another product uses it too.
