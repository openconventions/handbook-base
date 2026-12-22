+++
id = "DOC-3"
pack = "core"
level = "SHOULD"
core = true
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 3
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
- `guided`: each emoji comes from the page `emoji-legend` of the handbook, which gives it one
  meaning: one in the title, one in every second-level heading, and where they help in navigation
  and fact lines, callouts, list items and tables. At most one per element, never in running text
  and none from the third heading level down.

Agent files, the texts of rules and legal texts have none in either style; the texts of a product, a
website or for customers follow a style of their own. Public repositories are covered too: one that
is to stay plain sets `none` in its declaration, and an organisation that wants all of them plain
says so in its amendment, with a `short` of its own.

An emoji inside code and files taken over from elsewhere stay as they are. A repository that adds
symbols of its own lists them in its documentation overview. The style applies to new pages and to
pages that are reworked anyway; an emoji in a heading changes its anchor, so the links to it change
along.

## Why

Emojis as fixed signposts make a page quick to scan. Without limits they turn noisy, and screen
readers read every one aloud. For a model, an emoji carries no information but costs context, and
agents copy the style of their instructions into code and commits.

## Example

With `guided`, a page of the club's handbook starts with `# 🛶 Boat house`, a section reads
`## 🔑 Keys and access`, and a tip reads `> 💡 **Tip:** …`. The club's statutes, its letters to
parents and `AGENTS.md` stay plain.
