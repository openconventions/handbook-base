+++
id = "REPO-2"
pack = "core"
level = "SHOULD"
applies_to = { kind = ["all"], visibility = ["all"] }
revision = 2
status = "active"
title = "A short repository description"
short = "A repository's description says in a short line, ideally 60 characters, what it holds, without the organisation's name."

[params.emoji_style]
description = "Where pages for people may carry emojis."
default = "none"
enum = ["none", "guided"]
order = ["guided", "none"]
+++

## Rule

Give every repository a one-line description on its platform that says what it holds: in the
language of prose (see DOC-1), short enough to read at a glance in a list (about 60 characters is
a good length), without a full stop at the end and without the organisation's name, which is
already in the address. A domain that contains the name, such as `example.com`, is fine.

The description follows the emoji style `{{emoji_style}}` of DOC-3: with `guided`, a private
repository's description may start with one emoji from the legend and a space; with `none`, and
for every public repository, it carries no emoji.

## Why

The description is the line people read in lists and search results. A short, plain line is read
at a glance, and the organisation's name would only repeat the address.

## Example

| Repository | Description |
| --- | --- |
| `website` | `Website with events, imprint and privacy notice` |
| `infra` | `Hosts, services and deployment` |
| `handbook` | `Handbook: conventions for all repositories` |

Not `Example Co website.` or `The repository that contains the source code of our website`.
