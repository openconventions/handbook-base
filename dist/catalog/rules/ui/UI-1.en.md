+++
id = "UI-1"
pack = "ui"
level = "SHOULD"
core = true
applies_to = { kind = ["code"], visibility = ["all"] }
revision = 1
status = "active"
title = "Accessible at WCAG 2.2 level `{{wcag_level}}`"
short = "Every interface a repository builds meets WCAG 2.2 at level `{{wcag_level}}`, checked automatically and by hand."

[params.wcag_level]
description = "The WCAG 2.2 conformance level interfaces meet."
default = "AA"
enum = ["A", "AA", "AAA"]
order = ["A", "AA", "AAA"]
+++

## Rule

Make every interface the repository builds meet [WCAG 2.2](https://www.w3.org/WAI/WCAG22/quickref/)
at level `{{wcag_level}}`; an application that is only operated, not built, follows its upstream
project. In everyday work, that means above all:

| What | Criterion | Level |
| --- | --- | --- |
| Every image that says something has alternative text, a decorative one is marked as such | 1.1.1 | A |
| Everything works with the keyboard | 2.1.1 | A |
| Information and errors are given in words, not only in colour | 1.4.1, 3.3.1 | A |
| Every link, button and field has an accessible name that contains its visible label, and every field has a visible label | 2.4.4, 2.5.3, 3.3.2, 4.1.2 | A |
| A time limit, such as a session expiring, can be extended | 2.2.1 | A |
| Text contrast at least 4.5:1, 3:1 for large text; at AAA 7:1 and 4.5:1 | 1.4.3, 1.4.6 | AA, AAA |
| Focus is always visible and never fully hidden | 2.4.7, 2.4.11 | AA |
| Nothing works only by dragging | 2.5.7 | AA |
| Targets at least 24 × 24 CSS pixels, or 44 × 44 at AAA | 2.5.8, 2.5.5 | AA, AAA |

At every level, motion respects the system setting for reduced motion. Check automatically where
the repository can, and by hand with the keyboard, a screen reader and 200 % zoom when a flow is
new.

## Why

Interfaces are used in a hurry, on a phone, in poor light, with one hand or with assistive
technology. What works with keyboard, screen reader and poor light works better for everyone, and
accessibility is increasingly a legal duty. Building it in from the start is easier than changing
finished screens.

## Example

The browser tests of `app` run an accessibility check on every page and fail on a violation of the
chosen level. The new booking flow of a sports club is also tried once with the keyboard alone and
with a screen reader before it goes live.
