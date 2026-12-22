+++
id = "DOC-2"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Pages for people share one structure"
short = "Every page for people has a title, a sentence on its purpose and second-level sections."
+++

## Rule

Give every page written for people, such as a README, a page in `docs/` or a contributing guide, the
same structure:

- one first-level heading as the title; a sub-page may have a line below it that leads back to the
  start page and the overview;
- one or two sentences on what the page is for, or a short summary;
- second-level headings for the sections; deeper levels only where a section needs them;
- a table instead of a long list once the items have several properties in parallel;
- callouts as a quote block that starts with a bold label, such as `> **Tip:** …`.

The rule applies to new pages and to pages that are reworked anyway. Headings that tools read, such
as the version headings of a changelog, keep the form the tools expect.

## Why

When every page is built the same way, readers know at once where to find its purpose, its sections
and the way back.

## Example

```markdown
# Boat bookings

[Handbook](../README.md) · [Overview](README.md)

How members book a boat and what to do when one is damaged.

## Booking a boat

> **Caution:** Single sculls need the coach's approval.
```
