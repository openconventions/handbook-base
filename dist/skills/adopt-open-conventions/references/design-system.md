# Design system (design-system-base)

The details are in the [README](https://github.com/openconventions/design-system-base/blob/main/README.md)
and the [specification](https://github.com/openconventions/design-system-base/blob/main/spec/README.md)
of design-system-base: contents, vocabulary, modes, outputs and checks. `ds.py --help` of the
vendored release is authoritative for its options. A design system needs a built brand release.

## Ask first

- Which products use it, and which outputs they need (CSS, TypeScript, platforms).
- Which modes: light and dark (`colorScheme`), high contrast, tenant accents.
- The licence and copyright holder of the release.
- Own roles the vocabulary lacks: each gets an `x-` name and a reason in `extensions.md`.

## A separate design-system repository

Declare it from the handbook repository like the brand (`init-repository ../design-system
--kind code --visibility private --source dist`), then add the brand release and
design-system-base to its `vendir.yml`: the brand's `dist/` into `external/brand/` (a Git tag of
the brand repository, or `directory: { path: ../brand/dist }` before it is published) and
design-system-base into `external/design-system-base/` (Git tag, `includePaths: [dist/**/*]`,
`newRootPath: dist`, as for brand-base).

```sh
cd ../design-system && vendir sync
python3 external/design-system-base/tools/ds.py init . --force \
  --licence CC-BY-4.0 --copyright "2026 Example Co"
python3 external/design-system-base/tools/ds.py install .     # once; the only step that needs network
python3 external/design-system-base/tools/ds.py check . --json
python3 external/design-system-base/tools/ds.py build .       # writes dist/
```

`install` puts the pinned Terrazzo into `.ds-tools/` (git-ignored) with Node.js and npm. Products
vendor the design system's `dist/` and use its outputs, such as `css/tokens.css`.

## An embedded design system

Next to an embedded brand, in `design/` of the one product: build the brand first, so that
`dist/brand/` exists, then:

```sh
python3 external/design-system-base/tools/ds.py init design --embedded --force --licence CC-BY-4.0
python3 external/design-system-base/tools/ds.py install design
python3 external/design-system-base/tools/ds.py check design --json
python3 external/design-system-base/tools/ds.py build design  # writes dist/design-system/
```

Brand and design system share one version in `design/VERSION`.
