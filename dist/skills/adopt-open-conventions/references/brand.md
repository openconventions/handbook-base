# Brand (brand-base)

The details are in the vendored release of brand-base: `external/brand-base/spec/README.md`, its
entry point with the table "Where to start", and the other files of `external/brand-base/spec/`
(asset kinds and required variants, naming, the identity file, colours and type, the release, the
placement and the brand architecture), with `spec/designers.md` as the page to hand to the
designer. `brand.py --help` of the vendored release
is authoritative for its options.

The brand needs `rsvg-convert` of librsvg. PNG and PDF files are byte-identical only with the same
librsvg and cairo: `external/brand-base/docs/reference-tool.md` names the versions that the dev
shell of brand-base pins, and every release records the versions it was rendered with.

## Ask first

- Who owns the artwork, and under which terms may the release be used? The brand's licence is
  usually own terms (`LicenseRef-<Name>-Brand`), whose text and `RIGHTS.md` the operator supplies.
- Which SVG sources exist: logo and symbol, each in colour, black and white? A missing logo
  variant needs a reason in `deviations`. Is the primary logo horizontal, stacked, or a mark in
  one form only, such as a crest (`--layout none`)?
- Colours, and a dark context (`--dark`). The fonts, and whether their licence allows shipping
  them in the release.
- Roles beyond the five a brand has, such as the colours of a website without a design system:
  each becomes an own role `x-<name>` with the contrast pair and minimum it must meet
  (`$extensions["io.github.openconventions.contrast"]` with `against` and `minimum`); a palette may
  be nested (`neutral.100`). The focus colour reaches 3:1 against the background; where focus is
  shown on the brand fill, the role `focus-on-brand` reaches 3:1 against `brand`.
- Office templates may keep ordinary hyperlinks (`https:`, `mailto:`); other external references
  stay refused.
- Sub-brands or a parent brand, and the CSS prefix the brand's variables get (`--css-prefix`,
  default the initials of the slug).
- Placement: `separate` (a repository of its own) or `embedded` (`design/brand/` of the one
  product that uses it).

## A separate brand repository

```sh
mkdir brand
# From the handbook repository: declare the brand repository and vendor the handbook into it
python3 external/handbook-base/tools/handbook.py init-repository ../brand \
  --kind assets --visibility private --source dist \
  --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
```

A repository that uses only some files of a brand release vendors those with `includePaths`,
always together with `dist/manifest.json`; `scripts/check` of the kit and the check
`external-releases` then verify the copy as that selection.

Add brand-base to the `vendir.yml` that this wrote, next to the `handbook` entry; a local release
is a `directory:` source (`directory: { path: ../brand-base-v0.1.0/dist }`) instead of `git:`:

```yaml
      - path: brand-base
        git:
          url: https://github.com/openconventions/brand-base
          ref: v0.1.0
          depth: 1
        includePaths:
          - dist/**/*
        newRootPath: dist
```

```sh
cd ../brand && vendir sync
python3 external/brand-base/tools/brand.py init . --force --slug example --name "Example Co" \
  --release example-co/brand --layout horizontal --dark --css-prefix ex \
  --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
python3 external/brand-base/tools/brand.py check . --json
python3 external/brand-base/tools/brand.py build .            # writes dist/
cd ../handbook && python3 external/handbook-base/tools/handbook.py apply ../brand
```

`--force` is needed because the folder already holds `vendir.yml` and `external/`; it adds only
missing files. `init` writes placeholder SVGs of the required logo variants, placeholder licence
texts, `CHANGELOG.md` with the section of `VERSION`, `.gitattributes` and a section "Commands" in
`AGENTS.md`: replace the placeholders with the artwork and terms the operator supplies, then check
again. `apply` runs from the handbook repository, whose vendored handbook-base holds the tool, and
copies the licence texts of every vendored release, and those the brand keeps in its sources, such
as `src/fonts/OFL-1.1.txt`. `init-repository` gives a folder with a licence text of its own, such as
`src/fonts/`, an annotation with that licence in `REUSE.toml` instead of the brand's, and asks for
the copyright line of its files; run it after the fonts are in `src/fonts/`, or annotate them by
hand. The release has a preview page, `preview/index.html`, to look at the built brand.

Consumers vendor the brand's `dist/` (for example into `external/brand/`) and pick files through
`usage` and `assets` in its `manifest.json`, never by guessing paths. A child brand records the
version of its parent in `parent.version` of `identity.json` and raises it with every update.

## An embedded brand

A brand used by one product only lives in `design/brand/` of that product, takes its version from
`design/VERSION` with its section in `design/CHANGELOG.md`, and is built into the product's
`dist/brand/`:

```sh
python3 external/brand-base/tools/brand.py init . --embedded --force --slug example-field \
  --name "Example Field" --release example-co/field-brand --layout stacked \
  --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
python3 external/brand-base/tools/brand.py check . --json
python3 external/brand-base/tools/brand.py build .            # writes dist/brand/
```
