+++
id = "DOC-2"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Pages for people share one structure"
short = "Every page for people has a title, a sentence on its purpose and second-level sections."
+++

## Rule

Give every page written for people, such as a README, a page in `docs/` or a contributing guide,
the same structure:

- One first-level heading as the title. A sub-page has a navigation line below it that leads back
  to the start page and the overview; the README is the start page and needs none.
- One or two sentences on what the page is for. A longer page may open with a short summary
  instead, such as a quote block that starts with `**In short:**`.
- Second-level headings for the sections; deeper levels only where a section needs them.
- A table instead of a long list once the items have several properties in parallel.
- Callouts as a quote block that starts with a bold label, such as `> **Tip:** …` or
  `> **Caution:** …`.

Emojis on these pages follow DOC-3. The rule applies to new pages and to pages that are reworked
anyway; nobody has to rebuild an old page only for it. Headings that tools read, such as the
version headings of a changelog, keep the form the tools expect.

## Why

When every page is built the same way, readers know at once where to find its purpose, its
sections and the way back, on any page of any repository.

## Example

```markdown
# Boat bookings

[Handbook](../README.md) · [Overview](README.md)

How members book a boat and what to do when one is damaged.

## Booking a boat

> **Caution:** Single sculls need the coach's approval.
```
