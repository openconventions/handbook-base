+++
id = "DOC-3"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 1
status = "active"
extensible = true
title = "Emoji style"
short = "Pages for people follow the emoji style `{{emoji_style}}`; public material and agent files carry no emojis."

[params.emoji_style]
description = "Where pages for people may carry emojis."
default = "none"
enum = ["none", "guided"]
order = ["guided", "none"]
+++

## Rule

Pages written for people, such as READMEs, pages in `docs/` and guides, follow the emoji style
`{{emoji_style}}`:

- `none`: no emojis.
- `guided`: emojis where they suit the layout, each from a legend that gives it one meaning:
  exactly one in the title, one in every second-level heading, and in navigation and fact lines,
  callouts, list items and table cells or a narrow emoji column of a table. At most one per
  element, never in running text, and none from the third heading level down.

Whatever the style, public repositories, release notes for outsiders, legal texts and agent files
(`AGENTS.md` and the organisation's own files under `.agents/`) use `none`. An emoji inside code,
such as in a code span that shows a format, is content and stays. Files taken over from elsewhere,
such as installed skills, keep their published text.

The legend has one authoritative place (DOC-5); a repository that adds symbols of its own lists
them in its documentation overview. The style applies to new pages and to pages that are reworked
anyway.

## Why

Emojis as fixed signposts make an internal page quick to scan. Without limits they turn noisy:
screen readers read every one aloud, and anchor links grow longer. Outsiders and legal texts need
calm, plain text. For a model, an emoji carries no information but costs context, and agents copy
the style of their instructions into code and commits.

## Example

With `guided`, a page of the club's handbook starts with `# 🛶 Boat house`, its sections read
`## 🚀 Getting started` and `## 🔑 Keys and access`, and a tip reads `> 💡 **Tip:** …`. The
release notes on the public website stay plain, and so does `AGENTS.md`.
