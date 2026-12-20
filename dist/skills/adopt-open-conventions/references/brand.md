# Brand (brand-base)

The details are in the [README](https://github.com/openconventions/brand-base/blob/main/README.md)
and the [specification](https://github.com/openconventions/brand-base/blob/main/spec/README.md) of
brand-base: required variants, naming, the identity file, colours and type, the release and the
brand architecture. `brand.py --help` of the vendored release is authoritative for its options.

## Ask first

- Who owns the artwork, and under which terms may the release be used? The brand's licence is
  usually own terms (`LicenseRef-<Name>-Brand`), whose text and `RIGHTS.md` the people supply.
- Which SVG sources exist: logo and symbol, each in colour, black and white? A missing variant
  needs a reason in `deviations`.
- Colours, fonts (and whether their licence allows shipping them), a dark context, sub-brands or
  a parent brand.

## A separate brand repository

```sh
mkdir brand
# From the handbook repository: declare the brand repository and vendor the handbook into it
python3 external/handbook-base/tools/handbook.py init-repository ../brand \
  --kind assets --visibility private --source dist
```

Add brand-base to the `vendir.yml` that this wrote, next to the `handbook` entry:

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
python3 external/brand-base/tools/brand.py init . --force --slug example \
  --name "Example Co" --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
python3 external/brand-base/tools/brand.py check . --json
python3 external/brand-base/tools/brand.py build .            # writes dist/
cd ../handbook && python3 external/handbook-base/tools/handbook.py apply ../brand
```

`--force` is needed because the folder already holds `vendir.yml` and `external/`; it adds only
missing files. `init` writes placeholder SVGs of the required variants and placeholder licence
texts: replace them with the people's artwork and terms, then check again. `apply` runs from the
handbook repository, whose vendored handbook-base holds the tool.

Consumers vendor the brand's `dist/` (for example into `external/brand/`) and pick files through
`usage` and `assets` in its `manifest.json`, never by guessing paths.

## An embedded brand

A brand used by one product only lives in `design/brand/` of that product, takes its version from
`design/VERSION` and is built into the product's `dist/brand/`:

```sh
python3 external/brand-base/tools/brand.py init . --embedded --force --slug example-field \
  --name "Example Field"
python3 external/brand-base/tools/brand.py check . --json
python3 external/brand-base/tools/brand.py build .            # writes dist/brand/
```
