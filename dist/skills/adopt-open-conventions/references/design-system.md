# Design system (design-system-base)

The details are in the vendored release of design-system-base:
`external/design-system-base/spec/README.md` and the other files of
`external/design-system-base/spec/` (contents, vocabulary, modes, outputs, checks and the
placement), with `spec/products.md` as the page for
front-end developers. `ds.py --help` of the vendored release is authoritative for its options. A
design system needs a built brand release. Each release of design-system-base supports exactly one
minor version of brand-base ("Supported brand releases" in
`external/design-system-base/spec/checks.md`): update both bases together.

## Ask first

- Which products use it, and which outputs they need: CSS and TypeScript, while other platforms
  build from `json/tokens.json`.
- Which modes: light and dark (the modifier `colorScheme`), high contrast, tenant accents.
- The licence and copyright holder of the release.
- Own roles the vocabulary lacks: each gets an `x-` name and, recommended, a reason in
  `extensions.md`.
- Placement: `separate` (a repository of its own) or `embedded` (`design/` of the one product with
  a user interface that uses it). A design system is separate once a second product with an
  interface uses it; documents and profiles that only show the logo use the brand, not the design
  system.

## A separate design-system repository

Declare it from the handbook repository like the brand (`init-repository ../design-system
--kind code --visibility private --source dist --licence CC-BY-4.0 --copyright "2026 Example
Co"`), then add the brand release and design-system-base to its `vendir.yml`: the brand's `dist/`
into `external/brand/` (a Git tag of the brand repository, or `directory: { path: ../brand/dist }`
before it is published) and design-system-base into `external/design-system-base/` (Git tag,
`includePaths: [dist/**/*]`, `newRootPath: dist`, as for brand-base).

```sh
cd ../design-system && vendir sync
python3 external/design-system-base/tools/ds.py init . --force --name example-co/design-system \
  --licence CC-BY-4.0 --copyright "2026 Example Co"
python3 external/design-system-base/tools/ds.py install .     # once; the only step that needs network
python3 external/design-system-base/tools/ds.py check . --json
python3 external/design-system-base/tools/ds.py build .       # writes dist/
```

`init` writes `design-system.json` (`"placement": "separate"`), the token files
`src/*.tokens.json` read from the brand's roles, `VERSION` with its section in `CHANGELOG.md`,
`.gitattributes` and a section "Commands" in `AGENTS.md`. `install` puts the pinned Terrazzo into
`.ds-tools/` (git-ignored) with Node.js and npm. Products vendor the design system's `dist/` and
use its outputs, such as `css/tokens.css`. `check` warns about missing core contents of
`spec/contents.md` and fails on contrast, and a contrast pair may set its own `minimum`, such as
7:1 for body text.
Before a major version removes a token, mark it deprecated (`$deprecated`); `build --since <previous
dist>` reports tokens removed without a major version or an earlier deprecation. For the first
migration from an own token set, `--since` takes a name map instead (a `.json` file, old name →
new token, or `null` for a name that has no token any more), so that no old name is lost.

With Nix, `external/design-system-base/nix/terrazzo.nix` builds the pinned Terrazzo instead of
`install`; `DS_NODE_MODULES` points `ds.py` at it, so `check` and `build --check` run offline,
also in `nix flake check` (`external/design-system-base/docs/reference-tool.md`, "Terrazzo").

## An embedded design system

Next to an embedded brand, in `design/` of the one product: build the brand first, so that
`dist/brand/` exists, then:

```sh
python3 external/design-system-base/tools/ds.py init design --embedded --force \
  --licence CC-BY-4.0 --copyright "2026 Example Co"
python3 external/design-system-base/tools/ds.py install design
python3 external/design-system-base/tools/ds.py check design --json
python3 external/design-system-base/tools/ds.py build design  # writes dist/design-system/
```

It writes `design/design-system.json` (`"placement": "embedded"`) and token files such as
`design/semantic.tokens.json`. Brand and design system share one version in `design/VERSION`,
with its section in `design/CHANGELOG.md`.

### On a separate brand

A product that vendors a separate brand, because other consumers use it too, can still embed its
design system. The brand stays in `external/brand/`, and `design/VERSION` is the design system's
alone:

```sh
python3 external/design-system-base/tools/ds.py init design --embedded --brand ../external/brand \
  --force --licence CC-BY-4.0 --copyright "2026 Example Co"
```

Without `out`, the release goes to the product's `dist/design-system/`. A product that ignores
`dist/` in Git, as many JavaScript repositories do, sets `"out": "dist/"` in
`design/design-system.json` for `design/dist/`, or excludes the release from the rule.

## An existing token set

A product or brand that already has tokens or CSS variables moves them in one major version of
the design system:

1. Map every old name to a token of the vocabulary (`external/design-system-base/docs/translation.md`
   lists shadcn/ui, Material 3, Tailwind and Radix Colors), or to an own `x-` name; brand tokens
   that held product values before the brand moved onto brand-base count as old names too.
2. Keep the values; values that are still open are the organisation's to decide.
3. Write the name map and build with `--since names.json`; a name that moves into the product, such
   as a status colour with its icon, maps to `null`, with its reason in the section `### Migration`.
4. Move products one at a time, with a drift test while they still keep copies
   (`external/design-system-base/spec/products.md`, "A drift test"). A product that switches its
   theme with a class, such as `.dark`, must set `data-theme` in the same place, or it shows the
   tokens of the system setting whenever the chosen theme differs from it; add a small test that
   switches the theme and expects both.
