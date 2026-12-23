# Brand (brand-base)

The details are in the vendored release of brand-base: start with the table "Where to start" in
`external/brand-base/spec/README.md`; `spec/designers.md` is the page to hand to the designer, and
`brand.py --help` is authoritative for its options.

The brand needs `rsvg-convert` of librsvg. PNG and PDF files are byte-identical only with the same
librsvg and cairo: `external/brand-base/docs/reference-tool.md` names the versions that the dev
shell of brand-base pins, and every release records the versions it was rendered with.

## Ask first

- Is a redesign planned or under way? Then wait for it, or move only what stays.
- Who owns the artwork, and under which terms may the release be used? The brand's licence is
  usually own terms (`LicenseRef-<Name>-Brand`), whose text and `RIGHTS.md` the operator supplies.
- Which SVG sources exist? Only the primary logo in colour is needed. The symbol and the black and
  white versions are recommended where the brand appears on dark backgrounds, in one-colour print
  or as an app icon; `check` lists the missing ones in a note, and `deviations` may record why the
  brand has none. Is the primary logo horizontal, stacked, or a mark in one form only, such as a
  crest (`--layout none`)?
- Colours, and a dark context (`--dark`). The fonts, and whether their licence allows shipping
  them in the release.
- Roles beyond the five a brand has, such as the colours of a website without a design system:
  each becomes an own role `x-<name>`, with the contrast pair and minimum it must meet where it is
  text or must stand out (`$extensions["io.github.openconventions.contrast"]` with `against` and
  `minimum`; `check` warns about an own role without one); a palette may be nested
  (`neutral.100`). Type scales, spacing, radii, shadows, motion and states belong to the design
  system; `check` warns about such groups in the brand's tokens. The focus colour reaches 3:1
  against the background; where focus is shown on the brand fill, the role `focus-on-brand`
  reaches 3:1 against `brand`.
- Office templates may keep ordinary hyperlinks. HTML templates, such as a letterhead or a mail
  signature, stay in the repository (`templates/`) and are no part of the release.
- Sub-brands or a parent brand, and the CSS prefix the brand's variables get (`--css-prefix`,
  default the initials of the slug).

## A separate brand repository

```sh
mkdir brand
# From the handbook repository: declare the brand repository and vendor the handbook into it
python3 external/handbook-base/tools/handbook.py init-repository ../brand \
  --kind assets --visibility private --source dist \
  --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
```

A repository that uses only some files of a brand release vendors those with `includePaths`,
together with `dist/manifest.json`; the check `external-releases` of the audit (pack `software`)
and `scripts/check` of the kit then verify the copy as that selection. A public repository that
shows a few files of a private brand may leave the manifest out, so the list of every file stays
private; it then relies on `vendir.lock.yml` and needs a change by hand when a major version
renames a file (`external/brand-base/spec/release.md`, "A part of the release").

Add brand-base to the `vendir.yml` that this wrote, next to the `handbook` entry, with the latest
release tag in place of `vX.Y.Z` (`git ls-remote --tags --refs
https://github.com/openconventions/brand-base 'v*'`, the highest without a pre-release suffix); a
local release is a `directory:` source (`directory: { path: ../brand-base-vX.Y.Z/dist }`) instead
of `git:`:

```yaml
      - path: brand-base
        git:
          url: https://github.com/openconventions/brand-base
          ref: vX.Y.Z
          depth: 1
        lazy: true
        includePaths:
          - dist/**/*
        newRootPath: dist
```

```sh
cd ../brand && vendir sync --lazy=false
python3 external/brand-base/tools/brand.py init . --force --slug example --name "Example Co" \
  --release example-co/brand --layout horizontal --dark --css-prefix ex \
  --licence LicenseRef-Example-Co-Brand --copyright "2026 Example Co"
python3 external/brand-base/tools/brand.py check . --json
python3 external/brand-base/tools/brand.py build .            # writes dist/
cd ../handbook && python3 external/handbook-base/tools/handbook.py apply ../brand
```

`--force` is needed because the folder already holds `vendir.yml` and `external/`; it adds only
missing files. `init` writes placeholder SVGs of the logo and the symbol in colour, placeholder
licence texts, `CHANGELOG.md` with the section of `VERSION`, `.gitattributes`, `scripts/release` and
a section "Commands" in `AGENTS.md`: replace the placeholders with the artwork and terms the
operator supplies, then check again. `apply` runs from the handbook repository, whose vendored
handbook-base holds the tool, and copies the licence texts of every vendored release, and those the
brand keeps in its sources, such as `src/fonts/OFL-1.1.txt`. `init-repository` gives a folder with a
licence text of its own, such as `src/fonts/`, an annotation with that licence in `REUSE.toml`
instead of the brand's, and asks for the copyright line of its files; run it after the fonts are in
`src/fonts/`, or annotate them by hand. The release has a preview page, `preview/index.html`, to
look at the built brand.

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

## An existing brand

A brand that exists in files of its own format moves onto brand-base as a major version of the
brand: new file names, paths and custom properties, the same artwork and colour values.

1. Look for unfinished work first: uncommitted files, unmerged branches and stashes in every checkout
   (`git status`, `git worktree list`, `git branch --no-merged`). It may hold the only copy of a new
   logo; ask what it is before anything else. Then branch from the default branch and move the old
   sources out of the way: `init --force` never replaces a file, so an old `src/identity.json` or
   `src/tokens.json` stays and fails `check`.
2. The finished SVGs of the last release are good sources; nobody has to export them again. Artwork
   drawn by a script becomes a generator: its input lives outside `identity.json` (such
   as `src/x-construction.json`), it writes the SVG sources into `src/` and commits them, and its
   `--check` mode runs in the gate before `brand.py build . --check`
   (`external/brand-base/spec/identity.md`, "Generators").
3. Tokens: palette colours become DTCG colour objects under `color.palette` with the same names;
   the background and the five roles go under `color.context` and `color.role` per context.
   Everything else, such as surfaces, borders, states, type scales, spacing, radii and shadows,
   moves to the design system (or the product); `check` warns about what stays.
4. Write a name map, old name → new name, for every file path and custom property, and put it into
   the section `### Migration` of the new major version's changelog entry. Missing values stay
   missing: no print or signage values derived from screen colours.
5. List every consumer before the tag: products, the organisation profile, websites, documents,
   and public repositories that copy a few files without the manifest. Each gets one pull request
   after the tag, with the renamed paths and properties. Look at these places, which nothing else
   notices (`external/brand-base/spec/release.md`, "On the web"):
   - **Theme.** A page that switches with a class, such as `.dark`, sets `data-theme` in the same
     place, with a small test that expects both; a page with only a light design sets
     `data-theme="light"`; a print style that sets only `color-scheme` prints the dark roles.
   - **Android notifications** use only the transparency of their icon (`badge` of a service worker):
     an opaque app icon becomes an empty square there, so use the monochrome one.
   - **Fixed public addresses** of a logo, in mail signatures or a README elsewhere, break also in
     mails already sent. Keep that file at its address. A consumer may stay on the old major
     version for such a reason, recorded where its version is pinned.
6. Before the tag, consumers try the release from a committed state: `git archive <commit> dist |
   tar -x -C <folder>` and a `directory:` source in their `vendir.yml`, switched to the tag before
   merging. An update bot needs read access to a private brand repository. `scripts/release --dry-run`
   tries the release; an existing repository takes the script from
   `external/brand-base/docs/reference-tool.md` instead of its own.

The move is done when the brand is released on brand-base and its consumers are updated and
green. Measure the values the products show, in every theme and in print, before and after; pictures
of whole pages, and of logos whose bytes did not change, add nothing.
