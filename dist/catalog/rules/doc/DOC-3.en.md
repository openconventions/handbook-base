+++
id = "DOC-3"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "Emoji style"
short = "Pages for people follow the emoji style `{{emoji_style}}`; agent files, rules and legal texts have no emojis."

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

Whatever the style, agent files (`AGENTS.md` and the organisation's own files under `.agents/`), the
texts of rules and legal texts use `none`. The style also covers public repositories; one that is to
stay plain sets `none` in its own declaration. An emoji inside code, such as in a code span that
shows a format, is content and stays. Files taken over from elsewhere, such as installed skills,
keep their published text.

The legend has one authoritative place (DOC-5); a repository that adds symbols of its own lists
them in its documentation overview. The style applies to new pages and to pages that are reworked
anyway. An emoji in a heading changes its anchor (`## 🚀 Quick start` becomes `#-quick-start`), so
adding one breaks links to that heading until they follow.

## Why

Emojis as fixed signposts make a page quick to scan. Without limits they turn noisy: screen readers
read every one aloud. Legal texts need calm, plain text. For a model, an emoji carries no
information but costs context, and agents copy the style of their instructions into code and
commits.

## Example

With `guided`, a page of the club's handbook starts with `# 🛶 Boat house`, its sections read
`## 🚀 Getting started` and `## 🔑 Keys and access`, and a tip reads `> 💡 **Tip:** …`. The
club's statutes and `AGENTS.md` stay plain.
