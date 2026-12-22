+++
id = "BRAND-1"
pack = "brand"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "The brand comes only from its release"
short = "Logos, fonts and tokens come unchanged from a release of the brand; no copied values, logos as the original files."
+++

## Rule

In every repository that shows a brand, other than the brand's own:

- Take logos, symbols, fonts and tokens only from a release of the brand, vendored unchanged. Find
  files through the release's manifest, which in a brand kept after brand-base of Open Conventions
  names the file per purpose in `usage` and each logo in `assets`, rather than through file names
  you typed yourself.
- Use colours and other brand values only through the release's tokens, never as a copied value;
  build the product's own names on top of them. A product with a design system takes them from
  there. Where tokens cannot be read, such as in a mail template, generate the copy from the release
  or test it against the release.
- Use logos as the original files, scaled proportionally, never cropped, recoloured or redrawn, in
  the variant made for the surface they sit on. An animated form in a product's own code is allowed
  where the brand's guidelines allow it, when it takes its shapes and colours from the release.
- Fix a defect in the brand and release a new version; never patch the vendored copy. What others
  could use, such as a logo variant, an animation or a link preview, belongs in the brand's release.

## Why

Website, apps, documents and print should look like one piece. A copied value or a patched file
stays behind when the brand changes, and no check finds it.

## Example

The website of a school vendors `v2.1.0` of its brand into `external/brand/`, sets the button
colour from the brand's custom property instead of a hex value, and puts the logo that
`usage.onLight` names into its header. When the logo turns out to be cut off at the edge, the
brand fixes it in `v2.1.1`, and the website updates.
