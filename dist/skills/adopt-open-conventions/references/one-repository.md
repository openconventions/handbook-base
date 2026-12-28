# One repository instead of several

A small organisation, or one with a single product, can keep the handbook, the brand and the
design system in one repository with the same files and tools. Nothing is vendored between
repositories, and the audit covers that one repository. This page is the only description of
this layout; other documents link here.

## Layout

| What | Where |
| --- | --- |
| The bases, vendored with one `vendir.yml` | `external/handbook-base/`, and `external/brand-base/` and `external/design-system-base/` if used |
| The handbook profile | `handbook.toml`, `VERSION`, `CHANGELOG.md`, `exceptions.toml`, `rules/` at the root |
| The handbook release, used in place | `dist/handbook/`, named once by `handbook_dir = "dist/handbook/"` in `[params]` of `handbook.toml`; `apply` finds the release there |
| The brand, embedded | `design/brand/`, built into `dist/brand/` ([brand](brand.md#an-embedded-brand)) |
| The design system, embedded | `design/design-system.json` and `design/*.tokens.json`, built into `dist/design-system/` ([design system](design-system.md#an-embedded-design-system)) |
| The version of brand and design system | `design/VERSION` with `design/CHANGELOG.md`; the handbook keeps its own `VERSION` and `CHANGELOG.md` at the root |

## Steps

```sh
# From a copy of the latest release of handbook-base in a temporary folder or next to the
# repository, cloned as references/handbook.md shows ($tag)
python3 "../handbook-base-$tag/dist/tools/handbook.py" init . --force \
  --name "Example Co" --language en --licence CC-BY-4.0 --copyright "2026 Example Co"
```

Then, before the first build:

1. Set `handbook_dir = "dist/handbook/"` in `[params]` of `handbook.toml` (only there: the built
   release names its folder, so `apply` finds it), and set the repository kinds in
   `repository.toml` to what the repository holds, such as `["code", "docs", "assets"]`.
   With the pack `reference`, Renovate then fetches the preset from `dist/handbook/` too. A release
   in another folder of its repository needs that folder as `release_dir` in `[params]`.
2. Delete the commented `handbook` entry at the end of `vendir.yml`: the release is used where it
   is built. Add brand-base and design-system-base to the same `vendir.yml` as in
   [brand](brand.md#a-separate-brand-repository) (only the base entries, not a second
   `init-repository`), then run `vendir sync --lazy=false`.
3. Check, build and apply the handbook:

   ```sh
   python3 external/handbook-base/tools/handbook.py check . --json
   python3 external/handbook-base/tools/handbook.py build . --out dist/handbook
   python3 external/handbook-base/tools/handbook.py apply .
   ```

4. If the organisation has a brand and a design system, add them embedded, brand first:

   ```sh
   python3 external/brand-base/tools/brand.py init . --embedded --force --slug example \
     --name "Example Co" --release example-co/brand --layout horizontal \
     --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
   python3 external/brand-base/tools/brand.py build .                 # writes dist/brand/
   python3 external/design-system-base/tools/ds.py init design --embedded --force \
     --licence CC-BY-4.0 --copyright "2026 Example Co"
   python3 external/design-system-base/tools/ds.py install design
   python3 external/design-system-base/tools/ds.py build design       # writes dist/design-system/
   ```

5. Audit the repository, which is the handbook repository and its only consumer, and run `reuse
   lint`:

   ```sh
   mkdir -p audits
   python3 external/handbook-base/tools/handbook.py audit . . --json --markdown audits/conformance-0.1.0.md
   ```

Commit `dist/` with the sources. When a second product needs the design system, it moves into a
repository of its own (placement `separate`); the brand follows when another product uses it too.
